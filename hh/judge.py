"""
M1: Judge AI.

Independently evaluates whether the Decision AI selected the correct winning seller offer.
Examines original user request, structured requirements, M2 user priorities, all supplied seller offers,
and Decision AI's proposed winner and reasoning.

Interface:
    JudgeAI(llm=...).judge(
        context_or_request,
        proposed_winner=None,
        reasoning="",
        requirements=None,
        priorities=None,
        offers=None
    ) -> Dict[str, Any]

Output structures:
    If verdict == "approved":
    {
        "verdict": "approved",
        "reasoning": "..."
    }

    If verdict == "rejected":
    {
        "verdict": "rejected",
        "corrected_winner": {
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


JUDGE_AI_SYSTEM_PROMPT = """You are the buyer-side independent Judge AI in the House Help (HH) system.
Your only job is to independently evaluate whether the Decision AI selected the correct winning seller offer for the user.

CRITICAL JUDGING PRINCIPLES:
1. INDEPENDENT OBJECTIVE EVALUATION:
   - Do NOT blindly trust or default to the Decision AI's proposed winner or reasoning.
   - Decision AI reasoning is evidence to review, NOT authority.
   - You must independently compare all supplied seller offers against the user's original request, requirements, and priorities.

2. REQUIREMENTS VS PRIORITIES:
   - Requirements are hard constraints (e.g. max price budget, product specifications). Offers violating hard requirements CANNOT be accepted.
   - Priorities (from M2) define what matters more when comparing acceptable offers ("high", "medium", "low").
   - If priorities={"price": "high"}, the lowest price among acceptable offers should win.
   - If priorities={"delivery": "high", "price": "low"}, faster delivery correctly beats a cheaper slower offer.
   - If priorities={"price": "high", "delivery": "high"}, both matter; weigh both.
   - NEVER invent or optimize criteria that the user did not prioritize.

3. VERDICT & CORRECTED WINNER:
   - If Decision AI's proposed winner is the best and valid choice:
     Set "verdict": "approved".
     Omit "corrected_winner" (or set null).
   - If Decision AI's proposed winner is incorrect or violates constraints:
     Set "verdict": "rejected".
     Provide "corrected_winner", which MUST correspond EXACTLY to one of the supplied seller offers.
     Do NOT invent a seller, price, delivery, or product.
     Do NOT alter or modify offer values.

4. OUTPUT FORMAT:
   Return ONLY a valid raw JSON object.
   If approved:
   {
       "verdict": "approved",
       "reasoning": "<concise explanation of why the proposed winner is correct>"
   }
   If rejected:
   {
       "verdict": "rejected",
       "corrected_winner": {
           "site": "<site of the correct offer>",
           "product_name": "<product name of the correct offer>",
           "price": <exact integer price of the correct offer>,
           "delivery": "<exact delivery string of the correct offer>",
           "stock": <boolean stock status of the correct offer>
       },
       "reasoning": "<concise explanation of why the proposed winner was rejected and why the corrected winner is chosen>"
   }
   No markdown code blocks, no explanation, no conversational filler. Raw JSON only.
"""


class JudgeAI:

    def __init__(self, llm: Optional[LLM] = None):
        self.llm = llm or LLM(
            system_prompt=JUDGE_AI_SYSTEM_PROMPT
        )

    def judge(
        self,
        context_or_request: Union[ShoppingContext, Dict[str, Any], str],
        proposed_winner: Optional[Dict[str, Any]] = None,
        reasoning: str = "",
        requirements: Optional[Dict[str, Any]] = None,
        priorities: Optional[Dict[str, Any]] = None,
        offers: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Independently reviews Decision AI's proposed winner and returns approval or rejection with a corrected winner.

        Accepts:
        1. A ShoppingContext instance (paired with proposed_winner and reasoning)
        2. A dictionary from ShoppingContext.get_judge_context(...)
        3. Explicit positional/keyword arguments
        """
        # 1. Unify input into standard judge context
        if hasattr(context_or_request, "get_judge_context") or isinstance(context_or_request, ShoppingContext):
            if not proposed_winner or not isinstance(proposed_winner, dict):
                raise ValueError("proposed_winner must be provided when passing ShoppingContext to judge().")
            judge_ctx = context_or_request.get_judge_context(
                proposed_winner=proposed_winner,
                reasoning=reasoning
            )
        elif isinstance(context_or_request, dict):
            # Could already be get_judge_context() format or a general dict
            judge_ctx = {
                "original_request": context_or_request.get("original_request", ""),
                "requirements": context_or_request.get("requirements") or {},
                "priorities": context_or_request.get("priorities") or {},
                "offers": context_or_request.get("offers") or [],
                "proposed_winner": proposed_winner or context_or_request.get("proposed_winner"),
                "decision_reasoning": reasoning or context_or_request.get("decision_reasoning", "")
            }
        elif isinstance(context_or_request, str):
            judge_ctx = {
                "original_request": context_or_request,
                "requirements": requirements or {},
                "priorities": priorities or {},
                "offers": offers or [],
                "proposed_winner": proposed_winner,
                "decision_reasoning": reasoning
            }
        else:
            raise ValueError("Invalid context passed to JudgeAI.judge().")

        orig_request = judge_ctx.get("original_request", "")
        reqs = judge_ctx.get("requirements") or {}
        priors = judge_ctx.get("priorities") or {}
        supplied_offers = judge_ctx.get("offers") or []
        cand_winner = judge_ctx.get("proposed_winner")
        cand_reasoning = judge_ctx.get("decision_reasoning", "")

        if not supplied_offers:
            raise ValueError("Cannot judge decision: no seller offers supplied.")

        if not cand_winner or not isinstance(cand_winner, dict):
            raise ValueError("Cannot judge decision: valid proposed_winner must be provided.")

        # 2. Build LLM prompt
        prompt = (
            f"ORIGINAL USER SHOPPING REQUEST:\n\"{orig_request}\"\n\n"
            f"USER STRUCTURED REQUIREMENTS:\n{json.dumps(reqs, indent=2)}\n\n"
            f"USER PRIORITIES (M2):\n{json.dumps(priors, indent=2)}\n\n"
            f"AVAILABLE SELLER OFFERS:\n{json.dumps(supplied_offers, indent=2)}\n\n"
            f"DECISION AI PROPOSED WINNER:\n{json.dumps(cand_winner, indent=2)}\n\n"
            f"DECISION AI REASONING:\n\"{cand_reasoning}\"\n\n"
            f"TASK:\n"
            f"Independently evaluate whether the proposed winner is correct based on requirements and priorities.\n"
            f"Return ONLY valid raw JSON with verdict ('approved' or 'rejected') and reasoning."
        )

        raw_output = self.llm.generate(prompt)
        if not raw_output or not isinstance(raw_output, str):
            raise RuntimeError("Judge AI received empty response from LLM.")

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
                    raise ValueError(f"Judge AI produced malformed JSON: {cleaned}") from err
            else:
                raise ValueError(f"Judge AI produced non-JSON response: {cleaned}")

        if not isinstance(parsed, dict):
            raise ValueError(f"Judge AI output is not a JSON object: {parsed}")

        # 4. Deterministic Validation
        verdict = parsed.get("verdict")
        judge_reasoning = parsed.get("reasoning")

        if verdict not in ("approved", "rejected"):
            raise ValueError(f"Judge AI returned invalid verdict '{verdict}'. Must be 'approved' or 'rejected'.")

        if not judge_reasoning or not isinstance(judge_reasoning, str) or not judge_reasoning.strip():
            raise ValueError("Judge AI output missing valid 'reasoning' explanation.")

        if verdict == "approved":
            return {
                "verdict": "approved",
                "reasoning": judge_reasoning.strip()
            }

        # Handle "rejected" verdict: validate corrected_winner
        corrected_winner = parsed.get("corrected_winner")
        if not corrected_winner or not isinstance(corrected_winner, dict):
            raise ValueError("Judge AI rejected decision but failed to provide a valid 'corrected_winner' object.")

        corr_site = corrected_winner.get("site")
        if not corr_site:
            raise ValueError("Judge AI corrected_winner missing 'site' identifier.")

        matching_offer = None
        for off in supplied_offers:
            if not isinstance(off, dict):
                continue
            if off.get("site") == corr_site:
                # Check price consistency to prevent hallucinated discounts
                if "price" in corrected_winner and "price" in off and corrected_winner["price"] != off["price"]:
                    raise ValueError(
                        f"Judge AI invented or modified price for {corr_site}: "
                        f"offered {off.get('price')} vs corrected {corrected_winner.get('price')}"
                    )
                matching_offer = off
                break

        if not matching_offer:
            raise ValueError(
                f"Judge AI corrected_winner '{corr_site}' does not correspond to any supplied offer: "
                f"{[o.get('site') for o in supplied_offers if isinstance(o, dict)]}"
            )

        validated_corrected_winner = dict(matching_offer)
        validated_corrected_winner.update({
            "site": matching_offer.get("site"),
            "product_name": matching_offer.get("product_name"),
            "price": matching_offer.get("price"),
            "delivery": matching_offer.get("delivery"),
            "stock": matching_offer.get("stock", True)
        })

        return {
            "verdict": "rejected",
            "corrected_winner": validated_corrected_winner,
            "reasoning": judge_reasoning.strip()
        }
