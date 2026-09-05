"""
M2: User Priority AI.

Analyzes the buyer's original natural-language request and structured requirements
to extract the user's explicit or strongly implied priorities (importance).

Interface:
    PriorityAI.extract(original_request: str, requirements: dict) -> Dict[str, str]

Rules:
- Output is a dynamic JSON object containing criteria mapped to priority levels:
    "high" | "medium" | "low"
- Never invent unmentioned criteria.
- Only include a criterion when the user mentions it or clearly indicates it matters.
"""
import json
import re
from typing import Dict, Any, Optional

try:
    from llm.llm import LLM
except ImportError:
    from hh.llm.llm import LLM


PRIORITY_AI_SYSTEM_PROMPT = """You are the buyer-side User Priority AI in the House Help (HH) system.
Your task is to determine what criteria the buyer actually prioritizes based on their original natural-language shopping request and structured requirements.

RULES:
1. DISTINGUISH REQUIREMENTS FROM PRIORITIES:
   - A requirement is what is asked (e.g. max price 3300, deliver within 2 days).
   - A priority is how important that criterion is to the user ("high", "medium", "low").
   - Examples:
     * "Get Avatar Whey under 3300" -> price is a priority: {"price": "high"}
     * "I need Avatar Whey tomorrow, price doesn't matter" -> {"delivery": "high", "price": "low"}
     * "Get Avatar Whey under 3300 and within 2 days" -> {"price": "high", "delivery": "high"}
     * "Get the highest rated Avatar Whey" -> {"rating": "high"}
     * "Get Avatar Whey" (no criteria mentioned) -> {}

2. DYNAMIC CRITERIA ONLY:
   - Do NOT treat any field as mandatory.
   - Only include criteria that the user explicitly mentions or clearly indicates as important (e.g. "price", "delivery", "rating", "brand", "flavor", "authenticity").
   - NEVER invent, assume, or default criteria that the user did not express. If the user didn't mention delivery, DO NOT include "delivery". If the user didn't mention price, DO NOT include "price".

3. ALLOWED PRIORITY VALUES:
   - Every included criterion MUST have one of these 3 string values ONLY:
     "high", "medium", "low"
   - Do NOT use numbers or lists.

4. OUTPUT FORMAT:
   Return ONLY a valid raw JSON object representing the priorities:
   {
     "<criterion>": "high" | "medium" | "low"
   }
   If no priorities are expressed, return an empty JSON object: {}
   No markdown code blocks, no explanation, no conversational filler. Raw JSON only.
"""


class PriorityAI:

    def __init__(self, llm: Optional[LLM] = None):
        self.llm = llm or LLM(
            system_prompt=PRIORITY_AI_SYSTEM_PROMPT
        )

    def extract(self, original_request: str, requirements: Dict[str, Any] = None) -> Dict[str, str]:
        """
        Extracts dynamic user priorities from original_request and requirements.
        Returns a dict mapping criterion name to priority level ("high", "medium", "low").
        """
        if not original_request or not original_request.strip():
            return {}

        req_clean = requirements if isinstance(requirements, dict) else {}

        prompt = (
            f"ORIGINAL USER SHOPPING REQUEST:\n\"{original_request.strip()}\"\n\n"
            f"STRUCTURED REQUIREMENTS:\n{json.dumps(req_clean, indent=2)}\n\n"
            f"TASK:\n"
            f"Identify only the user's expressed priorities and assign priority levels ('high', 'medium', 'low').\n"
            f"Return ONLY the raw JSON object."
        )

        raw_output = self.llm.generate(prompt)
        if not raw_output or not isinstance(raw_output, str):
            return {}

        cleaned = raw_output.strip()
        # Strip markdown code blocks if present
        if cleaned.startswith("```json"):
            cleaned = cleaned[len("```json"):].strip()
        elif cleaned.startswith("```"):
            cleaned = cleaned[len("```"):].strip()
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3].strip()

        parsed = None
        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
            if match:
                try:
                    parsed = json.loads(match.group(1))
                except json.JSONDecodeError:
                    parsed = None

        if not isinstance(parsed, dict):
            return {}

        # Validate that values conform strictly to allowed levels ("high", "medium", "low")
        valid_priorities = {}
        allowed_levels = {"high", "medium", "low"}
        for k, v in parsed.items():
            if isinstance(k, str) and isinstance(v, str):
                v_clean = v.strip().lower()
                if v_clean in allowed_levels:
                    valid_priorities[k.strip().lower()] = v_clean

        return valid_priorities
