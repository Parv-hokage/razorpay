"""
razorpay_test.py - Isolated test script to create a Razorpay test order.

Requirements:
- Reads RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET from environment or .env
- Uses Razorpay TEST API
- Creates an order for ₹100 (10000 paise)
- Prints safe status without exposing secrets
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")


def create_test_order(amount_in_rupees: int = 100) -> dict:
    """
    Creates a single test order using the official Razorpay Python client.
    """
    if not RAZORPAY_KEY_ID or not RAZORPAY_KEY_SECRET:
        raise ValueError(
            "Razorpay credentials missing. Please set RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET in your .env file or environment."
        )

    try:
        import razorpay
    except ImportError:
        raise ImportError(
            "The 'razorpay' Python package is not installed. Please install it with: pip install razorpay"
        )

    # Initialize client in TEST mode with credentials
    client = razorpay.Client(auth=(RAZORPAY_KEY_ID.strip(), RAZORPAY_KEY_SECRET.strip()))

    # Razorpay expects the amount in the smallest currency unit (1 INR = 100 paise)
    amount_in_paise = amount_in_rupees * 100

    order_payload = {
        "amount": amount_in_paise,
        "currency": "INR",
        "receipt": "order_rcptid_test_100",
        "notes": {
            "environment": "test_mode",
            "purpose": "isolated_test_order"
        }
    }

    # Call Razorpay Orders API
    order = client.order.create(data=order_payload)
    return order


def main():
    print("==================================================")
    print("         RAZORPAY ISOLATED TEST ORDER             ")
    print("==================================================")

    if not RAZORPAY_KEY_ID or not RAZORPAY_KEY_SECRET:
        print("\n[!] Razorpay credentials NOT found in environment or .env.")
        print("Please configure:")
        print("  RAZORPAY_KEY_ID=rzp_test_xxxx")
        print("  RAZORPAY_KEY_SECRET=xxxx")
        return

    try:
        order = create_test_order(amount_in_rupees=100)
        print("\nRazorpay connection: SUCCESS")
        print(f"Order ID: {order.get('id')}")
        print(f"Amount: ₹{order.get('amount', 0) // 100}")
        print(f"Currency: {order.get('currency')}")
        print(f"Status: {order.get('status')}")
    except Exception as e:
        print(f"\nRazorpay connection: FAILED")
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
