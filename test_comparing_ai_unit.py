import json
from hh.contract import ShoppingContext
from hh.decision import DecisionAI
from hh.judge import JudgeAI
from hh.comparing_ai import ComparingAI

class MockLLM:
    def __init__(self, handler):
        self.handler = handler
        self.last_prompt = None

    def generate(self, prompt):
        self.last_prompt = prompt
        return self.handler(prompt)


# ==============================================================================
# TEST 1 — APPROVED FLOW
# ==============================================================================
def test_1_approved_flow():
    # Context
    offers = [
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3399, "delivery": "2-3 days", "stock": True}
    ]
    ctx = ShoppingContext(
        original_request="Get Avatar Whey under 3500",
        requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3500}},
        priorities={"price": "high", "delivery": "high"},
        offers=offers
    )

    decision_llm = MockLLM(lambda prompt: json.dumps({
        "winner": {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        "reasoning": "Amazon is ₹100 cheaper."
    }))

    judge_prompts = []
    def judge_handler(prompt):
        judge_prompts.append(prompt)
        return json.dumps({
            "verdict": "approved",
            "reasoning": "Amazon is correct."
        })

    judge_llm = MockLLM(judge_handler)

    comparing_ai = ComparingAI(
        decision_ai=DecisionAI(llm=decision_llm),
        judge_ai=JudgeAI(llm=judge_llm)
    )

    result = comparing_ai.compare(ctx)

    # 1. Verify final winner is Amazon
    assert result["winner"]["site"] == "Amazon"
    assert result["winner"]["price"] == 3299
    assert result["judge"]["verdict"] == "approved"

    # 2. Verify Judge received original_request, requirements, priorities, offers, Decision winner & reasoning
    j_prompt = judge_prompts[0]
    assert "Get Avatar Whey under 3500" in j_prompt
    assert '"max": 3500' in j_prompt
    assert '"price": "high"' in j_prompt
    assert '"site": "Amazon"' in j_prompt
    assert '"site": "Flipkart"' in j_prompt
    assert "Amazon is ₹100 cheaper." in j_prompt

    print("[PASS] TEST 1: Approved flow verified with full context passing to Judge.")


# ==============================================================================
# TEST 2 — REJECTED FLOW
# ==============================================================================
def test_2_rejected_flow():
    offers = [
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 2999, "delivery": "5-7 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "1 day", "stock": True}
    ]
    ctx = ShoppingContext(
        original_request="I need Avatar Whey tomorrow, price doesn't matter",
        requirements={"product_name": "Avatar Whey Protein"},
        priorities={"delivery": "high", "price": "low"},
        offers=offers
    )

    # Decision AI makes poor choice (Amazon, because cheaper despite slow delivery)
    decision_llm = MockLLM(lambda prompt: json.dumps({
        "winner": {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 2999, "delivery": "5-7 days", "stock": True},
        "reasoning": "Amazon is cheaper at ₹2999."
    }))

    # Judge AI catches it and corrects to Flipkart
    judge_llm = MockLLM(lambda prompt: json.dumps({
        "verdict": "rejected",
        "corrected_winner": {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "1 day", "stock": True},
        "reasoning": "Flipkart better satisfies the high delivery priority."
    }))

    comparing_ai = ComparingAI(
        decision_ai=DecisionAI(llm=decision_llm),
        judge_ai=JudgeAI(llm=judge_llm)
    )

    result = comparing_ai.compare(ctx)

    # 1. Final winner is Flipkart
    assert result["winner"]["site"] == "Flipkart"
    assert result["winner"]["price"] == 3299
    assert result["winner"]["delivery"] == "1 day"

    # 2. Decision AI's original proposed winner remains recorded separately
    assert result["decision"]["winner"]["site"] == "Amazon"
    assert result["judge"]["verdict"] == "rejected"
    assert result["judge"]["corrected_winner"]["site"] == "Flipkart"

    print("[PASS] TEST 2: Rejected flow verified (Judge overrides Decision to Flipkart).")


# ==============================================================================
# TEST 3 — HARD REQUIREMENT
# ==============================================================================
def test_3_hard_requirement():
    offers = [
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3500, "delivery": "1 day", "stock": True}
    ]
    ctx = ShoppingContext(
        original_request="Get Avatar Whey under 3300",
        requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}},
        priorities={"price": "high"},
        offers=offers
    )

    # Decision AI proposes Flipkart (violates budget of 3300)
    decision_llm = MockLLM(lambda prompt: json.dumps({
        "winner": {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3500, "delivery": "1 day", "stock": True},
        "reasoning": "Flipkart delivers in 1 day."
    }))

    # Judge rejects and corrects to Amazon
    judge_llm = MockLLM(lambda prompt: json.dumps({
        "verdict": "rejected",
        "corrected_winner": {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        "reasoning": "Flipkart violates hard max price requirement of 3300. Amazon is compliant."
    }))

    comparing_ai = ComparingAI(
        decision_ai=DecisionAI(llm=decision_llm),
        judge_ai=JudgeAI(llm=judge_llm)
    )

    result = comparing_ai.compare(ctx)
    assert result["winner"]["site"] == "Amazon"
    assert result["winner"]["price"] == 3299
    print("[PASS] TEST 3: Hard requirement violation rejected by Judge and corrected to Amazon.")


# ==============================================================================
# TEST 4 — SAME CONTEXT
# ==============================================================================
def test_4_same_context():
    offers = [
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3399, "delivery": "2 days", "stock": True}
    ]
    ctx = ShoppingContext(
        original_request="I need whey specifically under 3400 quickly",
        requirements={"product_name": "Whey", "price_range": {"max": 3400}, "preferences": {"flavor": "chocolate"}},
        priorities={"price": "high", "delivery": "high"},
        offers=offers
    )

    d_prompts = []
    def d_handler(prompt):
        d_prompts.append(prompt)
        return json.dumps({
            "winner": offers[0],
            "reasoning": "Amazon is cheaper."
        })

    j_prompts = []
    def j_handler(prompt):
        j_prompts.append(prompt)
        return json.dumps({
            "verdict": "approved",
            "reasoning": "Amazon is correct."
        })

    comparing_ai = ComparingAI(
        decision_ai=DecisionAI(llm=MockLLM(d_handler)),
        judge_ai=JudgeAI(llm=MockLLM(j_handler))
    )

    comparing_ai.compare(ctx)

    dp = d_prompts[0]
    jp = j_prompts[0]

    # Check that Decision AI saw all elements
    assert "I need whey specifically under 3400 quickly" in dp
    assert '"max": 3400' in dp
    assert '"flavor": "chocolate"' in dp
    assert '"price": "high"' in dp
    assert '"delivery": "high"' in dp
    assert '"site": "Amazon"' in dp
    assert '"site": "Flipkart"' in dp

    # Check that Judge AI saw the SAME elements
    assert "I need whey specifically under 3400 quickly" in jp
    assert '"max": 3400' in jp
    assert '"flavor": "chocolate"' in jp
    assert '"price": "high"' in jp
    assert '"delivery": "high"' in jp
    assert '"site": "Amazon"' in jp
    assert '"site": "Flipkart"' in jp
    # plus Decision AI's proposed winner & reasoning
    assert "Amazon is cheaper." in jp

    print("[PASS] TEST 4: Both AIs confirmed to receive identical base context.")


# ==============================================================================
# TEST 5 — JUDGE CANNOT BE BYPASSED
# ==============================================================================
def test_5_judge_cannot_be_bypassed():
    offers = [
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3399, "delivery": "1 day", "stock": True}
    ]
    ctx = ShoppingContext(
        original_request="Test request",
        requirements={"product_name": "Avatar Whey Protein"},
        priorities={"delivery": "high"},
        offers=offers
    )

    decision_llm = MockLLM(lambda prompt: json.dumps({
        "winner": offers[0], # Amazon
        "reasoning": "Amazon."
    }))

    judge_llm = MockLLM(lambda prompt: json.dumps({
        "verdict": "rejected",
        "corrected_winner": offers[1], # Flipkart
        "reasoning": "Overridden by judge."
    }))

    comparing_ai = ComparingAI(
        decision_ai=DecisionAI(llm=decision_llm),
        judge_ai=JudgeAI(llm=judge_llm)
    )

    res = comparing_ai.compare(ctx)
    assert res["winner"]["site"] == "Flipkart"
    assert res["winner"]["site"] != res["decision"]["winner"]["site"]
    print("[PASS] TEST 5: Confirmed Judge cannot be bypassed (rejection strictly updates final winner).")


# ==============================================================================
# TEST 6 — DECISION FAILURE
# ==============================================================================
def test_6_decision_failure():
    ctx = ShoppingContext(
        original_request="Test",
        offers=[{"site": "Amazon", "price": 3299}]
    )

    def failing_decision(prompt):
        raise RuntimeError("Decision LLM connection dropped.")

    judge_called = []
    def judge_handler(prompt):
        judge_called.append(True)
        return json.dumps({"verdict": "approved", "reasoning": "ok"})

    comparing_ai = ComparingAI(
        decision_ai=DecisionAI(llm=MockLLM(failing_decision)),
        judge_ai=JudgeAI(llm=MockLLM(judge_handler))
    )

    try:
        comparing_ai.compare(ctx)
        assert False, "Should have raised RuntimeError"
    except RuntimeError as e:
        assert "Decision LLM connection dropped" in str(e)
        assert len(judge_called) == 0, "Judge should NOT have been called after Decision failure!"
        print(f"[PASS] TEST 6: Decision failure propagated cleanly without invoking Judge: {e}")


# ==============================================================================
# TEST 7 — JUDGE FAILURE
# ==============================================================================
def test_7_judge_failure():
    ctx = ShoppingContext(
        original_request="Test",
        offers=[{"site": "Amazon", "product_name": "Whey", "price": 3299, "delivery": "2d", "stock": True}]
    )

    decision_llm = MockLLM(lambda prompt: json.dumps({
        "winner": ctx.offers[0],
        "reasoning": "Amazon"
    }))

    def failing_judge(prompt):
        raise RuntimeError("Judge LLM quota exceeded.")

    comparing_ai = ComparingAI(
        decision_ai=DecisionAI(llm=decision_llm),
        judge_ai=JudgeAI(llm=MockLLM(failing_judge))
    )

    try:
        comparing_ai.compare(ctx)
        assert False, "Should have raised RuntimeError"
    except RuntimeError as e:
        assert "Judge LLM quota exceeded" in str(e)
        print(f"[PASS] TEST 7: Judge failure propagated cleanly without silent fallback: {e}")


# ==============================================================================
# TEST 8 — NO INVENTED WINNER
# ==============================================================================
def test_8_no_invented_winner():
    offers = [
        {"site": "Amazon", "product_name": "Whey", "price": 3299, "delivery": "2d", "stock": True},
        {"site": "Flipkart", "product_name": "Whey", "price": 3399, "delivery": "2d", "stock": True}
    ]
    ctx = ShoppingContext(
        original_request="Test",
        offers=offers
    )

    # Decision tries to invent a winner
    bad_decision_llm = MockLLM(lambda prompt: json.dumps({
        "winner": {"site": "FakeStore", "price": 1000},
        "reasoning": "Fake store is cheaper."
    }))

    comparing_ai = ComparingAI(
        decision_ai=DecisionAI(llm=bad_decision_llm),
        judge_ai=JudgeAI(llm=MockLLM(lambda p: "{}"))
    )

    try:
        comparing_ai.compare(ctx)
        assert False, "Should have failed on invented winner in DecisionAI!"
    except ValueError as e:
        assert "does not correspond to any supplied offer" in str(e)
        print(f"[PASS] TEST 8: Verified no invented winner allowed: {e}")


if __name__ == "__main__":
    test_1_approved_flow()
    test_2_rejected_flow()
    test_3_hard_requirement()
    test_4_same_context()
    test_5_judge_cannot_be_bypassed()
    test_6_decision_failure()
    test_7_judge_failure()
    test_8_no_invented_winner()
    print("\nALL 8 M1 INTEGRATION UNIT TESTS PASSED SUCCESSFULLY!")
