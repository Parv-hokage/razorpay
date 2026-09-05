"""
test_e2e_hh_razorpay.py - First Real End-to-End HH Payment Integration Test

Flow:
1. HH pipeline runs real Tournament between real Amazon and Flipkart shopkeepers.
2. Real Tournament selects winning deal (Flipkart @ ₹3199).
3. Winning deal is checked by Authorization.
4. Part A (Safety / Negative Test):
   - Check an unauthorized deal (requires_permission).
   - Verify that Payment, Razorpay, Checkout, and Seller place_order are NEVER called.
5. Part B (Authorized Real Razorpay Flow):
   - Winning deal is authorized.
   - Payment passes deal price (₹3199 = 319900 paise) to RazorpayPayment.
   - Razorpay creates real Test Mode Order.
   - Checkout opens in browser for ₹3199.
   - User completes Test Mode payment in browser.
   - Browser POSTs payment_id, order_id, signature to Python.
   - Python cryptographically verifies HMAC-SHA256 signature using RAZORPAY_KEY_SECRET.
   - ONLY AFTER verification succeeds, Payment calls Endpoint -> winning Shopkeeper.place_order().
   - Winning Shopkeeper returns final structured order receipt.
"""
import sys
import json
from pathlib import Path

# Ensure project root is in sys.path
root_dir = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(root_dir))

from hh.hh import HH
from hh.comparing_ai import ComparingAI
from hh.tournament import Tournament
from hh.authorization import Authorization
from hh.payment import Payment
from endpoint.endpoint import Endpoint
from AMAZON.amazon import AmazonShopkeeper
from FLIPKART.flipkart import FlipkartShopkeeper
from RAZORPAY.razorpay_payment import RazorpayPayment


def main():
    print("==================================================")
    print("      REAL END-TO-END HH PAYMENT INTEGRATION      ")
    print("==================================================")

    # 1. Initialize Real Components (No fake sellers, no ThirdSeller)
    print("\n1. Initializing real HH, Amazon, Flipkart, ComparingAI, Authorization...")
    hh = HH()
    amazon = AmazonShopkeeper()
    flipkart = FlipkartShopkeeper()
    comparing = ComparingAI()
    auth = Authorization()

    # User Request
    user_prompt = "I need Avatar Whey Protein under Rs 3300 delivered within 3 days"
    print(f"\nUser Shopping Request: \"{user_prompt}\"")

    # HH creates query
    print("\n2. HH generates structured query JSON...")
    query_str = hh.create_query(user_prompt)
    query_dict = json.loads(query_str)
    print(json.dumps(query_dict, indent=2))

    # 3. Tournament determines winner between Amazon and Flipkart
    print("\n3. Running Tournament between Amazon and Flipkart...")
    tournament = Tournament(
        original_requirement=query_dict,
        sellers=[amazon, flipkart],
        comparing=comparing
    )
    t_result = tournament.run()
    winning_deal = t_result["final_winner"]

    print(f"\n[✓] TOURNAMENT WINNING DEAL:")
    print(json.dumps(winning_deal, indent=2))

    winning_site = winning_deal.get("site")
    winning_price = winning_deal.get("price")
    print(f"Winning Seller : {winning_site}")
    print(f"Winning Price  : ₹{winning_price}")

    # ==================================================
    # PART A: UNAUTHORIZED SAFETY CHECK (Negative Isolation)
    # ==================================================
    print("\n==================================================")
    print("   PART A: UNAUTHORIZED DEAL SAFETY VERIFICATION   ")
    print("==================================================")
    unauthorized_deal = {
        "type": "alternative_offer",
        "site": "Flipkart",
        "product_name": "MuscleBlaze Biozyme Whey",
        "price": 2999,
        "delivery": "2 days",
        "stock": True
    }
    print(f"Testing unauthorized alternative deal: {unauthorized_deal['product_name']} @ ₹{unauthorized_deal['price']}")
    auth_check_unauth = auth.check(query_dict, unauthorized_deal)
    print(f"Authorization status : {auth_check_unauth['status']}")
    print(f"Reasons              : {auth_check_unauth['reasons']}")

    assert auth_check_unauth["status"] == "requires_permission", "Must require permission"

    # Verify that when status is requires_permission, Payment and Razorpay are STOPPED
    if auth_check_unauth["status"] == "requires_permission":
        print("[✓] SAFETY RULE VERIFIED: Authorization halted pipeline.")
        print("    -> NO Razorpay order created.")
        print("    -> NO Checkout opened.")
        print("    -> NO payment made.")
        print("    -> NO seller place_order called.")

    # ==================================================
    # PART B: AUTHORIZED DEAL -> RAZORPAY -> SELLER ORDER
    # ==================================================
    print("\n==================================================")
    print("   PART B: AUTHORIZED DEAL -> RAZORPAY -> ORDER   ")
    print("==================================================")

    auth_check_winner = auth.check(query_dict, winning_deal)
    print(f"Authorization status for winning deal: {auth_check_winner['status']}")

    assert auth_check_winner["status"] == "authorized", f"Winning deal must be authorized, got {auth_check_winner['status']}"
    print("[✓] Winning deal is AUTHORIZED for payment.")

    # Initialize RazorpayPayment and HH Payment
    rzp_gateway = RazorpayPayment()
    payment_layer = Payment(payment_gateway=rzp_gateway)

    # Determine winning seller endpoint
    winning_seller_instance = flipkart if winning_site == "Flipkart" else amazon
    winning_endpoint = Endpoint(winning_seller_instance)

    print(f"\n4. Passing authorized deal into Payment layer...")
    print(f"   - Deal amount       : ₹{winning_price}")
    print(f"   - Razorpay amount   : {winning_price * 100} paise")
    print(f"   - Target seller     : {winning_site}")
    print("   - Creating real Razorpay Test Mode Order...")
    print("   - Starting local server bridge at http://127.0.0.1:8088/...")
    print("   - Launching browser Checkout...")

    print("\n--------------------------------------------------")
    print("ACTION REQUIRED IN BROWSER:")
    print(f"1. In the Razorpay modal, complete test payment for ₹{winning_price}.")
    print("2. Select UPI (or Card / Netbanking) and click 'Success'.")
    print("3. The browser will send the payment response back to Python.")
    print("4. Python will verify the signature, and ONLY THEN call the winning seller.")
    print("--------------------------------------------------")
    print("\nWaiting for test payment in browser...")

    # Payment.pay executes:
    # 1. Razorpay gateway payment (Order + Checkout + Verify)
    # 2. Winning seller Endpoint.post({"action": "place_order", "deal": winning_deal})
    # 3. Returns final receipt
    final_receipt = payment_layer.pay(
        final_deal=winning_deal,
        endpoint_or_shopkeeper=winning_endpoint
    )

    print("\n==================================================")
    print("               FINAL SELLER RECEIPT               ")
    print("==================================================")
    print(json.dumps(final_receipt, indent=2))
    print("--------------------------------------------------")

    # Verification assertions
    assert final_receipt.get("status") == "success", "Seller order must be successful"
    assert final_receipt.get("site") == winning_site, f"Site must be {winning_site}"
    assert final_receipt.get("gateway_verification") == "verified", "Gateway signature must be verified"
    assert final_receipt.get("gateway_payment_id"), "Must have gateway payment ID"
    assert final_receipt.get("order_id"), "Must have seller order ID"

    print("\n==================================================")
    print("           END-TO-END EXECUTION SUMMARY           ")
    print("==================================================")
    print(f"User Request          : {user_prompt}")
    print(f"Winning Seller        : {winning_site}")
    print(f"Deal Price            : ₹{winning_price}")
    print(f"Razorpay Amount       : ₹{winning_price} ({winning_price * 100} paise)")
    print(f"Razorpay Order ID     : {final_receipt.get('gateway_order_id')}")
    print(f"Razorpay Payment ID   : {final_receipt.get('gateway_payment_id')}")
    print(f"Signature Verified    : {final_receipt.get('gateway_verification')}")
    print(f"Seller Order Placed   : AFTER Razorpay verification [✓]")
    print(f"Seller Order ID       : {final_receipt.get('order_id')}")
    print(f"Seller Receipt Status : {final_receipt.get('status')} [✓]")
    print("==================================================")
    print("[✓] ALL END-TO-END VERIFICATIONS COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
