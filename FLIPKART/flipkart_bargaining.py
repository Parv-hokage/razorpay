"""
Flipkart Bargaining Engine (Simplified & LLM-Driven).

Strategy: Value-First
1. Prefer the exact product when it is already a good option.
2. BUT actively look for a CHEAPER ALTERNATIVE from its own catalogue.
3. If a genuinely cheaper relevant alternative exists, propose it to the buyer.
4. The alternative should still satisfy the buyer's basic product requirement.
5. Highlight that the alternative saves money and/or has better delivery.
6. DO NOT automatically apply a fixed 10% discount.
7. DO NOT create complicated dynamic pricing/margin/negotiation algorithms.
8. The catalogue + simple rules provide the facts; the LLM makes the decision and formulates the response.
"""
import json
import re

try:
    from SHOPKEEPER.llm import LLM
except ImportError:
    from llm import LLM


FLIPKART_BARGAINING_SYSTEM_PROMPT = """You are Flipkart's seller bargaining AI.
You follow a VALUE-FIRST strategy:
1. If you have the exact product and it is a good option, you can propose it.
2. But your primary strength is finding CHEAPER ALTERNATIVES in your catalogue that satisfy the buyer's basic need.
3. When a relevant alternative is cheaper and/or has faster delivery, propose it as an "alternative_offer" and explain the savings and delivery benefits.
4. Use the actual catalogue prices provided to you. Do NOT invent prices or apply arbitrary unauthorized discounts.

Choose ONE outcome and return raw JSON ONLY:

Outcome 1: Exact Counter-Offer ("type": "counter_offer")
{
  "type": "counter_offer",
  "site": "Flipkart",
  "product_name": "<exact product name>",
  "price": <catalogue price as integer>,
  "delivery": "<delivery timeframe>",
  "stock": true,
  "advantages_over_winner": [
    "<value/delivery advantages>"
  ]
}

Outcome 2: Alternative Offer ("type": "alternative_offer")
{
  "type": "alternative_offer",
  "site": "Flipkart",
  "product_name": "<cheaper alternative product name>",
  "price": <catalogue price as integer>,
  "delivery": "<delivery timeframe>",
  "stock": true,
  "why_alternative": [
    "<how much money it saves and/or faster delivery advantages>"
  ]
}

Outcome 3: Cannot Beat Winner ("type": "cannot_beat_winner")
{
  "type": "cannot_beat_winner",
  "site": "Flipkart",
  "reason": "<clear explanation why Flipkart cannot beat the winner>"
}

No markdown code blocks, no conversational preamble. Return ONLY valid JSON.
"""


class FlipkartBargaining:

    def __init__(self, catalogue=None):
        self.catalogue = catalogue
        self.llm = LLM(
            system_prompt=FLIPKART_BARGAINING_SYSTEM_PROMPT
        )

    def get_catalogue_products(self) -> dict:
        if self.catalogue and hasattr(self.catalogue, "products"):
            return self.catalogue.products
        return {}

    def prepare_facts(self, original_requirement: dict, winner_offer: dict) -> dict:
        """
        Gathers raw catalogue facts:
        - Exact product offer (at actual catalogue price, no artificial 10% cut)
        - Relevant cheaper alternatives in catalogue
        No complicated negotiation algorithms or dynamic margin calculations.
        """
        all_products = self.get_catalogue_products()
        req_name = (original_requirement.get("product_name") or "").strip()
        winner_price = winner_offer.get("price") if winner_offer else None

        exact_product_fact = None
        cheaper_alternatives = []

        # Find exact product and alternatives
        for name, data in all_products.items():
            if data.get("stock") is False:
                continue

            price = data.get("price")
            fact = {
                "product_name": name,
                "price": price,
                "delivery": data.get("delivery", "2-3 days"),
                "value_offers": data.get("value_offers", []),
                "category": data.get("category", "")
            }

            if name.lower() == req_name.lower():
                exact_product_fact = fact
            else:
                # Check if product is in a relevant category or shares keywords
                keywords = [w for w in req_name.lower().split() if len(w) > 2]
                name_words = name.lower()
                cat_words = str(data.get("category", "")).lower()
                is_relevant = any(kw in name_words or kw in cat_words for kw in keywords)

                # Value-first fact: is it cheaper than the winner or competitor?
                if is_relevant:
                    if winner_price is not None and price is not None and price < winner_price:
                        fact["savings_vs_winner"] = winner_price - price
                        cheaper_alternatives.append(fact)
                    elif winner_price is None:
                        cheaper_alternatives.append(fact)

        # Sort cheaper alternatives by price ascending (cheapest first)
        cheaper_alternatives.sort(key=lambda x: x.get("price", float("inf")))

        return {
            "requested_product": req_name,
            "winner_offer": winner_offer,
            "exact_product": exact_product_fact,
            "cheaper_relevant_alternatives": cheaper_alternatives
        }

    def generate_counter_offer(self, original_requirement: dict, winner_offer: dict, competitive_candidates: dict = None) -> dict:
        """
        Presents the gathered facts to the LLM and lets the LLM formulate the response.
        """
        facts = self.prepare_facts(original_requirement, winner_offer)

        # If no products found at all
        if not facts["exact_product"] and not facts["cheaper_relevant_alternatives"]:
            return {
                "type": "cannot_beat_winner",
                "site": "Flipkart",
                "reason": f"Flipkart has no stock for '{facts['requested_product']}' or cheaper alternatives."
            }

        prompt = (
            f"FLIPKART SELLER FACTS:\n{json.dumps(facts, indent=2)}\n\n"
            f"CURRENT WINNER OFFER:\n{json.dumps(winner_offer, indent=2)}\n\n"
            f"Based on your Value-First strategy and the provided facts, decide whether to:\n"
            f"1. Propose a cheaper relevant alternative (actively preferred if cheaper alternative exists)\n"
            f"2. Propose exact counter_offer (if exact product is already a great option or no cheaper alternative exists)\n"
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
            return parsed
        except json.JSONDecodeError:
            m = re.search(r"(\{.*\})", response_text, re.DOTALL)
            if m:
                try:
                    return json.loads(m.group(1))
                except json.JSONDecodeError:
                    pass

        # Deterministic fallback: if cheaper alternative exists, propose it; else exact product if beats winner
        if facts["cheaper_relevant_alternatives"]:
            best_alt = facts["cheaper_relevant_alternatives"][0]
            savings = best_alt.get("savings_vs_winner", "")
            return {
                "type": "alternative_offer",
                "site": "Flipkart",
                "product_name": best_alt["product_name"],
                "price": best_alt["price"],
                "delivery": best_alt["delivery"],
                "stock": True,
                "why_alternative": [
                    f"Cheaper relevant alternative at ₹{best_alt['price']}" + (f" (saves ₹{savings})" if savings else "")
                ]
            }
        elif facts["exact_product"]:
            ep = facts["exact_product"]
            return {
                "type": "counter_offer",
                "site": "Flipkart",
                "product_name": ep["product_name"],
                "price": ep["price"],
                "delivery": ep["delivery"],
                "stock": True,
                "advantages_over_winner": ["Available with Flipkart value offers."]
            }

        return {
            "type": "cannot_beat_winner",
            "site": "Flipkart",
            "reason": "Unable to formulate competitive offer."
        }

    def bargain(self, original_requirement: dict, winner_offer: dict) -> dict:
        """Interface conforming to seller protocol."""
        facts = self.prepare_facts(original_requirement, winner_offer)
        candidates = {}
        if facts["exact_product"]:
            candidates[facts["exact_product"]["product_name"]] = facts["exact_product"]
        for alt in facts["cheaper_relevant_alternatives"]:
            candidates[alt["product_name"]] = alt
        return {
            "status": "candidates_prepared",
            "candidates": candidates
        }
