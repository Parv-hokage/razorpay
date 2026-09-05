"""
Shared Data Contracts for House Help (HH) Shopping Agent Pipeline.

Defines the shared data structures connecting:
- M2: User Priority AI
- M1: Decision AI + Judge AI
- M3: Priority-Aware Bargaining
- Existing HH Query, Seller Offers, Authorization, and Payment modules.

Conceptual Target Structure:
{
    "original_request": "...",
    "requirements": {
        "product_name": "...",
        "price_range": {
            "min": null,
            "max": null
        },
        "preferences": {}
    },
    "priorities": {},
    "offers": [],
    "current_winner": null
}
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class ShoppingContext:
    """
    Unified Shared Contract flowing across the HH pipeline:
    User Request -> HH Query -> Priorities (M2) -> Seller Offers -> Decision AI (M1)
    -> Judge AI (M1) -> Bargaining (M3) -> Authorization -> Payment.

    Guarantees that M1, M2, and M3 interoperate on a clean, consistent schema
    while remaining 100% backward-compatible with standard Python dictionaries.
    """
    original_request: str = ""
    requirements: Dict[str, Any] = field(default_factory=lambda: {
        "product_name": None,
        "price_range": {"min": None, "max": None},
        "preferences": {}
    })
    priorities: Dict[str, Any] = field(default_factory=dict)
    offers: List[Dict[str, Any]] = field(default_factory=list)
    current_winner: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Converts the shopping context into a standard dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ShoppingContext":
        """
        Creates a ShoppingContext instance from a dictionary, ensuring
        proper default structures are preserved.
        """
        if not isinstance(data, dict):
            return cls()

        return cls(
            original_request=data.get("original_request", "") or "",
            requirements=data.get("requirements") or {
                "product_name": None,
                "price_range": {"min": None, "max": None},
                "preferences": {}
            },
            priorities=data.get("priorities") or {},
            offers=data.get("offers") or [],
            current_winner=data.get("current_winner")
        )

    # ----------------------------------------------------------------------
    # Helper Accessors for Subsequent Stages (M1 Decision, M1 Judge, M3 Bargaining)
    # ----------------------------------------------------------------------
    def get_decision_context(self) -> Dict[str, Any]:
        """
        Provides the exact payload required by Decision AI:
        - original_request
        - requirements
        - priorities
        - offers
        """
        return {
            "original_request": self.original_request,
            "requirements": self.requirements,
            "priorities": self.priorities,
            "offers": self.offers
        }

    def get_judge_context(self, proposed_winner: Dict[str, Any], reasoning: str = "") -> Dict[str, Any]:
        """
        Provides the exact payload required by Judge AI:
        - original_request
        - requirements
        - priorities
        - offers
        - Decision AI's proposed winner
        - Decision AI's reasoning/decision
        """
        return {
            "original_request": self.original_request,
            "requirements": self.requirements,
            "priorities": self.priorities,
            "offers": self.offers,
            "proposed_winner": proposed_winner,
            "decision_reasoning": reasoning
        }

    def get_bargaining_context(self, challenger_offer: Dict[str, Any], bargaining_history: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Provides the exact payload required by Bargaining AI:
        - original_request
        - requirements
        - priorities
        - current_winner
        - challenger_offer
        - relevant previous bargaining information
        """
        return {
            "original_request": self.original_request,
            "requirements": self.requirements,
            "priorities": self.priorities,
            "current_winner": self.current_winner,
            "challenger_offer": challenger_offer,
            "bargaining_history": bargaining_history or []
        }
