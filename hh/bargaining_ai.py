"""
M3: Priority-Aware Bargaining AI.

Evaluates whether a challenger seller's offer beats the current winning offer
according to the buyer's original request, structured requirements, and M2 user priorities.

Interface:
    BargainingAI(llm=...).evaluate_counter_offer(
        context_or_request,
        challenger_offer=None,
        current_winner=None,
        requirements=None,
        priorities=None,
        bargaining_history=None
    ) -> Dict[str, Any]

Output structures (reusing universal project bargaining outcomes):
    1. Exact counter-offer:
       {
           "type": "counter_offer",
           "site": "...",
           "product_name": "...",
           "price": ...,
           "delivery": "...",
           "stock": True,
           "advantages_over_winner": ["..."]
       }

    2. Alternative offer:
       {
           "type": "alternative_offer",
           "site": "...",
           "product_name": "...",
           "price": ...,
           "delivery": "...",
           "stock": True,
           "why_alternative": ["..."]
       }

    3. Cannot beat winner:
       {
           "type": "cannot_beat_winner",
           "site": "...",
           "reason": "..."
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


BARGAINING_AI_SYSTEM_PROMPT = """You are the buyer-side Priority-Aware Bargaining AI in the House Help (HH) system.
Your job is to evaluate whether a challenger seller's offer genuinely beats the current winning offer according to what THIS USER actually cares about.

CRITICAL BARGAINING PRINCIPLES:
1. EVALUATE ACCORDING TO USER PRIORITIES (FROM M2):
   - Do NOT simply ask "is it cheaper?". Ask: "is this deal better according to the user's priorities?"
   - If priorities={"price": "high"}, a lower price on the exact product beats the current winner.
   - If priorities={"delivery": "high", "price": "low"}, a faster delivery offer can beat a cheaper but slower winner. Do NOT reject it merely because it costs more.
   - If priorities={"price": "high", "delivery": "high"}, both matter; weigh the trade-off.
   - If price is the only priority and prices are equal, faster delivery does NOT automatically beat the winner.
   - NEVER invent priorities (e.g. rating, brand, delivery) if they are absent from the priorities object.

2. RESPECT USER REQUIREMENTS AS HARD BOUNDARIES:
   - A challenger offer that violates hard user constraints (such as max budget price) CANNOT beat the winner.
   - Example: If max price = 3300, a challenger at 3500 CANNOT beat the winner, even if it has 1-day delivery. It must be "cannot_beat_winner".

3. EXACT PRODUCT VS ALTERNATIVE:
   - Exact product: If the challenger offers the exact same requested product and genuinely beats the winner based on user priorities, classify as "type": "counter_offer".
   - Relevant alternative product: If the challenger proposes a different product/brand in the same category that is cheaper, faster, or offers better value (e.g. MuscleBlaze Biozyme Whey for Avatar Whey Protein), classify it as "type": "alternative_offer" so the buyer can be presented with the choice. Do NOT classify a genuinely better alternative as "cannot_beat_winner" merely because the brand differs.
   - If the challenger is neither a better exact product nor an advantageous alternative under user priorities, classify as "type": "cannot_beat_winner".

4. PRESERVE OFFER INTEGRITY:
   - Copy the challenger offer's site, product_name, price, delivery, and stock EXACTLY.
   - NEVER invent or modify prices, delivery times, or products.

5. OUTPUT FORMAT:
   Return ONLY a valid raw JSON object matching one of these 3 types:

   For exact counter-offer:
   {
       "type": "counter_offer",
       "site": "<challenger site>",
       "product_name": "<exact product name>",
       "price": <exact integer price>,
       "delivery": "<exact delivery>",
       "stock": <boolean>,
       "advantages_over_winner": ["<factual advantages aligned with user priorities>"]
   }

   For alternative product offer:
   {
       "type": "alternative_offer",
       "site": "<challenger site>",
       "product_name": "<alternative product name>",
       "price": <exact integer price>,
       "delivery": "<exact delivery>",
       "stock": <boolean>,
       "why_alternative": ["<factual reasons why this alternative is proposed>"]
   }

   If challenger cannot beat winner:
   {
       "type": "cannot_beat_winner",
       "site": "<challenger site>",
       "reason": "<clear explanation of why challenger does not beat winner under user priorities and requirements>"
   }

   No markdown code blocks, no explanation, no conversational text. Raw JSON only.
"""


class BargainingAI:

    def __init__(self, llm: Optional[LLM] = None):
        self.llm = llm or LLM(
            system_prompt=BARGAINING_AI_SYSTEM_PROMPT
        )

    def evaluate_counter_offer(
        self,
        context_or_request: Union[ShoppingContext, Dict[str, Any], str],
        challenger_offer: Optional[Dict[str, Any]] = None,
        current_winner: Optional[Dict[str, Any]] = None,
        requirements: Optional[Dict[str, Any]] = None,
        priorities: Optional[Dict[str, Any]] = None,
        bargaining_history: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Evaluates challenger offer against current winner using user requirements and M2 priorities.

        Accepts:
        1. A ShoppingContext instance (paired with challenger_offer)
        2. A dictionary from ShoppingContext.get_bargaining_context(...)
        3. Explicit positional/keyword arguments
        """
        # 1. Unify input into standard bargaining context
        if hasattr(context_or_request, "get_bargaining_context") or isinstance(context_or_request, ShoppingContext):
            if not challenger_offer or not isinstance(challenger_offer, dict):
                raise ValueError("challenger_offer must be provided when passing ShoppingContext to evaluate_counter_offer().")
            b_ctx = context_or_request.get_bargaining_context(
                challenger_offer=challenger_offer,
                bargaining_history=bargaining_history
            )
        elif isinstance(context_or_request, dict):
            b_ctx = {
                "original_request": context_or_request.get("original_request", ""),
                "requirements": context_or_request.get("requirements") or {},
                "priorities": context_or_request.get("priorities") or {},
                "current_winner": current_winner or context_or_request.get("current_winner"),
                "challenger_offer": challenger_offer or context_or_request.get("challenger_offer"),
                "bargaining_history": bargaining_history or context_or_request.get("bargaining_history") or []
            }
        elif isinstance(context_or_request, str):
            b_ctx = {
                "original_request": context_or_request,
                "requirements": requirements or {},
                "priorities": priorities or {},
                "current_winner": current_winner,
                "challenger_offer": challenger_offer,
                "bargaining_history": bargaining_history or []
            }
        else:
            raise ValueError("Invalid context passed to BargainingAI.evaluate_counter_offer().")

        orig_request = b_ctx.get("original_request", "")
        reqs = b_ctx.get("requirements") or {}
        priors = b_ctx.get("priorities") or {}
        win_offer = b_ctx.get("current_winner")
        chal_offer = b_ctx.get("challenger_offer")
        b_hist = b_ctx.get("bargaining_history") or []

        if not chal_offer or not isinstance(chal_offer, dict):
            raise ValueError("Cannot evaluate bargaining: valid challenger_offer must be provided.")

        if not win_offer or not isinstance(win_offer, dict):
            raise ValueError("Cannot evaluate bargaining: valid current_winner must be provided.")

        # 2. Build LLM prompt
        prompt = (
            f"ORIGINAL USER SHOPPING REQUEST:\n\"{orig_request}\"\n\n"
            f"USER STRUCTURED REQUIREMENTS:\n{json.dumps(reqs, indent=2)}\n\n"
            f"USER PRIORITIES (M2):\n{json.dumps(priors, indent=2)}\n\n"
            f"CURRENT WINNER OFFER:\n{json.dumps(win_offer, indent=2)}\n\n"
            f"CHALLENGER SELLER OFFER:\n{json.dumps(chal_offer, indent=2)}\n\n"
            f"PREVIOUS BARGAINING HISTORY:\n{json.dumps(b_hist, indent=2)}\n\n"
            f"TASK:\n"
            f"Determine if the challenger offer genuinely beats the current winner based on the user's priorities and requirements.\n"
            f"Return ONLY raw JSON with type: 'counter_offer', 'alternative_offer', or 'cannot_beat_winner'."
        )

        raw_output = self.llm.generate(prompt)
        if not raw_output or not isinstance(raw_output, str):
            raise RuntimeError("Bargaining AI received empty response from LLM.")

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
                    raise ValueError(f"Bargaining AI produced malformed JSON: {cleaned}") from err
            else:
                raise ValueError(f"Bargaining AI produced non-JSON response: {cleaned}")

        if not isinstance(parsed, dict):
            raise ValueError(f"Bargaining AI output is not a JSON object: {parsed}")

        # 4. Strict Validation of Bargaining Outcome
        outcome_type = parsed.get("type")
        allowed_types = {"counter_offer", "alternative_offer", "cannot_beat_winner"}
        if outcome_type not in allowed_types:
            raise ValueError(f"Bargaining AI returned invalid outcome type '{outcome_type}'. Must be one of {allowed_types}.")

        chal_site = chal_offer.get("site")
        out_site = parsed.get("site")
        if out_site and chal_site and out_site != chal_site:
            raise ValueError(f"Bargaining AI output site '{out_site}' does not match challenger site '{chal_site}'.")

        # Deterministic check for hard price requirement
        req_max_price = None
        if "price_range" in reqs and isinstance(reqs["price_range"], dict):
            req_max_price = reqs["price_range"].get("max")
        if req_max_price is None and "max_price" in reqs:
            req_max_price = reqs.get("max_price")

        chal_price = chal_offer.get("price")
        if outcome_type == "counter_offer":
            # 1. Hard requirement violation check
            if req_max_price is not None and chal_price is not None and chal_price > req_max_price:
                raise ValueError(
                    f"Bargaining AI classified offer as 'counter_offer' but challenger price Rs {chal_price} "
                    f"violates hard user max price requirement of Rs {req_max_price}."
                )

            # 2. Exact product check: counter_offer must match requested product
            req_product_name = (reqs.get("product_name") or orig_request).strip().lower()
            cand_product_name = (parsed.get("product_name") or chal_offer.get("product_name") or "").strip().lower()
            if req_product_name and cand_product_name and req_product_name not in cand_product_name and cand_product_name not in req_product_name:
                raise ValueError(
                    f"Bargaining AI classified alternative product '{cand_product_name}' as 'counter_offer'. "
                    f"Requested product was '{req_product_name}'. Must be 'alternative_offer'."
                )

            # 3. Verify price integrity
            if "price" in parsed and chal_price is not None and parsed["price"] != chal_price:
                raise ValueError(
                    f"Bargaining AI invented or altered challenger price: "
                    f"offered {chal_price} vs output {parsed['price']}."
                )

            return {
                "type": "counter_offer",
                "site": chal_site,
                "product_name": chal_offer.get("product_name"),
                "price": chal_price,
                "total_price": chal_offer.get("total_price", chal_price),
                "unit_price": chal_offer.get("unit_price"),
                "quantity": chal_offer.get("quantity", 1),
                "delivery": chal_offer.get("delivery"),
                "stock": chal_offer.get("stock", True),
                "advantages_over_winner": parsed.get("advantages_over_winner", [])
            }

        elif outcome_type == "alternative_offer":
            if "price" in parsed and chal_price is not None and parsed["price"] != chal_price:
                raise ValueError(
                    f"Bargaining AI invented or altered challenger price: "
                    f"offered {chal_price} vs output {parsed['price']}."
                )
            return {
                "type": "alternative_offer",
                "site": chal_site,
                "product_name": chal_offer.get("product_name"),
                "price": chal_price,
                "total_price": chal_offer.get("total_price", chal_price),
                "unit_price": chal_offer.get("unit_price"),
                "quantity": chal_offer.get("quantity", 1),
                "delivery": chal_offer.get("delivery"),
                "stock": chal_offer.get("stock", True),
                "why_alternative": parsed.get("why_alternative", [])
            }

        else: # cannot_beat_winner
            reason = parsed.get("reason") or "Challenger cannot beat the current winner under user priorities."
            return {
                "type": "cannot_beat_winner",
                "site": chal_site,
                "reason": str(reason).strip()
            }
