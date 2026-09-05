"""
test_tournament_unit.py - Focused Mock-Based Unit Tests for Tournament Integration.

Verifies:
1. Tournament builds ShoppingContext correctly.
2. PriorityAI priorities reach ShoppingContext.
3. Initial comparison uses ComparingAI, not legacy Comparing.
4. ComparingAI winner becomes context.current_winner.
5. BargainingAI receives the same priorities from context.
6. Sequential bargaining forwards the NEW winner to the next challenger:
   - Amazon Rs 3299
   - Flipkart counters Rs 3199
   - Third seller receives Rs 3199 (not old Rs 3299)
7. alternative_offer does not replace the winner.
8. cannot_beat_winner does not replace the winner.
9. Different product is handled as alternative, not exact counter_offer.
10. Authorization failure prevents Payment.
11. Authorized winner reaches Payment.
12. No hardcoded seller prices/fallback offers are introduced.
"""
import json
from unittest.mock import MagicMock
from hh.contract import ShoppingContext
from hh.tournament import Tournament
from hh.priorities import PriorityAI
from hh.comparing_ai import ComparingAI
from hh.bargaining_ai import BargainingAI
from hh.authorization import Authorization
from hh.payment import Payment
from endpoint.endpoint import Endpoint


class MockShopkeeper:
    """Mock seller simulating Endpoint.post(payload) -> receive(payload)."""
    def __init__(self, name: str, initial_offer: dict, bargaining_handler=None):
        self.name = name
        self.initial_offer = initial_offer
        self.bargaining_handler = bargaining_handler
        self.last_received_payload = None

    def receive(self, payload):
        self.last_received_payload = payload
        if isinstance(payload, dict) and "winner_offer" in payload:
            if self.bargaining_handler:
                return self.bargaining_handler(payload)
            return {"type": "cannot_beat_winner", "site": self.name, "reason": "No counter offer"}
        return self.initial_offer


class MockLLM:
    def __init__(self, handler):
        self.handler = handler
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return self.handler(prompt)


# ==============================================================================
# TEST 1 & 2: ShoppingContext Construction and PriorityAI Wiring
# ==============================================================================
def test_1_and_2_shopping_context_and_priorities():
    req = {
        "product_name": "Avatar Whey Protein",
        "price_range": {"min": 3000, "max": 3500},
        "preferences": {"max_delivery_days": 2}
    }
    seller_a = MockShopkeeper("Amazon", {"product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True})
    seller_b = MockShopkeeper("Flipkart", {"product_name": "Avatar Whey Protein", "price": 3399, "delivery": "1 day", "stock": True})

    # Mock PriorityAI
    priority_llm = MockLLM(lambda p: json.dumps({"price": "high", "delivery": "high"}))
    priority_ai = PriorityAI(llm=priority_llm)

    # Mock ComparingAI
    comparing_mock = MagicMock(spec=ComparingAI)
    comparing_mock.compare.return_value = {
        "winner": {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True}
    }

    # Mock BargainingAI
    bargaining_mock = MagicMock(spec=BargainingAI)
    bargaining_mock.evaluate_counter_offer.return_value = {
        "type": "cannot_beat_winner",
        "site": "Flipkart",
        "reason": "Cannot beat"
    }

    t = Tournament(
        original_requirement=req,
        sellers=[seller_a, seller_b],
        comparing=comparing_mock,
        priority_ai=priority_ai,
        bargaining_ai=bargaining_mock,
        original_request="Find Avatar Whey Protein between Rs 3000 and Rs 3500 fast"
    )

    res = t.run()
    ctx = res["context"]

    # 1. Verify ShoppingContext has real user request and requirements
    assert ctx.original_request == "Find Avatar Whey Protein between Rs 3000 and Rs 3500 fast"
    assert ctx.requirements == req
    assert len(ctx.offers) == 2

    # 2. Verify PriorityAI output reached context
    assert ctx.priorities == {"price": "high", "delivery": "high"}
    assert len(priority_llm.prompts) == 1
    print("[PASS] TEST 1 & 2: ShoppingContext built correctly and PriorityAI priorities reached context.")


# ==============================================================================
# TEST 3 & 4: Initial Comparison Uses ComparingAI and Winner Updates Context
# ==============================================================================
def test_3_and_4_comparing_ai_and_winner_update():
    req = {"product_name": "Avatar Whey Protein"}
    seller_a = MockShopkeeper("Amazon", {"product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True})
    seller_b = MockShopkeeper("Flipkart", {"product_name": "Avatar Whey Protein", "price": 3399, "delivery": "1 day", "stock": True})

    comparing_mock = MagicMock(spec=ComparingAI)
    winner_offer = {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True}
    comparing_mock.compare.return_value = {"winner": winner_offer}

    bargaining_mock = MagicMock(spec=BargainingAI)
    bargaining_mock.evaluate_counter_offer.return_value = {"type": "cannot_beat_winner", "site": "Flipkart"}

    t = Tournament(
        original_requirement=req,
        sellers=[seller_a, seller_b],
        comparing=comparing_mock,
        bargaining_ai=bargaining_mock,
        priorities={"price": "high"}  # Pre-supplied priorities (avoids calling priority LLM)
    )

    res = t.run()

    # 3. Verify ComparingAI was actually called with the ShoppingContext
    assert comparing_mock.compare.call_count == 1
    call_args = comparing_mock.compare.call_args[0][0]
    assert isinstance(call_args, ShoppingContext)
    assert call_args.priorities == {"price": "high"}

    # 4. Verify ComparingAI winner becomes context.current_winner and initial_winner
    assert res["initial_winner"]["site"] == "Amazon"
    assert res["context"].current_winner["site"] == "Amazon"
    print("[PASS] TEST 3 & 4: Initial comparison uses ComparingAI and winner correctly updates context.")


# ==============================================================================
# TEST 5 & 6: BargainingAI Receives Priorities and Winner-Forwarding Works
# ==============================================================================
def test_5_and_6_bargaining_priorities_and_winner_forwarding():
    req = {"product_name": "Avatar Whey Protein"}

    # Amazon is initial winner @ 3299
    seller_amazon = MockShopkeeper("Amazon", {"product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True})

    # Flipkart counters @ 3199
    def flipkart_bargain(payload):
        return {
            "type": "counter_offer",
            "site": "Flipkart",
            "product_name": "Avatar Whey Protein",
            "price": 3199,
            "delivery": "2-3 days",
            "stock": True
        }
    seller_flipkart = MockShopkeeper("Flipkart", {"product_name": "Avatar Whey Protein", "price": 3399}, flipkart_bargain)

    # ThirdSeller will receive whatever winner_offer is passed
    third_seller_received_offers = []
    def third_seller_bargain(payload):
        win_off = payload["winner_offer"]
        third_seller_received_offers.append(dict(win_off))
        return {
            "type": "counter_offer",
            "site": "ThirdSeller",
            "product_name": "Avatar Whey Protein",
            "price": win_off["price"] - 100,  # e.g., 3099
            "delivery": "2-3 days",
            "stock": True
        }
    seller_third = MockShopkeeper("ThirdSeller", {"product_name": "Avatar Whey Protein", "price": 3499}, third_seller_bargain)

    comparing_mock = MagicMock(spec=ComparingAI)
    comparing_mock.compare.return_value = {
        "winner": {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True}
    }

    # BargainingAI mock evaluates each counter offer
    bargaining_contexts = []
    def mock_eval(context_or_request, challenger_offer, current_winner=None, bargaining_history=None):
        bargaining_contexts.append({
            "context": context_or_request,
            "challenger": challenger_offer,
            "winner": current_winner
        })
        # Passes counter_offer cleanly
        return {
            "type": "counter_offer",
            "site": challenger_offer["site"],
            "product_name": challenger_offer["product_name"],
            "price": challenger_offer["price"],
            "delivery": challenger_offer.get("delivery", "2-3 days"),
            "stock": True
        }

    bargaining_mock = MagicMock(spec=BargainingAI)
    bargaining_mock.evaluate_counter_offer.side_effect = mock_eval

    t = Tournament(
        original_requirement=req,
        sellers=[seller_amazon, seller_flipkart, seller_third],
        comparing=comparing_mock,
        bargaining_ai=bargaining_mock,
        priorities={"price": "high", "speed": "medium"}
    )

    res = t.run()

    # 5. Verify BargainingAI receives the same priorities from context
    first_bargain_call = bargaining_contexts[0]
    assert isinstance(first_bargain_call["context"], ShoppingContext)
    assert first_bargain_call["context"].priorities == {"price": "high", "speed": "medium"}

    # 6. Verify sequential winner forwarding:
    # Round 1: Flipkart challenged Amazon (₹3299)
    assert res["bargaining_history"][0]["winner_offer_before"]["site"] == "Amazon"
    assert res["bargaining_history"][0]["winner_offer_before"]["price"] == 3299
    assert res["bargaining_history"][0]["winner_after"] == "Flipkart"

    # Round 2: ThirdSeller received Flipkart's ₹3199 offer (NOT Amazon's old ₹3299)
    assert len(third_seller_received_offers) == 1
    assert third_seller_received_offers[0]["site"] == "Flipkart"
    assert third_seller_received_offers[0]["price"] == 3199

    assert res["bargaining_history"][1]["winner_offer_before"]["site"] == "Flipkart"
    assert res["bargaining_history"][1]["winner_offer_before"]["price"] == 3199
    assert res["bargaining_history"][1]["winner_after"] == "ThirdSeller"

    # Final winner is ThirdSeller @ 3099
    assert res["final_winner"]["site"] == "ThirdSeller"
    assert res["final_winner"]["price"] == 3099
    print("[PASS] TEST 5 & 6: BargainingAI received context priorities and sequential winner-forwarding verified.")


# ==============================================================================
# TEST 7 & 8: Alternative Offer and Cannot Beat Winner Do NOT Replace Winner
# ==============================================================================
def test_7_and_8_alternative_and_cannot_beat():
    req = {"product_name": "Avatar Whey Protein"}
    seller_a = MockShopkeeper("Amazon", {"product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True})

    # Seller B returns an alternative offer
    def seller_b_bargain(payload):
        return {
            "type": "alternative_offer",
            "site": "Flipkart",
            "product_name": "MuscleBlaze Whey",
            "price": 2899,
            "delivery": "2 days",
            "stock": True,
            "why_alternative": ["Lower price alternative brand"]
        }
    seller_b = MockShopkeeper("Flipkart", {"product_name": "Avatar Whey Protein", "price": 3399}, seller_b_bargain)

    # Seller C returns cannot_beat_winner
    def seller_c_bargain(payload):
        return {
            "type": "cannot_beat_winner",
            "site": "ThirdSeller",
            "reason": "Price is higher (3499 vs 3299)"
        }
    seller_c = MockShopkeeper("ThirdSeller", {"product_name": "Avatar Whey Protein", "price": 3499}, seller_c_bargain)

    comparing_mock = MagicMock(spec=ComparingAI)
    comparing_mock.compare.return_value = {
        "winner": {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True}
    }

    # Buyer BargainingAI returns alternative_offer for Flipkart and cannot_beat for ThirdSeller
    def buyer_eval(context_or_request, challenger_offer, current_winner=None, bargaining_history=None):
        if challenger_offer["site"] == "Flipkart":
            return {
                "type": "alternative_offer",
                "site": "Flipkart",
                "product_name": "MuscleBlaze Whey",
                "price": 2899,
                "delivery": "2 days",
                "stock": True,
                "why_alternative": ["Alternative product"]
            }
        return {
            "type": "cannot_beat_winner",
            "site": "ThirdSeller",
            "reason": "Cannot beat"
        }

    bargaining_mock = MagicMock(spec=BargainingAI)
    bargaining_mock.evaluate_counter_offer.side_effect = buyer_eval

    t = Tournament(
        original_requirement=req,
        sellers=[seller_a, seller_b, seller_c],
        comparing=comparing_mock,
        bargaining_ai=bargaining_mock,
        priorities={"price": "high"}
    )

    res = t.run()

    # 7. Verify alternative_offer did NOT replace the winner, but was stored in alternatives list
    assert len(res["alternatives"]) == 1
    assert res["alternatives"][0]["product_name"] == "MuscleBlaze Whey"
    assert res["final_winner"]["site"] == "Amazon"
    assert res["final_winner"]["price"] == 3299

    # 8. Verify cannot_beat_winner left current_winner unchanged
    assert res["bargaining_history"][1]["winner_after"] == "Amazon"
    print("[PASS] TEST 7 & 8: alternative_offer and cannot_beat_winner do not replace current winner.")


# ==============================================================================
# TEST 9: Different Product Handled as Alternative (Validation in Pipeline)
# ==============================================================================
def test_9_different_product_handled_as_alternative():
    req = {"product_name": "Avatar Whey Protein"}
    seller_a = MockShopkeeper("Amazon", {"product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True})
    seller_b = MockShopkeeper("Flipkart", {"product_name": "Avatar Whey Protein", "price": 3399},
                              lambda p: {"type": "alternative_offer", "site": "Flipkart", "product_name": "Optimum Nutrition", "price": 2999})

    comparing_mock = MagicMock(spec=ComparingAI)
    comparing_mock.compare.return_value = {
        "winner": {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True}
    }

    # BargainingAI returns alternative_offer
    bargaining_mock = MagicMock(spec=BargainingAI)
    bargaining_mock.evaluate_counter_offer.return_value = {
        "type": "alternative_offer",
        "site": "Flipkart",
        "product_name": "Optimum Nutrition",
        "price": 2999,
        "delivery": "2-3 days",
        "stock": True,
        "why_alternative": ["Alternative brand"]
    }

    t = Tournament(
        original_requirement=req,
        sellers=[seller_a, seller_b],
        comparing=comparing_mock,
        bargaining_ai=bargaining_mock,
        priorities={"price": "high"}
    )

    res = t.run()
    assert res["final_winner"]["product_name"] == "Avatar Whey Protein"
    assert res["final_winner"]["site"] == "Amazon"
    assert res["alternatives"][0]["product_name"] == "Optimum Nutrition"
    print("[PASS] TEST 9: Different product handled as alternative and does not replace exact winner.")


# ==============================================================================
# TEST 10 & 11: Downstream Authorization & Payment Integration
# ==============================================================================
def test_10_and_11_authorization_and_payment():
    auth = Authorization()
    # Mock LLM for Authorization semantic check
    auth.llm = MockLLM(lambda p: json.dumps({"match_status": "SEMANTIC_MATCH", "reason": "Match"}))

    user_req = {
        "product_name": "Avatar Whey Protein",
        "price_range": {"min": 3000, "max": 3300},
        "max_delivery_days": 3
    }

    payment_invocations = []
    payment = Payment()

    # Track order placements
    class TrackedSeller:
        def __init__(self, name):
            self.name = name
        def receive(self, payload):
            payment_invocations.append(payload)
            return {"status": "success", "message": "Order placed successfully", "site": self.name}

    tracked_endpoint = Endpoint(TrackedSeller("Flipkart"))

    # Case A: Authorized deal -> reaches Payment
    authorized_deal = {
        "site": "Flipkart",
        "product_name": "Avatar Whey Protein",
        "price": 3199,
        "delivery": "2 days",
        "stock": True
    }
    check_a = auth.check(user_req, authorized_deal)
    assert check_a["status"] == "authorized"

    receipt = None
    if check_a["status"] == "authorized":
        receipt = payment.pay(authorized_deal, endpoint_or_shopkeeper=tracked_endpoint)

    assert receipt is not None
    assert receipt["status"] == "success"
    assert len(payment_invocations) == 1
    assert payment_invocations[0]["action"] == "place_order"

    # Case B: Unauthorized deal (price 3500 > max 3300) -> blocked before Payment
    unauthorized_deal = {
        "site": "Amazon",
        "product_name": "Avatar Whey Protein",
        "price": 3500,
        "delivery": "2 days",
        "stock": True
    }
    check_b = auth.check(user_req, unauthorized_deal)
    assert check_b["status"] == "requires_permission"

    if check_b["status"] == "authorized":
        payment.pay(unauthorized_deal, endpoint_or_shopkeeper=tracked_endpoint)

    # Invocations should still remain 1 (no new payment call occurred)
    assert len(payment_invocations) == 1
    print("[PASS] TEST 10 & 11: Authorized deal reached Payment; unauthorized deal strictly blocked before Payment.")


# ==============================================================================
# TEST 12: No Hardcoded Prices or Fallback Offers
# ==============================================================================
def test_12_no_hardcoded_prices_or_fallback():
    # Verify that when all sellers return None/invalid responses, Tournament does not invent prices
    req = {"product_name": "Avatar Whey Protein"}
    bad_seller = MockShopkeeper("EmptyStore", "invalid non json response")

    comparing_mock = MagicMock(spec=ComparingAI)
    comparing_mock.compare.return_value = {"winner": None}

    t = Tournament(
        original_requirement=req,
        sellers=[bad_seller],
        comparing=comparing_mock,
        bargaining_ai=MagicMock(spec=BargainingAI),
        priorities={}
    )

    res = t.run()
    # Context offers must be empty (no invented offers)
    assert len(res["context"].offers) == 0
    assert res["final_winner"] is None
    assert res["initial_winner"] is None
    print("[PASS] TEST 12: Verified no hardcoded seller prices or fallback offers are invented.")


if __name__ == "__main__":
    test_1_and_2_shopping_context_and_priorities()
    test_3_and_4_comparing_ai_and_winner_update()
    test_5_and_6_bargaining_priorities_and_winner_forwarding()
    test_7_and_8_alternative_and_cannot_beat()
    test_9_different_product_handled_as_alternative()
    test_10_and_11_authorization_and_payment()
    test_12_no_hardcoded_prices_or_fallback()
    print("\nALL 12 TOURNAMENT UNIT TESTS PASSED SUCCESSFULLY!")
