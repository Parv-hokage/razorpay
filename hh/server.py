"""
hh/server.py - FastAPI HTTP Server for Sanchay / House Help Shopping Agent Pipeline.
Exposes Sanchay's buyer agent pipeline at http://127.0.0.1:8000/
Communicates with Amazon (:8001) and Flipkart (:8002) seller endpoints via Endpoint.
"""
import sys
import json
import uvicorn
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Ensure root directory is on sys.path
root_dir = Path(__file__).parent.parent.resolve()
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from hh.hh import HH
from hh.priorities import PriorityAI
from hh.comparing_ai import ComparingAI
from hh.bargaining_ai import BargainingAI
from hh.tournament import Tournament
from hh.authorization import Authorization, parse_float_price
from hh.payment import Payment
from hh.wallet import sanchay_wallet
from endpoint.endpoint import Endpoint
from DEMO_AUTOPAY.demo_autopay import DemoAutoPay
from main import ensure_servers_running

app = FastAPI(title="Sanchay AI Shopping Assistant API")

# Enable CORS for frontend running on localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global component singletons
hh = HH()
priority_ai = PriorityAI()
comparing_ai = ComparingAI()
bargaining_ai = BargainingAI()
auth = Authorization()
payment_gateway = DemoAutoPay()
payment_module = Payment(payment_gateway=payment_gateway)


@app.get("/health")
def health():
    return {"status": "ok", "agent": "Sanchay", "port": 8000}


@app.post("/api/shopping")
async def handle_shopping_request(request: Request):
    """
    Executes the real Sanchay / House Help shopping tournament pipeline.
    Connects to Amazon (:8001) and Flipkart (:8002) endpoints.
    """
    try:
        body = await request.json()
    except Exception:
        body = {}

    user_prompt = body.get("prompt", "").strip()
    if not user_prompt:
        return JSONResponse(content={"error": "Empty prompt provided"}, status_code=400)

    # Ensure seller endpoints are active
    ensure_servers_running()

    # 1. House Help (HH) Query Parsing
    raw_query_json = hh.create_query(user_prompt)
    try:
        requirements = json.loads(raw_query_json)
    except Exception:
        requirements = {
            "product_name": user_prompt,
            "price_range": {"min": None, "max": None},
            "preferences": {}
        }

    # 2. Priority AI Extraction
    priorities = priority_ai.extract(original_request=user_prompt, requirements=requirements)

    # 3. Connect to Amazon and Flipkart Endpoints
    amazon_endpoint = Endpoint("http://127.0.0.1:8001", name="Amazon")
    flipkart_endpoint = Endpoint("http://127.0.0.1:8002", name="Flipkart")

    tournament = Tournament(
        original_requirement=requirements,
        sellers=[amazon_endpoint, flipkart_endpoint],
        comparing=comparing_ai,
        priority_ai=priority_ai,
        bargaining_ai=bargaining_ai,
        original_request=user_prompt,
        priorities=priorities
    )

    t_result = tournament.run()
    initial_offers_dict = t_result.get("initial_offers", {})
    initial_winner = t_result.get("initial_winner")
    final_winner = t_result.get("final_winner")
    alternatives = t_result.get("alternatives", [])
    bargaining_history = t_result.get("bargaining_history", [])

    # Format initial offers for UI display with reasons why lost
    initial_offers_list = []
    seller_offers_map = {}
    for site_name, offer in initial_offers_dict.items():
        if offer and offer.get("price") is not None:
            seller_offers_map[site_name.lower()] = offer
            is_winner = initial_winner and offer.get("site") == initial_winner.get("site")
            why_lost = None
            if not is_winner and initial_winner:
                win_p = initial_winner.get("price", 0)
                off_p = offer.get("price", 0)
                if off_p > win_p:
                    why_lost = f"Not selected because it was ₹{(off_p - win_p):,} more expensive than {initial_winner.get('site')} (₹{off_p:,} vs ₹{win_p:,}) with similar delivery ({offer.get('delivery')})."
                else:
                    why_lost = f"Lost this round because {initial_winner.get('site')} offered better overall value under user priorities."

            initial_offers_list.append({
                **offer,
                "isInitialWinner": is_winner,
                "why_lost": why_lost
            })

    # Prepare previous round winners list (if superseded)
    previous_round_winners = []
    if initial_winner and final_winner and (
        initial_winner.get("site") != final_winner.get("site") or
        initial_winner.get("product_name") != final_winner.get("product_name")
    ):
        previous_round_winners.append({
            "round": 1,
            "title": "Round 1: Initial Selection",
            "deal": dict(initial_winner),
            "reason": f"Selected by Comparing AI in Round 1 before bargaining superseded it."
        })

    # Add why_won explanation on final winner if not present
    if final_winner and not final_winner.get("why_won"):
        reasons = [
            f"Lowest verified price for the requested product ({final_winner.get('site')} @ ₹{final_winner.get('price'):,})",
            f"Delivery timeline of {final_winner.get('delivery')} directly from {final_winner.get('site')}",
            f"In stock with verified authentic source on {final_winner.get('site')}"
        ]
        if final_winner.get("bulk_discount_percent"):
            reasons.insert(0, f"Includes {final_winner.get('bulk_discount_percent')}% bulk discount for {final_winner.get('quantity')} units (saved ₹{final_winner.get('discount_amount')})")
        final_winner["why_won"] = reasons

    # HH Explanation
    first_alt = alternatives[0] if alternatives else None
    hh_explanation = hh.explain_deal(final_winner, user_request=user_prompt, alternatives=alternatives)

    response_data = {
        "userPrompt": user_prompt,
        "requirements": requirements,
        "priorities": priorities,
        "sellerOffers": seller_offers_map,
        "initialOffers": initial_offers_list,
        "initialWinner": initial_winner,
        "finalWinner": final_winner,
        "alternative": first_alt,
        "alternatives": alternatives,
        "previousRoundWinners": previous_round_winners,
        "bargainingHistory": bargaining_history,
        "hhExplanation": hh_explanation
    }

    return JSONResponse(content=response_data)


@app.get("/api/credits")
def get_credits():
    """Returns current Sanchay demo credit balance and transaction history."""
    return JSONResponse(content=sanchay_wallet.get_wallet_data())


@app.post("/api/credits/add")
async def add_credits(request: Request):
    """Adds demo credits to the Sanchay wallet."""
    try:
        body = await request.json()
    except Exception:
        body = {}

    amount = float(body.get("amount", 0))
    if amount <= 0:
        return JSONResponse(content={"error": "Amount must be greater than 0"}, status_code=400)

    desc = body.get("description", "Credits Added")
    result = sanchay_wallet.add_credits(amount, description=desc)
    return JSONResponse(content=result)


@app.post("/api/credits/reset")
async def reset_credits(request: Request):
    """Resets demo credits balance for clean test isolation."""
    try:
        body = await request.json()
    except Exception:
        body = {}

    init_bal = body.get("initial_balance", 7100.0)
    sanchay_wallet.reset(float(init_bal))
    return JSONResponse(content={"status": "reset", "wallet": sanchay_wallet.get_wallet_data()})


@app.post("/api/transaction")
async def handle_transaction(request: Request):
    """
    Executes Authorization check (including Sanchay credit balance) and Payment order placement.
    """
    try:
        body = await request.json()
    except Exception:
        body = {}

    selected_deal = body.get("deal", {})
    requirements = body.get("requirements", {})

    # Sync wallet balance if explicitly passed from client
    if "wallet_balance" in body and body["wallet_balance"] is not None:
        try:
            client_bal = float(body["wallet_balance"])
            if client_bal != sanchay_wallet.get_balance():
                sanchay_wallet.balance = round(client_bal, 2)
        except (ValueError, TypeError):
            pass

    # 1. Authorization (verifies product match, hard limits, and Sanchay credits >= total_price)
    print(f"\n[TX REQUEST] Deal: {selected_deal.get('product_name')} | Site: {selected_deal.get('site')} | Price: {selected_deal.get('price')} | Total: {selected_deal.get('total_price')} | UserApproved: {selected_deal.get('user_approved')}")
    print(f"[TX REQUEST] Reqs: {requirements}")
    print(f"[TX REQUEST] Current Wallet: {sanchay_wallet.get_balance()}")
    auth_res = auth.check(requirements, selected_deal)
    print(f"[TX AUTH RESULT] {auth_res}")
    if not auth_res.get("authorized"):
        if auth_res.get("error_code") == "INSUFFICIENT_CREDITS":
            return JSONResponse(content={
                "status": "INSUFFICIENT_CREDITS",
                "order_total": auth_res.get("order_total"),
                "available_credits": auth_res.get("available_credits"),
                "credits_needed": auth_res.get("credits_needed"),
                "reasons": auth_res.get("reasons", ["Insufficient Sanchay Credits."])
            }, status_code=400)

        return JSONResponse(content={
            "status": "REQUIRES_PERMISSION",
            "reasons": auth_res.get("reasons", ["Transaction requires permission."])
        }, status_code=400)

    # 2. Payment Execution (ONLY called when Authorization succeeds)
    site = selected_deal.get("site", "Amazon")
    endpoint_url = "http://127.0.0.1:8001" if site.lower() == "amazon" else "http://127.0.0.1:8002"
    seller_endpoint = Endpoint(endpoint_url, name=site)

    receipt = payment_module.pay(final_deal=selected_deal, endpoint_or_shopkeeper=seller_endpoint)

    # 3. Credit Deduction ONLY upon successful payment/order placement
    new_balance = sanchay_wallet.get_balance()
    if receipt.get("status") == "success":
        raw_total = selected_deal.get("total_price")
        if raw_total is None:
            raw_total = selected_deal.get("final_total")
        if raw_total is None:
            raw_total = selected_deal.get("price")
        payable_total = parse_float_price(raw_total)

        product_desc = f"{selected_deal.get('product_name', 'Order')} ({site})"
        deduct_res = sanchay_wallet.deduct_credits(payable_total, description=product_desc)
        new_balance = deduct_res["new_balance"]

    return JSONResponse(content={
        "status": "SUCCESS",
        "receipt": receipt,
        "deal": selected_deal,
        "credits_balance": new_balance,
        "wallet": sanchay_wallet.get_wallet_data()
    })


def start_server(port: int = 8000):
    ensure_servers_running()
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    start_server()
