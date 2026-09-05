"""
Mock Payment / Order Execution Layer for House Help (HH).

Deterministic execution:
- Receives the final authorized deal.
- Communicates with the winning seller via Endpoint.post({"action": "place_order", "deal": ...}).
- Returns the structured receipt from the Shopkeeper.
"""
from endpoint.endpoint import Endpoint


class Payment:

    def __init__(self, payment_gateway=None):
        self.payment_gateway = payment_gateway
        self.payment_history = []

    def execute_gateway_payment(self, deal_or_amount, description: str = "", timeout: int = 300) -> dict:
        """
        Delegates payment to the configured payment_gateway (DemoAutoPay, RealRazorpayAutoPay, or RazorpayPayment).
        Supports common execute_payment(deal, amount) interface or process_payment.
        """
        if self.payment_gateway is None:
            raise ValueError("No payment gateway configured on Payment instance.")

        deal = deal_or_amount if isinstance(deal_or_amount, dict) else {"price": int(deal_or_amount)}

        # 1. Check for common execute_payment interface (DemoAutoPay, RealRazorpayAutoPay)
        if hasattr(self.payment_gateway, "execute_payment"):
            return self.payment_gateway.execute_payment(deal=deal)

        # 2. Support existing manual RazorpayPayment component
        amount = int(deal.get("price", 0))
        desc = description or deal.get("product_name", "Order Payment")
        return self.payment_gateway.process_payment(amount_in_rupees=amount, description=desc, timeout=timeout)

    def pay(self, final_deal: dict, endpoint_or_shopkeeper=None) -> dict:
        """
        Executes payment and order placement:
        1. If payment_gateway is configured, processes gateway payment first.
        2. ONLY if gateway payment is verified/successful, places the seller order via Endpoint.
        3. Returns the seller order receipt with gateway payment confirmation.
        """
        gateway_result = None
        if self.payment_gateway is not None:
            gateway_result = self.execute_gateway_payment(final_deal)
            if not gateway_result.get("success"):
                failure_receipt = {
                    "status": "payment_failed",
                    "message": f"Payment failed: {gateway_result.get('error', 'Payment unsuccessful')}",
                    "gateway_result": gateway_result
                }
                self.payment_history.append(failure_receipt)
                return failure_receipt

        if endpoint_or_shopkeeper is None:
            # Fallback mock for direct unit testing when no endpoint is supplied
            site = final_deal.get("site", "Unknown")
            product_name = final_deal.get("product_name", "Unknown")
            price = final_deal.get("price", 0)
            receipt = {
                "status": "success",
                "message": "Order placed successfully",
                "site": site,
                "product_name": product_name,
                "price": price,
                "delivery": final_deal.get("delivery"),
                "order_id": f"ORD-{site.upper()[:3]}-{price}"
            }
        else:
            # Use Endpoint to communicate with Shopkeeper
            if isinstance(endpoint_or_shopkeeper, Endpoint):
                endpoint = endpoint_or_shopkeeper
            else:
                endpoint = Endpoint(endpoint_or_shopkeeper)

            order_payload = {
                "action": "place_order",
                "deal": final_deal
            }

            receipt = endpoint.post(order_payload)

        if gateway_result:
            receipt["payment_mode"] = gateway_result.get("payment_mode", "gateway")
            receipt["gateway_payment_id"] = gateway_result.get("payment_id")
            receipt["gateway_order_id"] = gateway_result.get("order_id")
            receipt["gateway_verification"] = gateway_result.get("verification")

        self.payment_history.append(receipt)
        return receipt
