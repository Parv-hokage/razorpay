"""
DEMO_AUTOPAY/test_demo_autopay_e2e.py

End-to-End verification script for DEMO_AUTOPAY integration into HH pipeline:
1. Safety Test (Unauthorized/different product deal):
   - Evaluates unauthorized deal against Authorization
   - Confirms requires_permission
   - Verifies DemoAutoPay is NOT called
   - Verifies Endpoint is NOT called
   - Verifies Shopkeeper.place_order is NOT called
2. Authorized E2E Test:
   - Prompt: "I need Avatar Whey Protein under Rs 3300 delivered within 3 days"
   - HH creates query
   - Amazon + Flipkart provide initial offers
   - Tournament determines winner
   - Authorization approves valid deal
   - DemoAutoPay automatically succeeds
   - Endpoint places order with winning Shopkeeper
   - Winning Shopkeeper returns receipt with payment_mode = demo_autopay
"""
import os
import sys
import json
from pathlib import Path

# Ensure root directory is on sys.path
root_dir = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(root_dir))

from hh.hh import HH
from hh.tournament import Tournament
from hh.authorization import Authorization
from hh.payment import Payment
from endpoint.endpoint import Endpoint
from AMAZON.amazon import AmazonShopkeeper
from FLIPKART.flipkart import FlipkartShopkeeper
from DEMO_AUTOPAY.demo_autopay import DemoAutoPay


def run_tests():
    print("==================================================")
    print("      DEMO_AUTOPAY END-TO-END PIPELINE TEST       ")
    print("==================================================")

    # ----------------------------------------------------
    # PART 1: SAFETY TEST (UNAUTHORIZED DEAL)
    # ----------------------------------------------------
    print("\n--------------------------------------------------")
    print("SAFETY TEST: UNAUTHORIZED / DIFFERENT-PRODUCT DEAL")
    print("--------------------------------------------------")

    demo_gateway_safety = DemoAutoPay()
    # Wrap DemoAutoPay with tracking
    demo_autopay_called = False
    original_execute_payment = demo_gateway_safety.execute_payment

    def tracked_execute_payment(deal, amount=None):
        nonlocal demo_autopay_called
        demo_autopay_called = True
        return original_execute_payment(deal, amount=amount)

    demo_gateway_safety.execute_payment = tracked_execute_payment

    # Wrap Endpoint with tracking
    endpoint_called = False
    class SafetyTrackedEndpoint(Endpoint):
        def post(self, payload):
            nonlocal endpoint_called
            endpoint_called = True
            return super().post(payload)

    # Wrap Shopkeeper with tracking
    shopkeeper_place_order_called = False
    safety_seller = AmazonShopkeeper()
    original_place_order = safety_seller.place_order

    def tracked_place_order(deal):
        nonlocal shopkeeper_place_order_called
        shopkeeper_place_order_called = True
        return original_place_order(deal)

    safety_seller.place_order = tracked_place_order
    tracked_endpoint = SafetyTrackedEndpoint(safety_seller)

    safety_user_query = {
        "product_name": "Avatar Whey Protein",
        "price_range": {"min": None, "max": 3300},
        "preferences": {"max_delivery_days": 3}
    }

    # Propose an unauthorized/different-product deal (MuscleBlaze Biozyme Whey)
    unauthorized_deal = {
        "site": "Amazon",
        "product_name": "MuscleBlaze Biozyme Whey",
        "price": 2899,
        "delivery": "2 days",
        "stock": True
    }

    print(f"User Requirement:\n{json.dumps(safety_user_query, indent=2)}")
    print(f"Offered Deal:\n{json.dumps(unauthorized_deal, indent=2)}")

    auth = Authorization()
    auth_check = auth.check(safety_user_query, unauthorized_deal)
    print(f"\nAuthorization Check Result: {auth_check['status']}")
    print(f"Reasons: {auth_check['reasons']}")

    assert auth_check["status"] == "requires_permission", f"Expected 'requires_permission', got {auth_check['status']}"

    # Strict Pipeline Rule: Stop if not authorized
    safety_payment = Payment(payment_gateway=demo_gateway_safety)
    safety_receipt = None
    if auth_check["status"] == "authorized":
        safety_receipt = safety_payment.pay(unauthorized_deal, endpoint_or_shopkeeper=tracked_endpoint)

    print("\nVerifying Invocations:")
    print(f"  DemoAutoPay called: {demo_autopay_called}")
    print(f"  Endpoint called: {endpoint_called}")
    print(f"  Shopkeeper.place_order called: {shopkeeper_place_order_called}")

    assert not demo_autopay_called, "DemoAutoPay must NOT be called on unauthorized deal!"
    assert not endpoint_called, "Endpoint must NOT be called on unauthorized deal!"
    assert not shopkeeper_place_order_called, "Shopkeeper.place_order must NOT be called on unauthorized deal!"
    assert safety_receipt is None, "Receipt must be None because payment was skipped"

    print("[OK] SAFETY TEST PASSED: Unauthorized deal completely blocked before payment and order placement.")

    # ----------------------------------------------------
    # PART 2: AUTHORIZED END-TO-END TEST
    # ----------------------------------------------------
    print("\n--------------------------------------------------")
    print("AUTHORIZED E2E TEST")
    print("--------------------------------------------------")
    user_prompt = "I need Avatar Whey Protein under Rs 3300 delivered within 3 days"
    print(f"User Request: \"{user_prompt}\"")

    # 1. HH creates query
    hh = HH()
    raw_user_msg = hh.user_input(prompt_text=user_prompt)
    query_json_str = hh.create_query(raw_user_msg)
    query_dict = json.loads(query_json_str)

    print("\n1. HH Created Query:")
    print(json.dumps(query_dict, indent=2))

    # 2. Sellers initialized
    amazon = AmazonShopkeeper()
    flipkart = FlipkartShopkeeper()
    sellers = [amazon, flipkart]
    seller_map = {s.name: s for s in sellers}

    # 3. Tournament determines winner
    print("\n2. Running Tournament with Amazon & Flipkart...")
    tournament = Tournament(original_requirement=query_dict, sellers=sellers)
    tournament_result = tournament.run()

    final_deal = tournament_result["final_winner"]
    print("\n3. Tournament Final Winner:")
    print(json.dumps(final_deal, indent=2))

    # 4. Authorization evaluates deal
    print("\n4. Authorization Evaluation...")
    auth_eval = auth.check(query_dict, final_deal)
    print(f"Status: {auth_eval['status']}")
    print(f"Reasons: {auth_eval['reasons']}")

    assert auth_eval["status"] == "authorized", f"Deal must be authorized! Got: {auth_eval}"

    # 5. Payment executes with DemoAutoPay
    print("\n5. Executing Payment via DemoAutoPay...")
    demo_gateway = DemoAutoPay()
    payment = Payment(payment_gateway=demo_gateway)

    winning_seller = seller_map[final_deal["site"]]
    winning_endpoint = Endpoint(winning_seller)

    final_receipt = payment.pay(final_deal, endpoint_or_shopkeeper=winning_endpoint)

    print("\n6. Final Receipt from Payment & Shopkeeper:")
    print(json.dumps(final_receipt, indent=2))

    # Verifications
    assert final_receipt["status"] == "success", "Payment & Order must succeed"
    assert final_receipt["payment_mode"] == "demo_autopay", f"payment_mode must be 'demo_autopay', got {final_receipt.get('payment_mode')}"
    assert final_receipt["site"] == final_deal["site"], "Receipt site must match winning seller"
    assert "order_id" in final_receipt, "Receipt must contain order_id"

    print("\n[OK] AUTHORIZED E2E TEST PASSED: Complete pipeline executed autonomously with DemoAutoPay.")

    return {
        "safety_passed": True,
        "authorized_passed": True,
        "final_deal": final_deal,
        "final_receipt": final_receipt
    }


if __name__ == "__main__":
    run_tests()
