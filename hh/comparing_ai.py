"""
M1: Comparing AI Orchestration Layer.

Coordinates Decision AI and Judge AI as a unified comparison pipeline:
1. Passes ShoppingContext decision context to Decision AI.
2. Receives proposed winner and reasoning.
3. Passes the SAME ShoppingContext plus proposed winner and reasoning to Judge AI.
4. Receives Judge AI result.
5. If approved: final winner = Decision AI proposed winner.
   If rejected: final winner = Judge AI validated corrected_winner.
6. Returns structured M1 comparison result.

Interface:
    ComparingAI(decision_ai=..., judge_ai=...).compare(context) -> Dict[str, Any]
"""
from typing import Dict, Any, Optional, Union

try:
    from hh.contract import ShoppingContext
    from hh.decision import DecisionAI
    from hh.judge import JudgeAI
except ImportError:
    from contract import ShoppingContext
    from decision import DecisionAI
    from judge import JudgeAI


class ComparingAI:

    def __init__(
        self,
        decision_ai: Optional[DecisionAI] = None,
        judge_ai: Optional[JudgeAI] = None
    ):
        self.decision_ai = decision_ai or DecisionAI()
        self.judge_ai = judge_ai or JudgeAI()

    def compare(self, context: Union[ShoppingContext, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Executes the two-stage M1 comparison:
        Stage 1: Decision AI chooses proposed winner based on requirements + priorities.
        Stage 2: Judge AI independently evaluates the decision.

        Returns:
        {
            "winner": {...},
            "decision": {
                "winner": {...},
                "reasoning": "..."
            },
            "judge": {
                "verdict": "approved" | "rejected",
                "reasoning": "...",
                "corrected_winner": {...} (only if rejected)
            }
        }
        """
        # Ensure context is standard ShoppingContext
        if isinstance(context, dict):
            ctx = ShoppingContext.from_dict(context)
        elif hasattr(context, "get_decision_context"):
            ctx = context
        elif isinstance(context, ShoppingContext):
            ctx = context
        else:
            raise ValueError("ComparingAI.compare() requires a ShoppingContext or valid dictionary.")

        # Stage 1: Decision AI
        decision_result = self.decision_ai.decide(ctx)
        proposed_winner = decision_result.get("winner")
        decision_reasoning = decision_result.get("reasoning", "")

        # Stage 2: Judge AI
        judge_result = self.judge_ai.judge(
            ctx,
            proposed_winner=proposed_winner,
            reasoning=decision_reasoning
        )

        verdict = judge_result.get("verdict")
        if verdict == "approved":
            final_winner = proposed_winner
        elif verdict == "rejected":
            final_winner = judge_result.get("corrected_winner")
        else:
            raise ValueError(f"Unrecognized judge verdict: '{verdict}'.")

        # Update context current_winner if ShoppingContext instance
        ctx.current_winner = final_winner

        return {
            "winner": final_winner,
            "decision": decision_result,
            "judge": judge_result
        }
