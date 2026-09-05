"""
M1: Decision AI.

Evaluates candidate seller offers against the user's original request,
structured requirements, and user priorities from M2 to select the best offer.

Interface:
    DecisionAI(llm=...).decide(context) -> Dict[str, Any]
    where context can be a ShoppingContext instance or a dictionary from get_decision_context().

Output structure:
    {
        "winner": {
            "site": "...",
            "product_name": "...",
            "price": ...,
            "delivery": "...",
            "stock": True
        },
        "reasoning": "..."
    }
"""
import json
import re
from typing import Dict, Any, List, Optional, Union

try:
    from hh.llm.llm import LLM
    from hh.contract import ShoppingContext
except ImportError:
    from llm.llm import LLM
    from contract import ShoppingContext


DECISION_AI_SYSTEM_PROMPT = """You are the buyer-side Decision AI in the House Help (HH) system.
Your only job is to select the BEST seller offer for the user from the supplied list of offers.

CRITICAL DECISION PRINCIPLES:
1. RESPECT USER PRIORITIES (FROM M2):
   - Priority "high" means the criterion matters strongly to the user.
   - Priority "medium" means it matters moderately.
   - Priority "low" means it matters less or the user explicitly de-emphasized it.
   - For example:
     * If priorities={"price": "high"}, lower price dominates the decision.
     * If priorities={"delivery": "high", "price": "low"}, a faster delivery offer beats a cheaper but slower offer.
     * If priorities={"price": "high", "delivery": "high"}, both matter; weigh both to find the best balance.
   - Do NOT optimize or invent criteria that the user never prioritized.

2. RESPECT USER REQUIREMENTS:
   - Obvious constraints in requirements (such as max budget or product name) must be respected.
   - Decision AI chooses among acceptable supplied offers; it cannot violate user constraints.

3. STRICT SELLER OFFER INTEGRITY:
   - The winner MUST correspond EXACTLY to one of the supplied seller offers.
   - Do NOT invent a seller, product, price, delivery, or stock.
   - Do NOT alter or combine offer values.
   - Compare ONLY the supplied offers.

4. OUTPUT FORMAT:
   Return ONLY a valid raw JSON object with this exact structure:
   {
       "winner": {
           "site": "<site name of the chosen offer>",
           "product_name": "<product name from chosen offer>",
           "price": <exact integer price from chosen offer>,
           "delivery": "<exact delivery string from chosen offer>",
           "stock": <boolean stock status from chosen offer>
       },
       "reasoning": "<concise explanation of why this offer best satisfies requirements and priorities>"
   }
   No markdown code blocks, no explanation, no conversational filler. Raw JSON only.
"""


class DecisionAI:

    def __init__(self, llm: Optional[LLM] = None):
        self.llm = llm or LLM(
            system_prompt=DECISION_AI_SYSTEM_PROMPT
        )

    def decide(
        self,
        context_or_request: Union[ShoppingContext, Dict[str, Any], str],
        requirements: Optional[Dict[str, Any]] = None,
        priorities: Optional[Dict[str, Any]] = None,
        offers: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Chooses the best seller offer from the supplied decision context.

        Accepts either:
        1. A ShoppingContext instance
        2. A dictionary matching ShoppingContext.get_decision_context()
        3. Explicit positional arguments: (original_request, requirements, priorities, offers)
        """
        # 1. Unify input into standard decision context
        if hasattr(context_or_request, "get_decision_context"):
            decision_ctx = context_or_request.get_decision_context()
        elif isinstance(context_or_request, ShoppingContext):
            decision_ctx = context_or_request.get_decision_context()
        elif isinstance(context_or_request, dict):
            decision_ctx = {
                "original_request": context_or_request.get("original_request", ""),
                "requirements": context_or_request.get("requirements") or {},
                "priorities": context_or_request.get("priorities") or {},
                "offers": context_or_request.get("offers") or []
            }
        elif isinstance(context_or_request, str):
            decision_ctx = {
                "original_request": context_or_request,
                "requirements": requirements or {},
                "priorities": priorities or {},
                "offers": offers or []
            }
        else:
            raise ValueError("Invalid context passed to DecisionAI.decide().")

        orig_request = decision_ctx.get("original_request", "")
        reqs = decision_ctx.get("requirements") or {}
        priors = decision_ctx.get("priorities") or {}
        supplied_offers = decision_ctx.get("offers") or []

        if not supplied_offers:
            raise ValueError("Cannot decide winner: no seller offers supplied.")

        # 2. Build LLM prompt
        prompt = (
            f"ORIGINAL USER SHOPPING REQUEST:\n\"{orig_request}\"\n\n"
            f"USER STRUCTURED REQUIREMENTS:\n{json.dumps(reqs, indent=2)}\n\n"
            f"USER PRIORITIES (M2):\n{json.dumps(priors, indent=2)}\n\n"
            f"AVAILABLE SELLER OFFERS:\n{json.dumps(supplied_offers, indent=2)}\n\n"
            f"TASK:\n"
            f"Select the single best seller offer that satisfies the requirements and best matches the user priorities.\n"
            f"Return ONLY valid raw JSON with 'winner' and 'reasoning'."
        )

        raw_output = self.llm.generate(prompt)
        if not raw_output or not isinstance(raw_output, str):
            raise RuntimeError("Decision AI received empty response from LLM.")

        cleaned = raw_output.strip()
        # Clean markdown code blocks if present
        if cleaned.startswith("```json"):
            cleaned = cleaned[len("```json"):].strip()
        elif cleaned.startswith("```"):
            cleaned = cleaned[len("```"):].strip()
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3].strip()

        # 3. Parse JSON
        parsed = None
        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
            if match:
                try:
                    parsed = json.loads(match.group(1))
                except json.JSONDecodeError as err:
                    raise ValueError(f"Decision AI produced malformed JSON: {cleaned}") from err
            else:
                raise ValueError(f"Decision AI produced non-JSON response: {cleaned}")

        if not isinstance(parsed, dict):
            raise ValueError(f"Decision AI output is not a JSON object: {parsed}")

        # 4. Strict Validation of Winner
        winner = parsed.get("winner")
        reasoning = parsed.get("reasoning")

        if not winner or not isinstance(winner, dict):
            raise ValueError(f"Decision AI output missing 'winner' object: {parsed}")

        if not reasoning or not isinstance(reasoning, str) or not reasoning.strip():
            raise ValueError("Decision AI output missing valid 'reasoning' explanation.")

        winner_site = winner.get("site")
        if not winner_site:
            raise ValueError("Decision AI winner missing 'site' identifier.")

        # Find matching offer among supplied offers
        matching_offer = None
        for off in supplied_offers:
            if not isinstance(off, dict):
                continue
            if off.get("site") == winner_site:
                # Check price consistency
                if "price" in winner and "price" in off and winner["price"] != off["price"]:
                    raise ValueError(
                        f"Decision AI invented or altered price for {winner_site}: "
                        f"offered {off.get('price')} vs decided {winner.get('price')}"
                    )
                matching_offer = off
                break

        if not matching_offer:
            raise ValueError(
                f"Decision AI winner '{winner_site}' does not correspond to any supplied offer: "
                f"{[o.get('site') for o in supplied_offers if isinstance(o, dict)]}"
            )

        # Standardize winner dictionary with verified values from supplied offer
        validated_winner = dict(matching_offer)
        validated_winner.update({
            "site": matching_offer.get("site"),
            "product_name": matching_offer.get("product_name"),
            "price": matching_offer.get("price"),
            "delivery": matching_offer.get("delivery"),
            "stock": matching_offer.get("stock", True)
        })

        return {
            "winner": validated_winner,
            "reasoning": reasoning.strip()
        }
