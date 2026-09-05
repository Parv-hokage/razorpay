import json
from hh.judge import JudgeAI
from hh.contract import ShoppingContext

class MockJudgeLLM:
    def __init__(self, handler):
        self.handler = handler
        self.last_prompt = None

    def generate(self, prompt):
        self.last_prompt = prompt
        return self.handler(prompt)


# ==============================================================================
# TEST 1 — Correct Price Decision (Approved)
# Offers: Amazon ₹3299 (2-3d), Flipkart ₹3399 (2-3d). Priorities: price=high.
# Proposed: Amazon. Expected: approved.
# ==============================================================================
def handler_test1(prompt):
    return json.dumps({
        "verdict": "approved",
        "reasoning": "Amazon offers the lowest price (₹3299 vs ₹3399), correctly satisfying the user's high price priority."
    })

m1 = MockJudgeLLM(handler_test1)
j1 = JudgeAI(llm=m1)
r1 = j1.judge(
    context_or_request="Get Avatar Whey under 3500",
    requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3500}},
    priorities={"price": "high"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3399, "delivery": "2-3 days", "stock": True}
    ],
    proposed_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
    reasoning="Amazon is cheaper."
)
assert r1["verdict"] == "approved", f"Test 1 failed: {r1}"
assert "reasoning" in r1 and len(r1["reasoning"]) > 5
print("[PASS] TEST 1: Correct price decision approved.")


# ==============================================================================
# TEST 2 — Correct Delivery Decision (Approved)
# Offers: Amazon ₹2999 (5-7d), Flipkart ₹3299 (1d). Priorities: delivery=high, price=low.
# Proposed: Flipkart. Expected: approved.
# ==============================================================================
def handler_test2(prompt):
    return json.dumps({
        "verdict": "approved",
        "reasoning": "Flipkart provides 1-day delivery satisfying the high delivery priority, while price was deprioritized."
    })

m2 = MockJudgeLLM(handler_test2)
j2 = JudgeAI(llm=m2)
r2 = j2.judge(
    context_or_request="I need Avatar Whey tomorrow, price doesn't matter",
    requirements={"product_name": "Avatar Whey Protein"},
    priorities={"delivery": "high", "price": "low"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 2999, "delivery": "5-7 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "1 day", "stock": True}
    ],
    proposed_winner={"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "1 day", "stock": True},
    reasoning="Flipkart delivers tomorrow."
)
assert r2["verdict"] == "approved", f"Test 2 failed: {r2}"
print("[PASS] TEST 2: Correct delivery decision approved.")


# ==============================================================================
# TEST 3 — Judge Catches Wrong Decision (Rejected + Corrected)
# Same offers as Test 2. Decision AI incorrectly proposed Amazon (cheaper but slow).
# Expected: rejected, corrected_winner == Flipkart.
# ==============================================================================
def handler_test3(prompt):
    return json.dumps({
        "verdict": "rejected",
        "corrected_winner": {
            "site": "Flipkart",
            "product_name": "Avatar Whey Protein",
            "price": 3299,
            "delivery": "1 day",
            "stock": True
        },
        "reasoning": "Amazon takes 5-7 days which violates the user's high delivery priority; Flipkart delivers in 1 day."
    })

m3 = MockJudgeLLM(handler_test3)
j3 = JudgeAI(llm=m3)
r3 = j3.judge(
    context_or_request="I need Avatar Whey tomorrow, price doesn't matter",
    requirements={"product_name": "Avatar Whey Protein"},
    priorities={"delivery": "high", "price": "low"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 2999, "delivery": "5-7 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "1 day", "stock": True}
    ],
    proposed_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 2999, "delivery": "5-7 days", "stock": True},
    reasoning="Amazon is cheaper."
)
assert r3["verdict"] == "rejected", f"Test 3 failed: {r3}"
assert r3["corrected_winner"]["site"] == "Flipkart"
assert r3["corrected_winner"]["price"] == 3299
print("[PASS] TEST 3: Judge caught wrong decision, rejected, and corrected to Flipkart.")


# ==============================================================================
# TEST 4 — Hard Price Requirement Violation (Rejected)
# Requirements: max price = 3300. Offers: Amazon ₹3299, Flipkart ₹3500.
# Proposed: Flipkart. Expected: rejected, corrected_winner == Amazon.
# ==============================================================================
def handler_test4(prompt):
    return json.dumps({
        "verdict": "rejected",
        "corrected_winner": {
            "site": "Amazon",
            "product_name": "Avatar Whey Protein",
            "price": 3299,
            "delivery": "2-3 days",
            "stock": True
        },
        "reasoning": "Flipkart price of ₹3500 violates the hard max price requirement of ₹3300. Amazon at ₹3299 is the only compliant offer."
    })

m4 = MockJudgeLLM(handler_test4)
j4 = JudgeAI(llm=m4)
r4 = j4.judge(
    context_or_request="Get Avatar Whey under 3300",
    requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}},
    priorities={"price": "high"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3500, "delivery": "1 day", "stock": True}
    ],
    proposed_winner={"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3500, "delivery": "1 day", "stock": True},
    reasoning="Flipkart delivers faster."
)
assert r4["verdict"] == "rejected", f"Test 4 failed: {r4}"
assert r4["corrected_winner"]["site"] == "Amazon"
print("[PASS] TEST 4: Hard price requirement violation rejected and corrected to Amazon.")


# ==============================================================================
# TEST 5 — Multiple Priorities (Both present in prompt)
# Offers: Amazon ₹3299 (2d), Flipkart ₹3199 (5d). Priorities: price=high, delivery=high.
# ==============================================================================
def handler_test5(prompt):
    assert '"price": "high"' in prompt
    assert '"delivery": "high"' in prompt
    return json.dumps({
        "verdict": "approved",
        "reasoning": "Amazon is approved because 2 days delivery is significantly faster than 5 days for only ₹100 more, balancing both high priorities."
    })

m5 = MockJudgeLLM(handler_test5)
j5 = JudgeAI(llm=m5)
r5 = j5.judge(
    context_or_request="Avatar Whey under 3300 fast",
    requirements={"product_name": "Avatar Whey Protein"},
    priorities={"price": "high", "delivery": "high"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3199, "delivery": "5 days", "stock": True}
    ],
    proposed_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True},
    reasoning="Amazon balances speed and price."
)
assert r5["verdict"] == "approved", f"Test 5 failed: {r5}"
print("[PASS] TEST 5: Prompt correctly contained multiple priorities and approved reasoned decision.")


# ==============================================================================
# TEST 6 — Unmentioned Criterion (No invented delivery in context)
# Priorities: price=high. Verify context omits unmentioned delivery.
# ==============================================================================
def handler_test6(prompt):
    priorities_section = prompt.split("USER PRIORITIES (M2):")[1].split("AVAILABLE SELLER OFFERS:")[0]
    assert "delivery" not in priorities_section
    return json.dumps({
        "verdict": "approved",
        "reasoning": "Approved based strictly on price."
    })

m6 = MockJudgeLLM(handler_test6)
j6 = JudgeAI(llm=m6)
r6 = j6.judge(
    context_or_request="Get Avatar Whey under 3300",
    requirements={"product_name": "Avatar Whey Protein"},
    priorities={"price": "high"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True}
    ],
    proposed_winner={"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
    reasoning="Amazon satisfies price."
)
assert r6["verdict"] == "approved"
print("[PASS] TEST 6: Verified context does not contain invented delivery priority.")


# ==============================================================================
# TEST 7 — Invalid Corrected Winner (Invented seller)
# ==============================================================================
def handler_test7(prompt):
    return json.dumps({
        "verdict": "rejected",
        "corrected_winner": {
            "site": "InventedStore",
            "price": 100
        },
        "reasoning": "Invented store is better."
    })

m7 = MockJudgeLLM(handler_test7)
j7 = JudgeAI(llm=m7)
try:
    j7.judge(
        context_or_request="Get Avatar Whey",
        requirements={},
        priorities={},
        offers=[{"site": "Amazon", "product_name": "Avatar Whey", "price": 3299, "delivery": "2d", "stock": True}],
        proposed_winner={"site": "Amazon", "product_name": "Avatar Whey", "price": 3299, "delivery": "2d", "stock": True},
        reasoning="Amazon"
    )
    assert False, "Test 7 failed: Should have raised ValueError for invented store!"
except ValueError as e:
    assert "does not correspond to any supplied offer" in str(e)
    print(f"[PASS] TEST 7: Caught invented corrected winner: {e}")


# ==============================================================================
# TEST 8 — Modified Supplied Offer (Price altered by Judge)
# Supplied Amazon: ₹3299. Judge returns Amazon: ₹2999.
# ==============================================================================
def handler_test8(prompt):
    return json.dumps({
        "verdict": "rejected",
        "corrected_winner": {
            "site": "Amazon",
            "product_name": "Avatar Whey",
            "price": 2999,
            "delivery": "2 days",
            "stock": True
        },
        "reasoning": "Amazon with lower price."
    })

m8 = MockJudgeLLM(handler_test8)
j8 = JudgeAI(llm=m8)
try:
    j8.judge(
        context_or_request="Get Avatar Whey",
        requirements={},
        priorities={},
        offers=[{"site": "Amazon", "product_name": "Avatar Whey", "price": 3299, "delivery": "2 days", "stock": True}],
        proposed_winner={"site": "Flipkart", "product_name": "Avatar Whey", "price": 3399, "delivery": "2 days", "stock": True},
        reasoning="Flipkart"
    )
    assert False, "Test 8 failed: Should have raised ValueError for modified price!"
except ValueError as e:
    assert "invented or modified price" in str(e)
    print(f"[PASS] TEST 8: Caught modified seller price: {e}")


# ==============================================================================
# TEST 9 — Invalid Verdict (e.g. "maybe")
# ==============================================================================
def handler_test9(prompt):
    return json.dumps({
        "verdict": "maybe",
        "reasoning": "Not sure."
    })

m9 = MockJudgeLLM(handler_test9)
j9 = JudgeAI(llm=m9)
try:
    j9.judge(
        context_or_request="Get Avatar Whey",
        requirements={},
        priorities={},
        offers=[{"site": "Amazon", "product_name": "Avatar Whey", "price": 3299, "delivery": "2 days", "stock": True}],
        proposed_winner={"site": "Amazon", "product_name": "Avatar Whey", "price": 3299, "delivery": "2 days", "stock": True},
        reasoning="Amazon"
    )
    assert False, "Test 9 failed: Should have raised ValueError for invalid verdict!"
except ValueError as e:
    assert "invalid verdict 'maybe'" in str(e)
    print(f"[PASS] TEST 9: Caught invalid verdict: {e}")


# ==============================================================================
# TEST 10 — Malformed JSON
# ==============================================================================
def handler_test10(prompt):
    return "This is malformed {broken"

m10 = MockJudgeLLM(handler_test10)
j10 = JudgeAI(llm=m10)
try:
    j10.judge(
        context_or_request="Get Avatar Whey",
        requirements={},
        priorities={},
        offers=[{"site": "Amazon", "price": 3299}],
        proposed_winner={"site": "Amazon", "price": 3299},
        reasoning="Amazon"
    )
    assert False, "Test 10 failed: Should have raised ValueError for malformed JSON!"
except ValueError as e:
    assert "produced non-JSON response" in str(e)
    print(f"[PASS] TEST 10: Caught malformed JSON: {e}")


# ==============================================================================
# TEST 11 — ShoppingContext Integration via get_judge_context()
# ==============================================================================
def handler_test11(prompt):
    assert "Get Avatar Whey under 3300" in prompt
    assert '"max": 3300' in prompt
    assert '"price": "high"' in prompt
    assert '"site": "Amazon"' in prompt
    assert '"price": 3299' in prompt
    assert "Amazon is under budget." in prompt
    return json.dumps({
        "verdict": "approved",
        "reasoning": "Decision AI correctly chose Amazon."
    })

m11 = MockJudgeLLM(handler_test11)
j11 = JudgeAI(llm=m11)
ctx = ShoppingContext(
    original_request="Get Avatar Whey under 3300",
    requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}},
    priorities={"price": "high"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3399, "delivery": "2 days", "stock": True}
    ]
)
proposed = {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True}
r11 = j11.judge(ctx, proposed_winner=proposed, reasoning="Amazon is under budget.")
assert r11["verdict"] == "approved"
print("[PASS] TEST 11: ShoppingContext integration with get_judge_context() verified.")

print("\nALL 11 JUDGE AI UNIT TESTS PASSED SUCCESSFULLY!")
