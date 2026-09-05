"""
test_autopay_infrastructure.py

Isolated Unit / Integration Test for:
1. DemoAutoPay (Active simulated autonomous payment)
2. RealRazorpayAutoPay (Unavailable capability check without pretending)
3. Payment layer switching seamlessly between gateways
"""
import sys
import json
from pathlib import Path

# Ensure root directory is in sys.path
root_dir = Path(__file__).parent.resolve()
sys.path.insert(0, str(root_dir))

from DEMO_AUTOPAY.demo_autopay import DemoAutoPay
from REAL_AUTOPAY.real_autopay import RealRazorpayAutoPay
from hh.payment import Payment


def test_autopay():
    print("==================================================")
    print("      AUTOPAY INFRASTRUCTURE ISOLATED TEST       ")
    print("==================================================")

    test_deal = {
        "product_name": "Avatar Whey Protein",
        "price": 3299,
        "site": "Amazon",
        "delivery": "2-3 days"
    }
    print(f"\nTest Deal Input:")
    print(json.dumps(test_deal, indent=2))

    # ==================================================
    # 1. TEST DEMO AUTOPAY (ACTIVE DEMO GATEWAY)
    # ==================================================
    print("\n--------------------------------------------------")
    print("1. TESTING DEMO_AUTOPAY (Simulated Autonomous Payment)")
    print("--------------------------------------------------")

    demo_gateway = DemoAutoPay()
    demo_result = demo_gateway.execute_payment(deal=test_deal)

    print("DemoAutoPay.execute_payment() output:")
    print(json.dumps(demo_result, indent=2))

    assert demo_result["status"] == "success", "DemoAutoPay must succeed"
    assert demo_result["success"] is True, "Success flag must be True"
    assert demo_result["payment_mode"] == "demo_autopay", "Must identify as demo_autopay"
    assert demo_result["amount"] == 3299, "Amount must be ₹3299"
    print("[PASS] DEMO_AUTOPAY TEST PASSED: Succeeded autonomously with transparent demo branding.")

    # ==================================================
    # 2. TEST REAL RAZORPAY AUTOPAY (UNAVAILABLE REPORT)
    # ==================================================
    print("\n--------------------------------------------------")
    print("2. TESTING REAL_AUTOPAY (Honest Unavailable Report)")
    print("--------------------------------------------------")

    real_gateway = RealRazorpayAutoPay()
    real_result = real_gateway.execute_payment(deal=test_deal)

    print("RealRazorpayAutoPay.execute_payment() output:")
    print(json.dumps(real_result, indent=2))

    assert real_result["status"] == "unavailable", "Must clearly report unavailable"
    assert real_result["success"] is False, "Success flag must be False"
    assert real_result["payment_mode"] == "real_razorpay_autopay", "Must identify as real_razorpay_autopay"
    assert "recurring/mandate capability is not enabled" in real_result["error"], "Must clearly explain missing account capability"
    print("[PASS] REAL_AUTOPAY TEST PASSED: Does not fake calls, reports clear unavailable status.")

    # ==================================================
    # 3. TEST HH PAYMENT SWITCHING BETWEEN BOTH
    # ==================================================
    print("\n--------------------------------------------------")
    print("3. TESTING PAYMENT LAYER SWITCHING")
    print("--------------------------------------------------")

    # A. HH Payment with DemoAutoPay
    payment_demo = Payment(payment_gateway=demo_gateway)
    receipt_demo = payment_demo.pay(final_deal=test_deal)
    print(f"Payment with DemoAutoPay -> Receipt status: {receipt_demo['status']}, Mode: {receipt_demo.get('payment_mode')}")
    assert receipt_demo["status"] == "success"
    assert receipt_demo["payment_mode"] == "demo_autopay"

    # B. HH Payment with RealAutoPay (Blocked cleanly)
    payment_real = Payment(payment_gateway=real_gateway)
    receipt_real = payment_real.pay(final_deal=test_deal)
    print(f"Payment with RealAutoPay -> Receipt status: {receipt_real['status']}, Message: {receipt_real.get('message')}")
    assert receipt_real["status"] == "payment_failed"

    print("\n==================================================")
    print("[PASS] ALL AUTOPAY INFRASTRUCTURE TESTS PASSED!")
    print("==================================================")


if __name__ == "__main__":
    test_autopay()
