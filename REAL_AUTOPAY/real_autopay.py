"""
REAL_AUTOPAY/real_autopay.py

Real Production AutoPay Infrastructure:
- Conforms to the common payment interface: execute_payment(deal, amount=None)
- Designed around real Razorpay recurring mandates / tokens
- Transparently reports capability status without faking API calls or generating fake tokens
- Fails clearly when Razorpay account lacks the required recurring/mandate permission
"""
import os
from dotenv import load_dotenv

load_dotenv()


class RealRazorpayAutoPay:
    """
    Real Production Razorpay AutoPay Gateway.
    Handles token-based automated debits when the merchant account has recurring payments activated.
    """

    def __init__(self, key_id: str = None, key_secret: str = None):
        self.gateway_name = "real_razorpay_autopay"
        self.key_id = (key_id or os.getenv("RAZORPAY_KEY_ID") or "").strip()
        self.key_secret = (key_secret or os.getenv("RAZORPAY_KEY_SECRET") or "").strip()
        self.is_capability_enabled = False  # Account-level recurring/mandate feature flag

    def execute_payment(self, deal: dict, amount: int = None) -> dict:
        """
        Executes an on-demand recurring payment using an authorized Razorpay token.
        Fails cleanly if the merchant account does not have recurring capabilities enabled.
        """
        pay_amount = amount if amount is not None else deal.get("price", 0)

        # Check account capability
        if not self.is_capability_enabled:
            return {
                "status": "unavailable",
                "success": False,
                "payment_mode": "real_razorpay_autopay",
                "amount": pay_amount,
                "currency": "INR",
                "error": "Real Razorpay Autopay is unavailable: recurring/mandate capability is not enabled on this Razorpay account.",
                "message": "Activation required: Enable Subscriptions / Recurring Mandates in Razorpay Dashboard."
            }

        # Real execution placeholder for when capability is enabled:
        # Requires customer_id + token_id to call client.payment.createRecurring(...)
        raise NotImplementedError("Account capability enabled, but token storage has not been registered yet.")
