"""
main.py - Interactive Shopping Assistant Terminal Entry Point.

Architecture:
USER TERMINAL INPUT
    ↓
HH / BUYER (Natural language -> Structured 3-key JSON)
    ↓
PRIORITY AI (M2: User priority extraction)
    ↓
SELLER QUERY over Local HTTP Endpoints
    - Amazon (:8001) [Service-first]
    - Flipkart (:8002) [Value-first]
    ↓
COMPARING AI (Decision AI + Judge AI)
    ↓
TOURNAMENT (Multi-challenger bargaining with BargainingAI)
    ↓
AUTHORIZATION (Hybrid Semantic LLM + Deterministic Constraints)
    ↓
PAYMENT (Autonomous execution via DemoAutoPay)
    ↓
RECEIPT & ORDER CONFIRMATION
"""
import sys
import json
import time
import threading
import requests
import uvicorn
from pathlib import Path

# Ensure root directory is on sys.path
ROOT_DIR = Path(__file__).parent.resolve()
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from hh.hh import HH
from hh.priorities import PriorityAI
from hh.comparing_ai import ComparingAI
from hh.bargaining_ai import BargainingAI
from hh.tournament import Tournament
from hh.authorization import Authorization
from hh.payment import Payment
from endpoint.endpoint import Endpoint
from DEMO_AUTOPAY.demo_autopay import DemoAutoPay
from AMAZON.server import app as amazon_app
from FLIPKART.server import app as flipkart_app


# Global server references
_servers_started = False
_amazon_server = None
_flipkart_server = None


def start_server_in_thread(app, host, port):
    config = uvicorn.Config(app, host=host, port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    return server, thread


def wait_for_server(url, timeout=10):
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(url + "health", timeout=1)
            if r.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.3)
    return False


def ensure_servers_running():
    """Starts local Amazon (:8001) and Flipkart (:8002) servers if not already up."""
    global _servers_started, _amazon_server, _flipkart_server
    if _servers_started:
        return

    # Check if already running externally
    amz_live = False
    flp_live = False
    try:
        if requests.get("http://127.0.0.1:8001/health", timeout=0.5).status_code == 200:
            amz_live = True
    except Exception:
        pass

    try:
        if requests.get("http://127.0.0.1:8002/health", timeout=0.5).status_code == 200:
            flp_live = True
    except Exception:
        pass

    if not amz_live:
        _amazon_server, _ = start_server_in_thread(amazon_app, "127.0.0.1", 8001)
        wait_for_server("http://127.0.0.1:8001/")

    if not flp_live:
        _flipkart_server, _ = start_server_in_thread(flipkart_app, "127.0.0.1", 8002)
        wait_for_server("http://127.0.0.1:8002/")

    _servers_started = True


def execute_pipeline(user_prompt: str):
    """
    Executes the real end-to-end shopping pipeline with clean, readable progress reporting.
    """
    ensure_servers_running()

    print("\n" + "=" * 65)
    print(f"  PROCESSING REQUEST: \"{user_prompt}\"")
    print("=" * 65)

    # 1. House Help (HH) Query Parsing
    print("\n[1/5] Buyer Agent (HH) analyzing request...")
    hh = HH()
    raw_query_json = hh.create_query(user_prompt)
    try:
        requirements = json.loads(raw_query_json)
    except Exception:
        requirements = {
            "product_name": user_prompt,
            "price_range": {"min": None, "max": None},
            "preferences": {}
        }

    p_name = requirements.get("product_name")
    p_range = requirements.get("price_range") or {}
    p_max = p_range.get("max")
    prefs = requirements.get("preferences") or {}
    print(f"  -> Product Target: {p_name}")
    print(f"  -> Budget Ceiling: {f'Rs {p_max}' if p_max else 'No limit specified'}")
    if prefs:
        print(f"  -> Preferences   : {prefs}")

    # 2. Priority AI (M2)
    print("\n[2/5] Priority AI extracting buyer criteria...")
    priority_ai = PriorityAI()
    priorities = priority_ai.extract(original_request=user_prompt, requirements=requirements)
    if priorities:
        print(f"  -> User Priorities: {json.dumps(priorities)}")
    else:
        print("  -> User Priorities: Standard (no specific constraints emphasized)")

    # 3. Tournament Execution over HTTP Endpoints
    print("\n[3/5] Querying Amazon (:8001) and Flipkart (:8002) & Running Tournament...")
    amazon_endpoint = Endpoint("http://127.0.0.1:8001", name="Amazon")
    flipkart_endpoint = Endpoint("http://127.0.0.1:8002", name="Flipkart")

    comparing_ai = ComparingAI()
    bargaining_ai = BargainingAI()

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

    # Initial Offers
    init_offers = t_result.get("initial_offers", {})
    print("  -> Initial Seller Offers:")
    for seller, off in init_offers.items():
        if off and off.get("price") is not None:
            print(f"     * {seller:8}: {off.get('product_name')} @ Rs {off.get('price')} (Delivery: {off.get('delivery')})")
        else:
            print(f"     * {seller:8}: No valid offer found")

    init_winner = t_result.get("initial_winner")
    if init_winner:
        print(f"  -> Initial Winner (ComparingAI): {init_winner.get('site')} @ Rs {init_winner.get('price')}")

    # Bargaining Rounds
    bargaining_history = t_result.get("bargaining_history", [])
    if bargaining_history:
        print("  -> Bargaining Outcome:")
        for b in bargaining_history:
            challenger = b.get("challenger")
            eval_res = b.get("buyer_evaluation") or {}
            eval_type = eval_res.get("type")
            if eval_type == "counter_offer":
                print(f"     * {challenger} countered with exact product: Rs {eval_res.get('price')} (WINNER UPDATED)")
            elif eval_type == "alternative_offer":
                print(f"     * {challenger} offered alternative: {eval_res.get('product_name')} @ Rs {eval_res.get('price')}")
                why = eval_res.get("why_alternative", [])
                if why:
                    print(f"       Reasons: {', '.join(why[:2])}")
            elif eval_type == "cannot_beat_winner":
                print(f"     * {challenger} could not beat winner: {eval_res.get('reason', 'Offer not competitive')}")

    final_winner = t_result.get("final_winner")
    if not final_winner:
        print("\n[!] No winning offer could be resolved.")
        return

    alternatives = t_result.get("alternatives", [])

    print(f"\n  >>> TOURNAMENT FINAL WINNER: {final_winner.get('site')} - {final_winner.get('product_name')} @ Rs {final_winner.get('price')} (Delivery: {final_winner.get('delivery')})")

    # HH User-Facing Communication of Winning Deal & Alternatives
    hh_explanation = hh.explain_deal(final_winner, user_request=user_prompt, alternatives=alternatives)
    print("\n  [House Help (HH) to User]:")
    print(f"  \"{hh_explanation}\"")

    # If alternatives exist, pause and wait for user's explicit choice
    if alternatives:
        alt_deal = alternatives[0]
        print(f"\n  Options available:")
        print(f"  [1] Exact Product : {final_winner.get('product_name')} from {final_winner.get('site')} @ Rs {final_winner.get('price')}")
        print(f"  [2] Alternative   : {alt_deal.get('product_name')} from {alt_deal.get('site')} @ Rs {alt_deal.get('price')}")
        print("\nWhich option would you like to purchase? (Enter '1' for exact, '2' for alternative, or product name):")
        try:
            choice = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            choice = "1"

        if choice in ("2", "alternative", "alt", alt_deal.get("product_name", "").lower(), alt_deal.get("site", "").lower()):
            print(f"\n  -> User chose alternative: {alt_deal.get('product_name')} from {alt_deal.get('site')}")
            final_winner = dict(alt_deal)
            final_winner["user_chosen_alternative"] = True
            final_winner["user_approved"] = True
            requirements["user_approved_alternative"] = True
            requirements["product_name"] = alt_deal.get("product_name")
        else:
            print(f"\n  -> User chose exact requested product: {final_winner.get('product_name')} from {final_winner.get('site')}")

    # 4. Authorization
    print("\n[4/5] Authorization Gate checking deal constraints...")
    auth = Authorization()
    auth_res = auth.check(requirements, final_winner)
    is_auth = auth_res.get("authorized", False)
    status_str = "AUTHORIZED" if is_auth else "REQUIRES PERMISSION"
    print(f"  -> Status: {status_str}")
    for reason in auth_res.get("reasons", []):
        print(f"     - {reason}")

    if not is_auth:
        print("\n[!] Transaction requires explicit user permission. Autonomous execution paused.")
        return

    # 5. Payment & Order Confirmation
    print("\n[5/5] Executing Autonomous Payment via DemoAutoPay...")
    winning_site = final_winner.get("site", "Amazon")
    winning_endpoint = amazon_endpoint if winning_site.lower() == "amazon" else flipkart_endpoint

    demo_gateway = DemoAutoPay()
    payment = Payment(payment_gateway=demo_gateway)
    receipt = payment.pay(final_winner, endpoint_or_shopkeeper=winning_endpoint)

    print("\n" + "=" * 65)
    print("                      TRANSACTION RECEIPT                     ")
    print("=" * 65)
    print(f"  Order Status : {receipt.get('status', 'SUCCESS').upper()}")
    print(f"  Order ID     : {receipt.get('order_id', 'N/A')}")
    print(f"  Merchant     : {receipt.get('site', winning_site)}")
    print(f"  Item         : {receipt.get('product_name', final_winner.get('product_name'))}")
    if final_winner.get("quantity", 1) > 1 or final_winner.get("discount_amount", 0) > 0:
        print(f"  Quantity     : {final_winner.get('quantity')}")
        if final_winner.get("original_total"):
            print(f"  Original     : Rs {final_winner.get('original_total')}")
        if final_winner.get("discount_amount", 0) > 0:
            print(f"  Bulk Discount: {final_winner.get('bulk_discount_percent')}% (-Rs {final_winner.get('discount_amount')})")
    print(f"  Price Paid   : Rs {receipt.get('price', final_winner.get('price'))}")
    print(f"  Delivery     : {receipt.get('delivery', final_winner.get('delivery'))}")
    print(f"  Payment Mode : {receipt.get('payment_mode', 'demo_autopay')}")
    print("=" * 65)
    print("  Order successfully placed!\n")


def interactive_loop():
    """
    Main interactive console loop.
    Allows user to type any natural language shopping request or exit.
    """
    print("=" * 65)
    print("              🛒 AUTONOMOUS AI SHOPPING ASSISTANT              ")
    print("=" * 65)
    print("  Powered by House Help (HH), Multi-Seller Tournament,")
    print("  ComparingAI, BargainingAI, Authorization, and DemoAutoPay.")
    print("  Type 'exit' or 'quit' anytime to leave.")
    print("=" * 65)

    while True:
        try:
            print("\nEnter your shopping requirement:")
            user_input = input("> ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "q"):
                print("\nThank you for using Autonomous Shopping Assistant. Goodbye!")
                break

            execute_pipeline(user_input)

        except (KeyboardInterrupt, EOFError):
            print("\nExiting Shopping Assistant...")
            break
        except Exception as e:
            print(f"\n[ERROR] An error occurred during transaction: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Non-interactive CLI invocation if arguments provided
        cli_prompt = " ".join(sys.argv[1:])
        execute_pipeline(cli_prompt)
    else:
        # Default interactive terminal session
        interactive_loop()
