"""
Tournament V2: Multi-Challenger Bargaining Orchestrator.

Orchestrates sequential bargaining across multiple sellers:
1. Builds ShoppingContext with real user request, requirements, and priorities.
2. Extracts user priorities via PriorityAI if not already provided.
3. Collects initial seller offers through universal Endpoint.post() protocol.
4. Determines initial winner using ComparingAI (DecisionAI + JudgeAI pipeline).
5. Sequential multi-challenger tournament:
   - Each challenger seller Endpoint receives (original_requirement, current_winner).
   - Seller-side bargaining engine generates proposed offer/outcome.
   - Buyer-side BargainingAI independently evaluates challenger offer against
     current_winner using user priorities and hard requirements.
   - Exact counter_offer beating current winner updates current_winner.
   - Alternative offers are stored separately.
   - Forwarding: Subsequent challengers receive the updated winner.
"""
import json
import re
from typing import Optional, List, Dict, Any, Union

try:
    from endpoint.endpoint import Endpoint
    from hh.contract import ShoppingContext
    from hh.priorities import PriorityAI
    from hh.comparing_ai import ComparingAI
    from hh.bargaining_ai import BargainingAI
except ImportError:
    from endpoint import Endpoint
    from contract import ShoppingContext
    from priorities import PriorityAI
    from comparing_ai import ComparingAI
    from bargaining_ai import BargainingAI


def parse_price(val):
    """
    Safely extracts an integer price from int, float, dict (e.g. price_range), or str.
    Returns None if price cannot be parsed.
    """
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return int(val)
    if isinstance(val, dict):
        if "discounted_price_each" in val and val["discounted_price_each"] is not None:
            return parse_price(val["discounted_price_each"])
        if "min" in val and val["min"] is not None:
            return parse_price(val["min"])
        if "max" in val and val["max"] is not None:
            return parse_price(val["max"])
    if isinstance(val, str):
        m = re.search(r"\d+", val)
        if m:
            return int(m.group(0))
    return None


def parse_seller_offer(site_name: str, raw_response, fallback_product: str = None) -> Optional[dict]:
    """
    Extracts structured offer fields (site, product_name, price, delivery, stock)
    from seller response dict, JSON string, or text.
    Returns None if a valid offer with a price cannot be parsed.
    """
    offer = {
        "site": site_name,
        "product_name": fallback_product,
        "price": None,
        "delivery": "2-3 days",
        "stock": True
    }

    parsed = None
    if isinstance(raw_response, dict):
        parsed = raw_response
    elif isinstance(raw_response, str):
        try:
            parsed = json.loads(raw_response)
        except (json.JSONDecodeError, TypeError):
            parsed = None

    if parsed and isinstance(parsed, dict):
        verified = parsed.get("Verified Offer") or parsed.get("Verified_Offer") or parsed
        if isinstance(verified, dict):
            if "product_name" in verified and verified["product_name"]:
                offer["product_name"] = verified["product_name"]
            if "price" in verified and not isinstance(verified["price"], dict):
                offer["price"] = parse_price(verified["price"])
            elif "price" in parsed and not isinstance(parsed["price"], dict):
                offer["price"] = parse_price(parsed["price"])
            elif "price_range" in verified and isinstance(verified["price_range"], dict):
                offer["price"] = parse_price(verified["price_range"].get("min") or verified["price_range"].get("max"))
            offer["delivery"] = verified.get("delivery", offer["delivery"])
            offer["stock"] = verified.get("stock", offer["stock"])

            # Preserve complete pricing fields if present
            for k in (
                "quantity", "original_unit_price", "original_total",
                "bulk_discount_percent", "discount_amount", "final_total",
                "total_price", "unit_price", "discount_applied", "note"
            ):
                if k in verified:
                    offer[k] = verified[k]
                elif k in parsed:
                    offer[k] = parsed[k]

            if offer.get("total_price") is not None:
                offer["price"] = parse_price(offer["total_price"])
            elif offer["price"] is not None:
                offer["total_price"] = offer["price"]

            if offer.get("unit_price") is None and offer["price"] is not None:
                qty = offer.get("quantity", 1) or 1
                offer["unit_price"] = round(offer["price"] / qty, 2)
            offer.setdefault("quantity", 1)

            if offer["price"] is not None:
                return offer

    if isinstance(raw_response, str):
        price_match = re.search(r"price[\"':\s]+(\d+)", raw_response, re.IGNORECASE)
        if price_match:
            offer["price"] = int(price_match.group(1))

        delivery_match = re.search(r"delivery[\"':\s]+([0-9\-]+(?:\s+days)?)", raw_response, re.IGNORECASE)
        if delivery_match:
            offer["delivery"] = delivery_match.group(1)

        product_match = re.search(r"product(?:_name)?[\"':\s]+[\"']([^\"']+)[\"']", raw_response, re.IGNORECASE)
        if product_match:
            offer["product_name"] = product_match.group(1).strip()

        if offer["price"] is not None:
            return offer

    return None


class Tournament:

    def __init__(
        self,
        original_requirement: dict,
        sellers: list,
        comparing: Optional[Any] = None,
        priority_ai: Optional[PriorityAI] = None,
        bargaining_ai: Optional[BargainingAI] = None,
        original_request: Optional[str] = None,
        priorities: Optional[dict] = None
    ):
        """
        original_requirement: dict with product_name, price_range, preferences
        sellers: list of Shopkeeper instances
        comparing: ComparingAI instance (or None to instantiate default ComparingAI)
        priority_ai: PriorityAI instance (or None to instantiate default PriorityAI)
        bargaining_ai: BargainingAI instance (or None to instantiate default BargainingAI)
        original_request: actual natural-language request string from user (if available)
        priorities: already extracted priorities from PriorityAI (avoids duplicate LLM call)
        """
        self.original_requirement = original_requirement or {}
        self.sellers = sellers
        self.comparing = comparing if isinstance(comparing, ComparingAI) else (comparing or ComparingAI())
        self.priority_ai = priority_ai or PriorityAI()
        self.bargaining_ai = bargaining_ai or BargainingAI()
        self.original_request = original_request
        self.priorities = priorities
        # Support either Shopkeeper instances or pre-configured Endpoint instances
        self.endpoints = {}
        for s in sellers:
            if isinstance(s, Endpoint):
                self.endpoints[s.name] = s
            else:
                self.endpoints[s.name] = Endpoint(s)

    def run(self) -> dict:
        """
        Executes Tournament V2:
        1. Populate ShoppingContext with real user request, requirements, and priorities.
        2. Collect initial seller offers via universal Endpoint.post() protocol.
        3. Determine initial winner using ComparingAI.
        4. Challenge sequentially with seller-side bargaining + buyer-side BargainingAI.
        5. Forward new winning offers to subsequent challengers.
        """
        req_product_name = (self.original_requirement.get("product_name") or "").strip().lower()

        # Step 1: Resolve original_request string
        orig_req_str = self.original_request
        if not orig_req_str:
            # Reconstruct cleanly from structured requirement if original natural text wasn't provided
            p_name = self.original_requirement.get("product_name") or "product"
            p_range = self.original_requirement.get("price_range") or {}
            max_p = p_range.get("max")
            orig_req_str = f"Buy {p_name}" + (f" under {max_p}" if max_p else "")

        # Step 2: Resolve priorities without duplicate PriorityAI calls
        if self.priorities is not None:
            resolved_priorities = self.priorities
        else:
            resolved_priorities = self.priority_ai.extract(
                original_request=orig_req_str,
                requirements=self.original_requirement
            )

        # Build initial ShoppingContext
        context = ShoppingContext(
            original_request=orig_req_str,
            requirements=self.original_requirement,
            priorities=resolved_priorities,
            offers=[],
            current_winner=None
        )

        # Step 3: Collect initial offers from all sellers via Endpoint.post()
        initial_responses = {}
        initial_offers = {}

        for seller in self.sellers:
            endpoint = self.endpoints[seller.name]
            response = endpoint.post(self.original_requirement)
            initial_responses[seller.name] = response
            parsed_offer = parse_seller_offer(seller.name, response, self.original_requirement.get("product_name"))
            initial_offers[seller.name] = parsed_offer

        # Populate context.offers with parsed valid offers
        context.offers = [off for off in initial_offers.values() if off and off.get("price") is not None]

        # Step 4: Determine initial winner using ComparingAI
        comparison_result = self.comparing.compare(context)
        current_winner = comparison_result.get("winner")
        winner_site = current_winner.get("site") if current_winner else None

        # Fallback if initial comparison failed to pick a valid offer
        if not current_winner and context.offers:
            current_winner = context.offers[0]
            winner_site = current_winner.get("site")

        # Ensure current_winner price is strictly an integer
        if current_winner and current_winner.get("price") is not None:
            current_winner["price"] = parse_price(current_winner.get("price"))

        # Update context current_winner
        context.current_winner = current_winner
        initial_winner_snapshot = dict(current_winner) if current_winner else None

        # Step 5: Sequential multi-challenger tournament
        alternatives = []
        bargaining_history = []

        round_num = 1
        for seller in self.sellers:
            challenger_name = seller.name
            if challenger_name == winner_site and round_num == 1:
                # The initial winner does not bargain against itself in round 1
                continue

            # Capture snapshot of winner before this round
            winner_before_snapshot = dict(current_winner) if current_winner else None
            challenger_endpoint = self.endpoints[challenger_name]

            # 1. Seller-side bargaining call via universal Endpoint protocol
            bargaining_payload = {
                "original_requirement": self.original_requirement,
                "winner_offer": current_winner
            }
            challenger_seller_result = challenger_endpoint.post(bargaining_payload)

            # 2. Parse seller bargaining response into standard candidate format
            seller_candidate_offer = None
            if isinstance(challenger_seller_result, dict):
                res_type = challenger_seller_result.get("type")
                if res_type in ("counter_offer", "alternative_offer"):
                    seller_candidate_offer = dict(challenger_seller_result)
                    req_qty = self.original_requirement.get("quantity") or (self.original_requirement.get("preferences") or {}).get("quantity") or 1
                    seller_candidate_offer.update({
                        "site": challenger_seller_result.get("site", challenger_name),
                        "product_name": challenger_seller_result.get("product_name"),
                        "price": parse_price(challenger_seller_result.get("total_price") or challenger_seller_result.get("price")),
                        "total_price": challenger_seller_result.get("total_price") or parse_price(challenger_seller_result.get("price")),
                        "unit_price": challenger_seller_result.get("unit_price"),
                        "quantity": challenger_seller_result.get("quantity", req_qty),
                        "delivery": challenger_seller_result.get("delivery", "2-3 days"),
                        "stock": challenger_seller_result.get("stock", True),
                        "type": res_type
                    })
                    if "advantages_over_winner" in challenger_seller_result:
                        seller_candidate_offer["advantages_over_winner"] = challenger_seller_result["advantages_over_winner"]
                    if "why_alternative" in challenger_seller_result:
                        seller_candidate_offer["why_alternative"] = challenger_seller_result["why_alternative"]
                elif res_type == "cannot_beat_winner":
                    seller_candidate_offer = {
                        "type": "cannot_beat_winner",
                        "site": challenger_seller_result.get("site", challenger_name),
                        "reason": challenger_seller_result.get("reason", "Cannot beat winner")
                    }

            # 3. Buyer-side BargainingAI evaluation
            round_entry = {
                "round": round_num,
                "challenger": challenger_name,
                "against": winner_before_snapshot.get("site") if winner_before_snapshot else None,
                "winner_offer_before": winner_before_snapshot,
                "result": challenger_seller_result,
                "winner_after": current_winner.get("site") if current_winner else None
            }

            if seller_candidate_offer and seller_candidate_offer.get("type") == "cannot_beat_winner":
                # Seller acknowledged it cannot beat winner
                round_entry["buyer_evaluation"] = seller_candidate_offer
            elif seller_candidate_offer and seller_candidate_offer.get("price") is not None:
                # Pass candidate through buyer-side BargainingAI for priority-aware evaluation
                buyer_eval = self.bargaining_ai.evaluate_counter_offer(
                    context_or_request=context,
                    challenger_offer=seller_candidate_offer,
                    current_winner=current_winner,
                    bargaining_history=bargaining_history
                )
                round_entry["buyer_evaluation"] = buyer_eval

                eval_type = buyer_eval.get("type")
                if eval_type == "counter_offer":
                    # Exact counter-offer that genuinely beats winner on user priorities!
                    current_winner = dict(seller_candidate_offer)
                    current_winner.update({
                        "site": buyer_eval.get("site", challenger_name),
                        "product_name": buyer_eval.get("product_name"),
                        "price": parse_price(buyer_eval.get("total_price") or buyer_eval.get("price")),
                        "total_price": buyer_eval.get("total_price") or seller_candidate_offer.get("total_price"),
                        "unit_price": buyer_eval.get("unit_price") or seller_candidate_offer.get("unit_price"),
                        "quantity": buyer_eval.get("quantity") or seller_candidate_offer.get("quantity"),
                        "delivery": buyer_eval.get("delivery", current_winner.get("delivery")),
                        "stock": buyer_eval.get("stock", True)
                    })
                    # Update ShoppingContext current_winner for subsequent challengers
                    context.current_winner = current_winner
                    round_entry["winner_after"] = current_winner["site"]

                elif eval_type == "alternative_offer":
                    # Store as alternative; do NOT replace the exact winner
                    alt_entry = dict(seller_candidate_offer)
                    alt_entry.update(buyer_eval)
                    alt_entry["price"] = parse_price(alt_entry.get("total_price") or alt_entry.get("price"))
                    alt_entry.setdefault("total_price", alt_entry["price"])
                    alt_entry.setdefault("unit_price", seller_candidate_offer.get("unit_price"))
                    alt_entry.setdefault("quantity", seller_candidate_offer.get("quantity", 1))
                    alternatives.append(alt_entry)

                elif eval_type == "cannot_beat_winner":
                    # If the seller candidate was an alternative offer, preserve it as an available alternative
                    # even if BargainingAI kept the exact winner as default.
                    if seller_candidate_offer.get("type") == "alternative_offer":
                        alternatives.append(seller_candidate_offer)
            else:
                # Malformed or unparseable seller bargaining response
                round_entry["buyer_evaluation"] = {
                    "type": "cannot_beat_winner",
                    "site": challenger_name,
                    "reason": "Seller returned invalid or empty bargaining offer."
                }

            bargaining_history.append(round_entry)
            round_num += 1

        return {
            "initial_offers": initial_offers,
            "initial_winner": initial_winner_snapshot,
            "final_winner": current_winner,
            "alternatives": alternatives,
            "bargaining_history": bargaining_history,
            "context": context
        }
