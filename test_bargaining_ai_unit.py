import json
from hh.bargaining_ai import BargainingAI
from hh.contract import ShoppingContext

class MockBargainingLLM:
    def __init__(self, handler):
        self.handler = handler
        self.last_prompt = None

    def generate(self, prompt):
        self.last_prompt = prompt
        return self.handler(prompt)


# ==============================================================================
# TEST 1 — PRICE PRIORITY (Flipkart ₹3199 beats Amazon ₹3299)
# ==============================================================================
def test_1_price_priority():
    prompt_captured = []
    def handler(prompt):
        prompt_captured.append(prompt)
        return json.dumps({
            "type": "counter_offer",
            "site": "Flipkart",
            "product_name": "Avatar Whey Protein",
            "price": 3199,
            "delivery": "2-3 days",
            "stock": True,
            "advantages_over_winner": ["₹100 cheaper than Amazon on identical delivery"]
        })

    b = BargainingAI(llm=MockBargainingLLM(handler))
    res = b.evaluate_counter_offer(
        context_or_request="Get Avatar Whey under 3300",
        requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}},
        priorities={"price": "high"},
        current_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        challenger_offer={"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3199, "delivery": "2-3 days", "stock": True}
    )

    assert res["type"] == "counter_offer"
    assert res["price"] == 3199
    assert res["site"] == "Flipkart"
    assert '"price": "high"' in prompt_captured[0]
    print("[PASS] TEST 1: Price priority correctly identified cheaper exact counter_offer.")


# ==============================================================================
# TEST 2 — DELIVERY PRIORITY (Flipkart 1-day ₹3299 beats Amazon 5-7 days ₹2999)
# ==============================================================================
def test_2_delivery_priority():
    def handler(prompt):
        return json.dumps({
            "type": "counter_offer",
            "site": "Flipkart",
            "product_name": "Avatar Whey Protein",
            "price": 3299,
            "delivery": "1 day",
            "stock": True,
            "advantages_over_winner": ["1-day delivery beats Amazon's 5-7 days for high delivery priority"]
        })

    b = BargainingAI(llm=MockBargainingLLM(handler))
    res = b.evaluate_counter_offer(
        context_or_request="I need Avatar Whey tomorrow, price doesn't matter",
        requirements={"product_name": "Avatar Whey Protein"},
        priorities={"delivery": "high", "price": "low"},
        current_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 2999, "delivery": "5-7 days", "stock": True},
        challenger_offer={"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "1 day", "stock": True}
    )

    assert res["type"] == "counter_offer"
    assert res["delivery"] == "1 day"
    print("[PASS] TEST 2: Delivery priority recognized faster challenger as better deal despite higher price.")


# ==============================================================================
# TEST 3 — BOTH PRIORITIES (Prompt receives both priorities)
# ==============================================================================
def test_3_both_priorities():
    prompts = []
    def handler(prompt):
        prompts.append(prompt)
        return json.dumps({
            "type": "counter_offer",
            "site": "Flipkart",
            "product_name": "Avatar Whey Protein",
            "price": 3199,
            "delivery": "5 days",
            "stock": True,
            "advantages_over_winner": ["Cheaper by ₹100"]
        })

    b = BargainingAI(llm=MockBargainingLLM(handler))
    res = b.evaluate_counter_offer(
        context_or_request="Avatar Whey under 3300 fast",
        requirements={"product_name": "Avatar Whey Protein"},
        priorities={"price": "high", "delivery": "high"},
        current_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True},
        challenger_offer={"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3199, "delivery": "5 days", "stock": True}
    )

    p = prompts[0]
    assert '"price": "high"' in p
    assert '"delivery": "high"' in p
    assert res["type"] == "counter_offer"
    print("[PASS] TEST 3: Both priorities reached the bargaining AI prompt.")


# ==============================================================================
# TEST 4 — PRICE ONLY (Delivery is not invented)
# ==============================================================================
def test_4_price_only():
    prompts = []
    def handler(prompt):
        prompts.append(prompt)
        return json.dumps({
            "type": "cannot_beat_winner",
            "site": "Flipkart",
            "reason": "Price is equal (₹3299) and price is user's only priority; faster delivery does not beat winner."
        })

    b = BargainingAI(llm=MockBargainingLLM(handler))
    res = b.evaluate_counter_offer(
        context_or_request="Avatar Whey under 3300",
        requirements={"product_name": "Avatar Whey Protein"},
        priorities={"price": "high"},
        current_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True},
        challenger_offer={"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "1 day", "stock": True}
    )

    priorities_section = prompts[0].split("USER PRIORITIES (M2):")[1].split("CURRENT WINNER OFFER:")[0]
    assert "delivery" not in priorities_section
    assert res["type"] == "cannot_beat_winner"
    print("[PASS] TEST 4: Verified delivery is not invented as priority when only price is prioritized.")


# ==============================================================================
# TEST 5 — DIFFERENT PRODUCT (Alternative Offer, not Counter-Offer)
# ==============================================================================
def test_5_different_product():
    # Model returns alternative_offer
    def handler(prompt):
        return json.dumps({
            "type": "alternative_offer",
            "site": "Flipkart",
            "product_name": "MuscleBlaze Whey",
            "price": 2999,
            "delivery": "2-3 days",
            "stock": True,
            "why_alternative": ["Lower price alternative brand"]
        })

    b = BargainingAI(llm=MockBargainingLLM(handler))
    res = b.evaluate_counter_offer(
        context_or_request="Get Avatar Whey",
        requirements={"product_name": "Avatar Whey Protein"},
        priorities={"price": "high"},
        current_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        challenger_offer={"site": "Flipkart", "product_name": "MuscleBlaze Whey", "price": 2999, "delivery": "2-3 days", "stock": True}
    )

    assert res["type"] == "alternative_offer"
    assert res["product_name"] == "MuscleBlaze Whey"

    # Also test strict validator: if LLM mistakenly returns type "counter_offer" for different product, validator raises ValueError
    def bad_handler(prompt):
        return json.dumps({
            "type": "counter_offer",
            "site": "Flipkart",
            "product_name": "MuscleBlaze Whey",
            "price": 2999,
            "delivery": "2-3 days",
            "stock": True
        })

    b_bad = BargainingAI(llm=MockBargainingLLM(bad_handler))
    try:
        b_bad.evaluate_counter_offer(
            context_or_request="Get Avatar Whey",
            requirements={"product_name": "Avatar Whey Protein"},
            priorities={"price": "high"},
            current_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
            challenger_offer={"site": "Flipkart", "product_name": "MuscleBlaze Whey", "price": 2999, "delivery": "2-3 days", "stock": True}
        )
        assert False, "Should have raised ValueError for alternative product labeled as counter_offer!"
    except ValueError as e:
        assert "classified alternative product" in str(e)
        print(f"[PASS] TEST 5: Different product correctly classified as alternative_offer (and counter_offer rejected: {e})")


# ==============================================================================
# TEST 6 — CANNOT BEAT WINNER (More expensive on price priority)
# ==============================================================================
def test_6_cannot_beat_winner():
    def handler(prompt):
        return json.dumps({
            "type": "cannot_beat_winner",
            "site": "Flipkart",
            "reason": "Price is higher (₹3399 vs ₹3299) on exact product with identical delivery."
        })

    b = BargainingAI(llm=MockBargainingLLM(handler))
    res = b.evaluate_counter_offer(
        context_or_request="Avatar Whey under 3300",
        requirements={"product_name": "Avatar Whey Protein"},
        priorities={"price": "high"},
        current_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        challenger_offer={"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3399, "delivery": "2-3 days", "stock": True}
    )

    assert res["type"] == "cannot_beat_winner"
    assert "higher" in res["reason"]
    print("[PASS] TEST 6: Higher price challenger correctly returned cannot_beat_winner.")


# ==============================================================================
# TEST 7 — HARD PRICE LIMIT (Challenger violates user budget)
# ==============================================================================
def test_7_hard_price_limit():
    # If LLM erroneously tries to classify ₹3500 offer as counter_offer when budget is 3300:
    def handler(prompt):
        return json.dumps({
            "type": "counter_offer",
            "site": "Flipkart",
            "product_name": "Avatar Whey Protein",
            "price": 3500,
            "delivery": "1 day",
            "stock": True
        })

    b = BargainingAI(llm=MockBargainingLLM(handler))
    try:
        b.evaluate_counter_offer(
            context_or_request="Avatar Whey under 3300",
            requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}},
            priorities={"delivery": "high"},
            current_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
            challenger_offer={"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3500, "delivery": "1 day", "stock": True}
        )
        assert False, "Should have raised ValueError for hard price limit breach!"
    except ValueError as e:
        assert "violates hard user max price requirement" in str(e)
        print(f"[PASS] TEST 7: Hard price limit violation strictly rejected by validator: {e}")


# ==============================================================================
# TEST 8 — SHOPPING CONTEXT (get_bargaining_context passes all fields)
# ==============================================================================
def test_8_shopping_context():
    ctx = ShoppingContext(
        original_request="Need Avatar Whey under 3300 fast",
        requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}},
        priorities={"price": "high", "delivery": "high"},
        current_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True}
    )
    challenger = {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3199, "delivery": "2-3 days", "stock": True}

    prompts = []
    def handler(prompt):
        prompts.append(prompt)
        return json.dumps({
            "type": "counter_offer",
            "site": "Flipkart",
            "product_name": "Avatar Whey Protein",
            "price": 3199,
            "delivery": "2-3 days",
            "stock": True,
            "advantages_over_winner": ["₹100 cheaper"]
        })

    b = BargainingAI(llm=MockBargainingLLM(handler))
    res = b.evaluate_counter_offer(ctx, challenger_offer=challenger)

    p = prompts[0]
    assert "Need Avatar Whey under 3300 fast" in p
    assert '"max": 3300' in p
    assert '"price": "high"' in p
    assert '"site": "Amazon"' in p
    assert '"site": "Flipkart"' in p
    assert res["type"] == "counter_offer"
    print("[PASS] TEST 8: ShoppingContext integrated with get_bargaining_context() successfully.")


# ==============================================================================
# TEST 9 — BARGAINING HISTORY (History correctly passed to prompt)
# ==============================================================================
def test_9_bargaining_history():
    history = [
        {"round": 1, "challenger": "ThirdSeller", "result": {"type": "cannot_beat_winner"}}
    ]
    prompts = []
    def handler(prompt):
        prompts.append(prompt)
        return json.dumps({
            "type": "cannot_beat_winner",
            "site": "Flipkart",
            "reason": "Cannot beat winner"
        })

    b = BargainingAI(llm=MockBargainingLLM(handler))
    b.evaluate_counter_offer(
        context_or_request="Avatar Whey",
        requirements={"product_name": "Avatar Whey Protein"},
        priorities={"price": "high"},
        current_winner={"site": "Amazon", "product_name": "Avatar Whey", "price": 3299},
        challenger_offer={"site": "Flipkart", "product_name": "Avatar Whey", "price": 3399},
        bargaining_history=history
    )

    assert "ThirdSeller" in prompts[0]
    assert "cannot_beat_winner" in prompts[0]
    print("[PASS] TEST 9: Bargaining history confirmed present in prompt.")


# ==============================================================================
# TEST 10 — INVALID AI OUTPUT (Clear error, no silent fallback)
# ==============================================================================
def test_10_invalid_ai_output():
    # 1. Non-JSON response
    b1 = BargainingAI(llm=MockBargainingLLM(lambda p: "Not json"))
    try:
        b1.evaluate_counter_offer(
            context_or_request="Avatar Whey",
            requirements={},
            priorities={},
            current_winner={"site": "Amazon", "price": 3299},
            challenger_offer={"site": "Flipkart", "price": 3199}
        )
        assert False, "Should have failed on malformed JSON"
    except ValueError as e:
        assert "produced non-JSON response" in str(e)

    # 2. Invalid outcome type
    b2 = BargainingAI(llm=MockBargainingLLM(lambda p: json.dumps({"type": "maybe_offer"})))
    try:
        b2.evaluate_counter_offer(
            context_or_request="Avatar Whey",
            requirements={},
            priorities={},
            current_winner={"site": "Amazon", "price": 3299},
            challenger_offer={"site": "Flipkart", "price": 3199}
        )
        assert False, "Should have failed on invalid outcome type"
    except ValueError as e:
        assert "invalid outcome type 'maybe_offer'" in str(e)

    # 3. Altered challenger price
    b3 = BargainingAI(llm=MockBargainingLLM(lambda p: json.dumps({
        "type": "counter_offer",
        "site": "Flipkart",
        "product_name": "Avatar Whey",
        "price": 2500 # Challenger was 3199
    })))
    try:
        b3.evaluate_counter_offer(
            context_or_request="Avatar Whey",
            requirements={"product_name": "Avatar Whey"},
            priorities={},
            current_winner={"site": "Amazon", "price": 3299},
            challenger_offer={"site": "Flipkart", "product_name": "Avatar Whey", "price": 3199}
        )
        assert False, "Should have failed on altered price"
    except ValueError as e:
        assert "invented or altered challenger price" in str(e)

    print("[PASS] TEST 10: Malformed JSON, invalid types, and altered prices strictly rejected without silent fallback.")


if __name__ == "__main__":
    test_1_price_priority()
    test_2_delivery_priority()
    test_3_both_priorities()
    test_4_price_only()
    test_5_different_product()
    test_6_cannot_beat_winner()
    test_7_hard_price_limit()
    test_8_shopping_context()
    test_9_bargaining_history()
    test_10_invalid_ai_output()
    print("\nALL 10 M3 BARGAINING UNIT TESTS PASSED SUCCESSFULLY!")
