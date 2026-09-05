"""
DEMO_AUTOPAY/demo_autopay.py

Simulated Autonomous Payment Gateway for Demos:
- Conforms to the common payment interface: execute_payment(deal, amount=None)
- Automatically succeeds with zero browser popups and zero manual clicks
- Returns structured receipt explicitly branded as 'demo_autopay'
- NEVER calls Razorpay, NEVER generates fake Razorpay IDs, NEVER touches real money
"""


class DemoAutoPay:
    """
    Demo/Simulated AutoPay Gateway.
    Fulfills the payment interface headlessly and reliably for platform demos.
    """

    def __init__(self):
        self.gateway_name = "demo_autopay"

    def execute_payment(self, deal: dict, amount: int = None) -> dict:
        """
        Executes a simulated autonomous payment.
        - deal: dict containing deal details (e.g. {'product_name': '...', 'price': 3299})
        - amount: optional override amount in rupees
        """
        pay_amount = amount if amount is not None else deal.get("price", 0)
        product_name = deal.get("product_name", "Unknown Product")

        # Returns transparent, structured demo receipt
        return {
            "status": "success",
            "success": True,
            "payment_mode": "demo_autopay",
            "amount": pay_amount,
            "currency": "INR",
            "product_name": product_name,
            "message": "Demo autonomous payment successful"
        }
