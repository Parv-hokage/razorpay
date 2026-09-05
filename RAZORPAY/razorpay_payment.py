"""
razorpay_payment.py - Isolated Razorpay Payment Integration Component.

Architecture:
- Encapsulates all Razorpay-specific API calls, Checkout interaction, and cryptographic verification.
- HH Payment class simply invokes: razorpay_payment.process_payment(amount, description, timeout=...)
- Returns a clean, structured Python result dictionary without leaking secrets.
"""
import os
import sys
import json
import time
import webbrowser
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
from dotenv import load_dotenv

# Ensure credentials are loaded from .env
load_dotenv()

import razorpay

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")


def _generate_checkout_page(order: dict, key_id: str, port: int, description: str) -> str:
    """
    Renders minimal HTML using official Razorpay Standard Checkout JS.
    On payment completion, JavaScript POSTs the response directly to /verify.
    """
    order_id = order.get("id")
    amount = order.get("amount")
    currency = order.get("currency", "INR")
    amount_in_rupees = amount // 100

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Razorpay Test Mode - Payment</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            background: #0f172a;
            color: #f8fafc;
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
            margin: 0;
            padding: 20px;
        }}
        .card {{
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 32px;
            max-width: 460px;
            width: 100%;
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
            text-align: center;
        }}
        .badge {{
            display: inline-block;
            background: #0284c7;
            color: #fff;
            padding: 4px 12px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: 600;
            margin-bottom: 16px;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        h2 {{
            margin: 0 0 8px 0;
            font-size: 22px;
            color: #ffffff;
        }}
        p {{
            color: #94a3b8;
            font-size: 14px;
            margin-bottom: 24px;
        }}
        .details {{
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 16px;
            text-align: left;
            font-size: 14px;
            margin-bottom: 24px;
        }}
        .details div {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 8px;
        }}
        .details div:last-child {{
            margin-bottom: 0;
            border-top: 1px dashed #334155;
            padding-top: 8px;
            font-weight: 600;
            color: #38bdf8;
        }}
        .label {{ color: #64748b; }}
        .value {{ font-family: monospace; color: #cbd5e1; }}
        button {{
            background: #2563eb;
            color: #ffffff;
            border: none;
            padding: 14px 28px;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            width: 100%;
            transition: background 0.2s;
        }}
        button:hover {{ background: #1d4ed8; }}
        #status-box {{
            margin-top: 20px;
            padding: 16px;
            border-radius: 8px;
            font-size: 14px;
            text-align: left;
            display: none;
            word-break: break-all;
        }}
        .success {{
            background: #064e3b;
            color: #a7f3d0;
            border: 1px solid #059669;
        }}
        .pending {{
            background: #1e3a8a;
            color: #bfdbfe;
            border: 1px solid #3b82f6;
        }}
        .failure {{
            background: #7f1d1d;
            color: #fecaca;
            border: 1px solid #dc2626;
        }}
    </style>
    <script src="https://checkout.razorpay.com/v1/checkout.js"></script>
</head>
<body>
    <div class="card">
        <span class="badge">Razorpay Test Mode</span>
        <h2>Complete ₹{amount_in_rupees} Payment</h2>
        <p>{description}</p>

        <div class="details">
            <div><span class="label">Product:</span> <span class="value">{description}</span></div>
            <div><span class="label">Order ID:</span> <span class="value">{order_id}</span></div>
            <div><span class="label">Currency:</span> <span class="value">{currency}</span></div>
            <div><span>Total Amount:</span> <span>₹{amount_in_rupees}</span></div>
        </div>

        <button id="pay-btn">Open Razorpay Checkout</button>

        <div id="status-box"></div>
    </div>

    <script>
        const statusBox = document.getElementById("status-box");

        function showStatus(className, message) {{
            statusBox.className = className;
            statusBox.style.display = "block";
            statusBox.innerHTML = message;
        }}

        const options = {{
            "key": "{key_id}",
            "amount": "{amount}",
            "currency": "{currency}",
            "name": "AI Transactions",
            "description": "{description}",
            "order_id": "{order_id}",
            "handler": function (response) {{
                showStatus("pending", "<strong>Payment completed in browser!</strong><br>Submitting signature to Python backend...");

                fetch("/verify", {{
                    method: "POST",
                    headers: {{ "Content-Type": "application/json" }},
                    body: JSON.stringify({{
                        razorpay_payment_id: response.razorpay_payment_id,
                        razorpay_order_id: response.razorpay_order_id,
                        razorpay_signature: response.razorpay_signature
                    }})
                }})
                .then(res => res.json())
                .then(data => {{
                    if (data.status === "success") {{
                        showStatus("success", "<strong>✓ Payment Verified Successfully!</strong><br><br>" +
                            "<strong>Payment ID:</strong> " + response.razorpay_payment_id + "<br>" +
                            "<strong>Order ID:</strong> " + response.razorpay_order_id + "<br>" +
                            "<strong>Verification:</strong> AUTHENTIC & VALID (HMAC-SHA256 Match)<br><br>" +
                            "<em>Payment completed. Return to your terminal.</em>");
                    }} else {{
                        showStatus("failure", "<strong>✗ Verification Failed:</strong> " + data.message);
                    }}
                }})
                .catch(err => {{
                    showStatus("failure", "<strong>✗ Connection Error:</strong> " + err);
                }});
            }},
            "prefill": {{
                "name": "Buyer Agent",
                "email": "buyer.agent@example.com",
                "contact": "9999999999"
            }},
            "theme": {{ "color": "#2563eb" }}
        }};

        const rzp = new Razorpay(options);

        document.getElementById("pay-btn").onclick = function (e) {{
            rzp.open();
            e.preventDefault();
        }};

        // Automatically open checkout modal on load
        window.onload = function() {{
            rzp.open();
        }};
    </script>
</body>
</html>
"""


class RazorpayPayment:
    """
    Encapsulated Razorpay handler called by Payment layer.
    """

    def __init__(self, key_id: str = None, key_secret: str = None):
        self.key_id = (key_id or RAZORPAY_KEY_ID or "").strip()
        self.key_secret = (key_secret or RAZORPAY_KEY_SECRET or "").strip()
        if not self.key_id or not self.key_secret:
            raise ValueError("Razorpay credentials missing. Configure RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET in .env.")

        self.client = razorpay.Client(auth=(self.key_id, self.key_secret))

    def create_order(self, amount_in_rupees: int, receipt_id: str = "order_rcpt_hh") -> dict:
        """
        Creates a test order via official Razorpay Orders API.
        """
        amount_in_paise = amount_in_rupees * 100
        payload = {
            "amount": amount_in_paise,
            "currency": "INR",
            "receipt": receipt_id,
            "notes": {
                "environment": "test_mode",
                "component": "hh_payment"
            }
        }
        return self.client.order.create(data=payload)

    def verify_signature(self, order_id: str, payment_id: str, signature: str) -> bool:
        """
        Verifies HMAC-SHA256 signature using Razorpay official SDK.
        """
        try:
            return bool(self.client.utility.verify_payment_signature({
                "razorpay_order_id": order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature
            }))
        except razorpay.errors.SignatureVerificationError:
            return False

    def process_payment(self, amount_in_rupees: int, description: str = "Order Payment", port: int = 8088, timeout: int = 300) -> dict:
        """
        Full isolated payment flow:
        1. Creates real Test Order on Razorpay
        2. Serves Checkout HTML on local HTTP server
        3. Opens browser Checkout
        4. Receives browser POST response
        5. Verifies cryptographic signature
        6. Returns structured result dict
        """
        # 1. Create order
        order = self.create_order(amount_in_rupees=amount_in_rupees)
        order_id = order.get("id")

        state = {
            "payload": None,
            "verified": None,
            "error": None
        }

        checkout_html = _generate_checkout_page(order, self.key_id, port, description)

        class CheckoutHTTPHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path in ("/", "/checkout"):
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(checkout_html.encode("utf-8"))
                else:
                    self.send_response(404)
                    self.end_headers()

            def do_POST(self):
                if self.path == "/verify":
                    content_len = int(self.headers.get("Content-Length", 0))
                    body = self.rfile.read(content_len)
                    try:
                        data = json.loads(body.decode("utf-8"))
                        state["payload"] = data

                        # Verify signature
                        verified = bool(self.server.razorpay_instance.verify_signature(
                            order_id=data.get("razorpay_order_id"),
                            payment_id=data.get("razorpay_payment_id"),
                            signature=data.get("razorpay_signature")
                        ))
                        state["verified"] = verified
                        if verified:
                            resp = {"status": "success", "message": "Signature verified"}
                        else:
                            resp = {"status": "failure", "message": "Signature mismatch"}
                    except Exception as e:
                        state["verified"] = False
                        state["error"] = str(e)
                        resp = {"status": "error", "message": str(e)}

                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.send_header("Access-Control-Allow-Headers", "Content-Type")
                    self.end_headers()
                    self.wfile.write(json.dumps(resp).encode("utf-8"))
                else:
                    self.send_response(404)
                    self.end_headers()

            def do_OPTIONS(self):
                self.send_response(200)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS, GET")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.end_headers()

            def log_message(self, format, *args):
                pass  # Keep output quiet

        server = HTTPServer(("127.0.0.1", port), CheckoutHTTPHandler)
        server.razorpay_instance = self

        server_thread = Thread(target=server.serve_forever, daemon=True)
        server_thread.start()

        # Open browser
        url = f"http://127.0.0.1:{port}/"
        webbrowser.open(url)

        # Wait for completion
        start_time = time.time()
        while state["verified"] is None and (time.time() - start_time) < timeout:
            time.sleep(1)

        server.shutdown()

        if state["verified"] is None:
            return {
                "status": "timeout",
                "success": False,
                "error": "Payment timed out waiting for browser completion",
                "order_id": order_id,
                "amount": amount_in_rupees,
                "currency": "INR"
            }

        payload = state["payload"] or {}
        return {
            "status": "success" if state["verified"] else "verification_failed",
            "success": state["verified"],
            "order_id": payload.get("razorpay_order_id", order_id),
            "payment_id": payload.get("razorpay_payment_id"),
            "signature": payload.get("razorpay_signature"),
            "amount": amount_in_rupees,
            "currency": "INR",
            "verification": "verified" if state["verified"] else "unverified",
            "error": state["error"]
        }
