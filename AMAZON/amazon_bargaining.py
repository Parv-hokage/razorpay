"""
Amazon Bargaining Engine (Simplified & LLM-Driven).

Strategy: Service-First
1. Prefer the EXACT product requested by the buyer.
2. If quantity = 2:
   - Give a TOTAL 5% bulk discount (2.5% off each unit).
   - Example: ₹1000 each -> ₹975 each -> ₹1950 total.
3. If quantity > 2:
   - Do NOT automatically apply the 5% bulk discount.
4. Amazon can improve/offer better delivery where the catalogue allows it.
5. Emphasize delivery/service advantages rather than cutting prices arbitrarily.
6. The catalogue + simple rules provide the facts; the LLM makes the decision and formulates the response.
"""
import json
import re

try:
    from SHOPKEEPER.llm import LLM
except ImportError:
    from llm import LLM


AMAZON_BARGAINING_SYSTEM_PROMPT = """You are Amazon's seller bargaining AI.
You follow a SERVICE-FIRST strategy:
1. Prefer the EXACT product requested by the buyer.
2. Emphasize fast delivery, official warranty, authentic stock, and service guarantees rather than cutting price.
3. When applicable, apply the 5% total bulk discount for quantity 2 (computed for you as unit_price).
4. Only propose an alternative product if the exact product is not competitive and an alternative in your catalogue provides a genuine, clear advantage.

Choose ONE outcome and return raw JSON ONLY:

Outcome 1: Exact Counter-Offer ("type": "counter_offer")
{
  "type": "counter_offer",
  "site": "Amazon",
  "product_name": "<exact product name>",
  "price": <unit price as integer>,
  "delivery": "<delivery timeframe>",
  "stock": true,
  "advantages_over_winner": [
    "<service/delivery/bulk discount advantages>"
  ]
}

Outcome 2: Alternative Offer ("type": "alternative_offer")
{
  "type": "alternative_offer",
  "site": "Amazon",
  "product_name": "<alternative product name>",
  "price": <unit price as integer>,
  "delivery": "<delivery timeframe>",
  "stock": true,
  "why_alternative": [
    "<factual reasons why this alternative is offered>"
  ]
}

Outcome 3: Cannot Beat Winner ("type": "cannot_beat_winner")
{
  "type": "cannot_beat_winner",
  "site": "Amazon",
  "reason": "<clear explanation why Amazon cannot beat the winner>"
}

No markdown code blocks, no conversational preamble. Return ONLY valid JSON.
"""


class AmazonBargaining:

    def __init__(self, catalogue=None):
        self.catalogue = catalogue
        self.llm = LLM(
            system_prompt=AMAZON_BARGAINING_SYSTEM_PROMPT
        )

    def get_catalogue_products(self) -> dict:
        if self.catalogue and hasattr(self.catalogue, "products"):
            return self.catalogue.products
        return {}

    def extract_quantity(self, requirement: dict) -> int:
        """Extracts requested quantity from requirements (defaults to 1)."""
        if not requirement:
            return 1
        qty = requirement.get("quantity")
        if qty is not None:
            try:
                return int(qty)
            except (ValueError, TypeError):
                pass
        prefs = requirement.get("preferences") or {}
        if isinstance(prefs, dict):
            qty = prefs.get("quantity") or prefs.get("units") or prefs.get("qty")
            if qty is not None:
                try:
                    return int(qty)
                except (ValueError, TypeError):
                    pass
        return 1

    def calculate_bulk_pricing(self, base_price: int, quantity: int) -> dict:
        """
        Amazon Simple Rule:
        - quantity = 1 -> normal price (no bulk discount)
        - quantity = 2 -> total 5% bulk discount (2.5% off each unit: price * 0.975)
        - quantity > 2 -> no automatic bulk discount
        """
        if base_price is None:
            return {"unit_price": None, "total_price": None, "discount_applied": False, "note": "No price"}

        if quantity == 2:
            original_total = base_price * 2
            discount_amount = round(original_total * 0.05, 2)
            final_total = round(original_total - discount_amount, 2)
            unit_price = round(final_total / 2, 2)
            return {
                "unit_price": unit_price,
                "total_price": final_total,
                "quantity": 2,
                "original_unit_price": base_price,
                "original_total": original_total,
                "bulk_discount_percent": 5,
                "discount_amount": discount_amount,
                "final_total": final_total,
                "discount_applied": True,
                "note": f"5% total bulk discount for 2 units (₹{base_price} x 2 = ₹{original_total} -> ₹{final_total} total, saved ₹{discount_amount})"
            }
        elif quantity > 2:
            total = base_price * quantity
            return {
                "unit_price": base_price,
                "total_price": total,
                "quantity": quantity,
                "original_unit_price": base_price,
                "original_total": total,
                "bulk_discount_percent": 0,
                "discount_amount": 0,
                "final_total": total,
                "discount_applied": False,
                "note": f"Quantity is {quantity}: No automatic bulk discount applied (requires business quote)"
            }
        else:
            return {
                "unit_price": base_price,
                "total_price": base_price,
                "quantity": 1,
                "original_unit_price": base_price,
                "original_total": base_price,
                "bulk_discount_percent": 0,
                "discount_amount": 0,
                "final_total": base_price,
                "discount_applied": False,
                "note": "Normal price (quantity = 1)"
            }

    def prepare_facts(self, original_requirement: dict, winner_offer: dict) -> dict:
        """
        Gathers raw catalogue facts and applies simple seller rules (exact match, delivery, bulk pricing).
        No complicated negotiation algorithms or dynamic margin calculations.
        """
        all_products = self.get_catalogue_products()
        req_name = (original_requirement.get("product_name") or "").strip()
        quantity = self.extract_quantity(original_requirement)

        exact_product_fact = None
        alternative_facts = []

        for name, data in all_products.items():
            if data.get("stock") is False:
                continue

            base_price = data.get("price")
            pricing = self.calculate_bulk_pricing(base_price, quantity)

            fact = {
                "product_name": name,
                "base_price": base_price,
                "effective_unit_price": pricing["unit_price"],
                "total_price": pricing["total_price"],
                "quantity": pricing.get("quantity", quantity),
                "original_unit_price": pricing.get("original_unit_price", base_price),
                "original_total": pricing.get("original_total", base_price * quantity),
                "bulk_discount_percent": pricing.get("bulk_discount_percent", 0),
                "discount_amount": pricing.get("discount_amount", 0),
                "final_total": pricing.get("final_total", pricing["total_price"]),
                "bulk_note": pricing["note"],
                "delivery": data.get("delivery", "2-3 days"),
                "service_concessions": data.get("service_concessions", []),
                "category": data.get("category", "")
            }

            if name.lower() == req_name.lower():
                exact_product_fact = fact
            else:
                # Keep relevant alternatives in the same category or matching keywords
                keywords = [w for w in req_name.lower().split() if len(w) > 2]
                name_words = name.lower()
                cat_words = str(data.get("category", "")).lower()
                if any(kw in name_words or kw in cat_words for kw in keywords):
                    alternative_facts.append(fact)

        return {
            "requested_product": req_name,
            "requested_quantity": quantity,
            "winner_offer": winner_offer,
            "exact_product": exact_product_fact,
            "available_alternatives": alternative_facts
        }

    def generate_counter_offer(self, original_requirement: dict, winner_offer: dict, competitive_candidates: dict = None) -> dict:
        """
        Presents the gathered facts to the LLM and lets the LLM formulate the response.
        """
        facts = self.prepare_facts(original_requirement, winner_offer)

        # If we don't have the product or alternatives, simple fallback
        if not facts["exact_product"] and not facts["available_alternatives"]:
            return {
                "type": "cannot_beat_winner",
                "site": "Amazon",
                "reason": f"Amazon does not have '{facts['requested_product']}' or relevant alternatives in stock."
            }

        prompt = (
            f"AMAZON SELLER FACTS:\n{json.dumps(facts, indent=2)}\n\n"
            f"CURRENT WINNER OFFER:\n{json.dumps(winner_offer, indent=2)}\n\n"
            f"Based on your Service-First strategy and the provided facts, decide whether to:\n"
            f"1. Propose exact counter_offer (preferred if Amazon has the exact product)\n"
            f"2. Propose alternative_offer (if genuine advantage exists)\n"
            f"3. Return cannot_beat_winner\n\n"
            f"Return ONLY valid raw JSON."
        )

        response_text = self.llm.generate(prompt).strip()

        if response_text.startswith("```json"):
            response_text = response_text[len("```json"):].strip()
        elif response_text.startswith("```"):
            response_text = response_text[len("```"):].strip()
        if response_text.endswith("```"):
            response_text = response_text[:-3].strip()

        try:
            parsed = json.loads(response_text)
            if isinstance(parsed, dict):
                if parsed.get("type") == "counter_offer" and facts.get("exact_product"):
                    ep = facts["exact_product"]
                    parsed.setdefault("quantity", ep.get("quantity"))
                    parsed.setdefault("unit_price", ep.get("effective_unit_price"))
                    parsed.setdefault("total_price", ep.get("total_price"))
                    parsed.setdefault("original_unit_price", ep.get("original_unit_price"))
                    parsed.setdefault("original_total", ep.get("original_total"))
                    parsed.setdefault("bulk_discount_percent", ep.get("bulk_discount_percent"))
                    parsed.setdefault("discount_amount", ep.get("discount_amount"))
                    parsed.setdefault("final_total", ep.get("final_total"))
                    if ep.get("final_total") is not None:
                        parsed["price"] = ep.get("final_total")
                elif parsed.get("type") == "alternative_offer":
                    alt_name = (parsed.get("product_name") or "").lower()
                    matched_alt = next((a for a in facts.get("available_alternatives", []) if a["product_name"].lower() == alt_name), None)
                    if not matched_alt and facts.get("available_alternatives"):
                        matched_alt = facts["available_alternatives"][0]
                    if matched_alt:
                        parsed.setdefault("quantity", matched_alt.get("quantity"))
                        parsed.setdefault("unit_price", matched_alt.get("effective_unit_price"))
                        parsed.setdefault("total_price", matched_alt.get("total_price"))
                        parsed["price"] = matched_alt.get("total_price")
            return parsed
        except json.JSONDecodeError:
            m = re.search(r"(\{.*\})", response_text, re.DOTALL)
            if m:
                try:
                    parsed = json.loads(m.group(1))
                    if isinstance(parsed, dict):
                        if parsed.get("type") == "counter_offer" and facts.get("exact_product"):
                            ep = facts["exact_product"]
                            parsed.setdefault("quantity", ep.get("quantity"))
                            parsed.setdefault("unit_price", ep.get("effective_unit_price"))
                            parsed.setdefault("total_price", ep.get("total_price"))
                            parsed.setdefault("original_unit_price", ep.get("original_unit_price"))
                            parsed.setdefault("original_total", ep.get("original_total"))
                            parsed.setdefault("bulk_discount_percent", ep.get("bulk_discount_percent"))
                            parsed.setdefault("discount_amount", ep.get("discount_amount"))
                            parsed.setdefault("final_total", ep.get("final_total"))
                            if ep.get("final_total") is not None:
                                parsed["price"] = ep.get("final_total")
                        elif parsed.get("type") == "alternative_offer":
                            alt_name = (parsed.get("product_name") or "").lower()
                            matched_alt = next((a for a in facts.get("available_alternatives", []) if a["product_name"].lower() == alt_name), None)
                            if not matched_alt and facts.get("available_alternatives"):
                                matched_alt = facts["available_alternatives"][0]
                            if matched_alt:
                                parsed.setdefault("quantity", matched_alt.get("quantity"))
                                parsed.setdefault("unit_price", matched_alt.get("effective_unit_price"))
                                parsed.setdefault("total_price", matched_alt.get("total_price"))
                                parsed["price"] = matched_alt.get("total_price")
                    return parsed
                except json.JSONDecodeError:
                    pass

        # Deterministic fallback to exact product if LLM returns unparseable output
        if facts["exact_product"]:
            ep = facts["exact_product"]
            return {
                "type": "counter_offer",
                "site": "Amazon",
                "product_name": ep["product_name"],
                "price": ep.get("final_total", ep["total_price"]),
                "total_price": ep.get("final_total", ep["total_price"]),
                "unit_price": ep.get("effective_unit_price"),
                "quantity": ep.get("quantity", 1),
                "original_unit_price": ep.get("original_unit_price"),
                "original_total": ep.get("original_total"),
                "bulk_discount_percent": ep.get("bulk_discount_percent", 0),
                "discount_amount": ep.get("discount_amount", 0),
                "final_total": ep.get("final_total", ep["total_price"]),
                "delivery": ep["delivery"],
                "stock": True,
                "advantages_over_winner": [
                    "Guaranteed authentic product with Prime delivery and Amazon service assurance."
                ]
            }

        return {
            "type": "cannot_beat_winner",
            "site": "Amazon",
            "reason": "Unable to formulate competitive offer."
        }

    def bargain(self, original_requirement: dict, winner_offer: dict) -> dict:
        """Interface conforming to seller protocol."""
        facts = self.prepare_facts(original_requirement, winner_offer)
        candidates = {}
        if facts["exact_product"]:
            candidates[facts["exact_product"]["product_name"]] = facts["exact_product"]
        for alt in facts["available_alternatives"]:
            candidates[alt["product_name"]] = alt
        return {
            "status": "candidates_prepared",
            "candidates": candidates
        }
