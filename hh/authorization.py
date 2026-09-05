"""
Authorization / Permission Component for House Help (HH).

Determines whether a proposed deal satisfies user requirements and constraints
such that it can be acted on automatically (AUTHORIZED), or requires user permission (REQUIRES_PERMISSION).

Hybrid Approach:
1. LLM handles semantic matching (e.g. "Avatar Whey" vs "Avatar Whey Protein Powder - 2.27kg").
2. Deterministic Python logic strictly validates hard constraints:
   - Price <= max price
   - Delivery <= max delivery days
   - Out of stock -> REQUIRES_PERMISSION
   - Different product / alternative product -> REQUIRES_PERMISSION
"""
import json
import re

try:
    from llm.llm import LLM
except ImportError:
    from hh.llm.llm import LLM


AUTHORIZATION_SYSTEM_PROMPT = """You are the Semantic Matching Engine for the buyer's Authorization system in House Help (HH).
Your task is to determine whether the product offered by a seller semantically matches the specific product requested by the user, accounting for natural language variations, package sizes, or flavor descriptors.

Rules:
1. If the offered product is the same core brand and product line requested by the user (e.g., "Avatar Whey" and "Avatar Whey Protein Powder - 2.27kg"), it is a SEMANTIC_MATCH.
2. If the offered product is a different brand, different product, or an alternative product (e.g., user wants "Avatar Whey" but deal is "MuscleBlaze Whey"), it is NOT a match (DIFFERENT_PRODUCT).
3. If there is ambiguity or uncertainty, classify it as AMBIGUOUS.
4. Output valid raw JSON ONLY in this format:
{
  "match_status": "SEMANTIC_MATCH" | "DIFFERENT_PRODUCT" | "AMBIGUOUS",
  "reason": "<short explanation>"
}
No markdown, no conversation, only raw JSON.
"""


def parse_numeric_price(val) -> int:
    """Extracts integer price from int, float, string, or dict."""
    if isinstance(val, (int, float)):
        return int(val)
    if isinstance(val, str):
        nums = re.findall(r"\d+", val)
        if nums:
            return int(nums[0])
    return 0


def parse_max_delivery_days(val) -> int:
    """Extracts maximum delivery days from a string like '2-3 days' or '2 days' or int."""
    if isinstance(val, (int, float)):
        return int(val)
    if isinstance(val, str):
        nums = [int(n) for n in re.findall(r"\d+", val)]
        if nums:
            return max(nums)
    return 0


class Authorization:

    def __init__(self):
        self.llm = LLM(
            system_prompt=AUTHORIZATION_SYSTEM_PROMPT
        )

    def check_product_semantic_match(self, requested_product: str, deal_product: str) -> dict:
        """
        Uses LLM to evaluate if deal_product semantically matches requested_product.
        """
        prompt = (
            f"USER REQUESTED PRODUCT: \"{requested_product}\"\n"
            f"SELLER OFFERED PRODUCT: \"{deal_product}\"\n\n"
            f"Does the seller offered product match what the user requested? "
            f"Return JSON with match_status ('SEMANTIC_MATCH', 'DIFFERENT_PRODUCT', or 'AMBIGUOUS') and reason."
        )

        response_text = self.llm.generate(prompt).strip()

        if response_text.startswith("```json"):
            response_text = response_text[len("```json"):].strip()
        elif response_text.startswith("```"):
            response_text = response_text[len("```"):].strip()
        if response_text.endswith("```"):
            response_text = response_text[:-3].strip()

        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            m = re.search(r"(\{.*\})", response_text, re.DOTALL)
            if m:
                return json.loads(m.group(1))
            return {
                "match_status": "AMBIGUOUS",
                "reason": "Failed to parse LLM semantic matching output."
            }

    def check(self, user_requirements: dict, final_deal: dict) -> dict:
        """
        Hybrid check:
        1. Explicit Hard Constraint Checks (Deterministic Python):
           - Is this explicitly marked as an 'alternative_offer'? -> REQUIRES_PERMISSION
           - Does deal price exceed max price? -> REQUIRES_PERMISSION
           - Does deal delivery exceed max delivery days? -> REQUIRES_PERMISSION
           - Is stock false? -> REQUIRES_PERMISSION
        2. Semantic Matching (LLM):
           - If product names are not identical strings, check semantic equivalence.
           - If DIFFERENT_PRODUCT or AMBIGUOUS -> REQUIRES_PERMISSION
        3. Otherwise -> AUTHORIZED
        """
        reasons = []

        # 1. Check if deal is an alternative offer
        deal_type = final_deal.get("type")
        user_permitted = final_deal.get("user_approved") or final_deal.get("user_chosen_alternative") or user_requirements.get("user_approved_alternative")
        if deal_type == "alternative_offer" and not user_permitted:
            return {
                "status": "requires_permission",
                "authorized": False,
                "reasons": ["Product is an alternative offer, not the requested product."]
            }

        # 2. Check stock
        if final_deal.get("stock") is False:
            reasons.append("Item is out of stock.")

        # 3. Check Price Limit
        deal_price = parse_numeric_price(final_deal.get("price"))
        price_range = user_requirements.get("price_range") or {}
        max_price = price_range.get("max")
        if max_price is None and "max_price" in user_requirements:
            max_price = user_requirements.get("max_price")

        if max_price is not None:
            max_price_num = parse_numeric_price(max_price)
            if deal_price > max_price_num:
                reasons.append(f"Price (₹{deal_price}) exceeds maximum authorized budget (₹{max_price_num}).")

        # 4. Check Delivery Limit
        deal_delivery_max = parse_max_delivery_days(final_deal.get("delivery"))
        max_delivery = (
            user_requirements.get("max_delivery_days")
            or user_requirements.get("delivery_time")
            or user_requirements.get("delivery")
        )
        if max_delivery is None and "preferences" in user_requirements:
            prefs = user_requirements.get("preferences") or {}
            max_delivery = (
                prefs.get("max_delivery_days")
                or prefs.get("delivery_time")
                or prefs.get("delivery_days")
                or prefs.get("delivery")
            )

        if max_delivery is not None:
            max_delivery_num = parse_max_delivery_days(max_delivery)
            if max_delivery_num > 0 and deal_delivery_max > max_delivery_num:
                reasons.append(f"Delivery ({final_deal.get('delivery')}) exceeds requested maximum ({max_delivery_num} days).")

        # 5. Semantic Product Check
        requested_product = (user_requirements.get("product_name") or "").strip()
        deal_product = (final_deal.get("product_name") or "").strip()

        if requested_product.lower() != deal_product.lower():
            semantic_result = self.check_product_semantic_match(requested_product, deal_product)
            match_status = semantic_result.get("match_status")

            if match_status != "SEMANTIC_MATCH":
                reasons.append(f"Offered product '{deal_product}' does not match requested '{requested_product}' ({semantic_result.get('reason')}).")

        # Decision
        if reasons:
            return {
                "status": "requires_permission",
                "authorized": False,
                "reasons": reasons
            }

        return {
            "status": "authorized",
            "authorized": True,
            "reasons": ["All constraints and semantic product requirements satisfied within authorized limits."]
        }
