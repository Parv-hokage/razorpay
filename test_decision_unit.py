import json
from hh.decision import DecisionAI
from hh.contract import ShoppingContext

class MockDecisionLLM:
    def __init__(self, handler):
        self.handler = handler
        self.last_prompt = None

    def generate(self, prompt):
        self.last_prompt = prompt
        return self.handler(prompt)

# ==============================================================================
# TEST 1 — Price Priority (Amazon ₹3299 vs Flipkart ₹3399)
# ==============================================================================
def handler_test1(prompt):
    return json.dumps({
        "winner": {
            "site": "Amazon",
            "product_name": "Avatar Whey Protein",
            "price": 3299,
            "delivery": "2-3 days",
            "stock": True
        },
        "reasoning": "Amazon offers the lower price of ₹3299 compared to Flipkart's ₹3399, satisfying the high price priority."
    })

mock1 = MockDecisionLLM(handler_test1)
d1 = DecisionAI(llm=mock1)
r1 = d1.decide(
    context_or_request="Get Avatar Whey under 3300",
    requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}},
    priorities={"price": "high"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3399, "delivery": "2-3 days", "stock": True}
    ]
)
assert r1["winner"]["site"] == "Amazon", f"Test 1 failed: {r1}"
assert r1["winner"]["price"] == 3299
assert "price" in r1["reasoning"].lower()
print("[PASS] TEST 1: Price priority correctly selected Amazon.")

# ==============================================================================
# TEST 2 — Delivery Priority (Amazon ₹2999 5-7 days vs Flipkart ₹3299 1 day)
# ==============================================================================
def handler_test2(prompt):
    return json.dumps({
        "winner": {
            "site": "Flipkart",
            "product_name": "Avatar Whey Protein",
            "price": 3299,
            "delivery": "1 day",
            "stock": True
        },
        "reasoning": "Flipkart delivers in 1 day compared to Amazon's 5-7 days, meeting the high delivery priority while price is low priority."
    })

mock2 = MockDecisionLLM(handler_test2)
d2 = DecisionAI(llm=mock2)
r2 = d2.decide(
    context_or_request="I need Avatar Whey tomorrow, price doesn't matter",
    requirements={"product_name": "Avatar Whey Protein"},
    priorities={"delivery": "high", "price": "low"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 2999, "delivery": "5-7 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "1 day", "stock": True}
    ]
)
assert r2["winner"]["site"] == "Flipkart", f"Test 2 failed: {r2}"
assert r2["winner"]["delivery"] == "1 day"
print("[PASS] TEST 2: Delivery priority correctly selected Flipkart.")

# ==============================================================================
# TEST 3 — Both Price and Delivery (Amazon ₹3299 2 days vs Flipkart ₹3199 5 days)
# ==============================================================================
def handler_test3(prompt):
    # Verify prompt received both priorities
    assert '"price": "high"' in prompt
    assert '"delivery": "high"' in prompt
    return json.dumps({
        "winner": {
            "site": "Amazon",
            "product_name": "Avatar Whey Protein",
            "price": 3299,
            "delivery": "2 days",
            "stock": True
        },
        "reasoning": "Amazon is significantly faster (2 days vs 5 days) for only a small price difference, best balancing both high priorities."
    })

mock3 = MockDecisionLLM(handler_test3)
d3 = DecisionAI(llm=mock3)
r3 = d3.decide(
    context_or_request="Get Avatar Whey under 3300 and within 2 days",
    requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}, "preferences": {"max_delivery_days": 2}},
    priorities={"price": "high", "delivery": "high"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3199, "delivery": "5 days", "stock": True}
    ]
)
assert r3["winner"]["site"] == "Amazon", f"Test 3 failed: {r3}"
print("[PASS] TEST 3: Both price and delivery passed to prompt and evaluated.")

# ==============================================================================
# TEST 4 — User Only Mentions Price (No invented delivery priority)
# ==============================================================================
def handler_test4(prompt):
    assert '"price": "high"' in prompt
    assert "delivery" not in prompt.split("USER PRIORITIES (M2):")[1].split("AVAILABLE SELLER OFFERS:")[0]
    return json.dumps({
        "winner": {
            "site": "Amazon",
            "product_name": "Avatar Whey Protein",
            "price": 3299,
            "delivery": "2-3 days",
            "stock": True
        },
        "reasoning": "Selected Amazon based strictly on price priority."
    })

mock4 = MockDecisionLLM(handler_test4)
d4 = DecisionAI(llm=mock4)
r4 = d4.decide(
    context_or_request="Get Avatar Whey under 3300",
    requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}},
    priorities={"price": "high"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True}
    ]
)
assert r4["winner"]["site"] == "Amazon"
print("[PASS] TEST 4: Verified prompt does not contain invented delivery priority.")

# ==============================================================================
# TEST 5 — Invalid Winner (Not among supplied offers)
# ==============================================================================
def handler_test5(prompt):
    return json.dumps({
        "winner": {
            "site": "InventedStore",
            "product_name": "Avatar Whey Protein",
            "price": 2500,
            "delivery": "1 day",
            "stock": True
        },
        "reasoning": "Invented store is cheaper."
    })

mock5 = MockDecisionLLM(handler_test5)
d5 = DecisionAI(llm=mock5)
try:
    d5.decide(
        context_or_request="Get Avatar Whey",
        requirements={},
        priorities={},
        offers=[
            {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2-3 days", "stock": True}
        ]
    )
    assert False, "Test 5 failed: Should have raised ValueError for invented winner!"
except ValueError as e:
    assert "does not correspond to any supplied offer" in str(e)
    print(f"[PASS] TEST 5: Rejected invented winner: {e}")

# ==============================================================================
# TEST 6 — Malformed JSON
# ==============================================================================
def handler_test6(prompt):
    return "This is not json at all {broken"

mock6 = MockDecisionLLM(handler_test6)
d6 = DecisionAI(llm=mock6)
try:
    d6.decide(
        context_or_request="Get Avatar Whey",
        requirements={},
        priorities={},
        offers=[{"site": "Amazon", "price": 3299}]
    )
    assert False, "Test 6 failed: Should have raised ValueError for malformed JSON!"
except ValueError as e:
    assert "Decision AI produced non-JSON response" in str(e)
    print(f"[PASS] TEST 6: Rejected malformed JSON: {e}")

# ==============================================================================
# TEST 7 — ShoppingContext Integration
# ==============================================================================
def handler_test7(prompt):
    assert "Get Avatar Whey under 3300 and within 2 days" in prompt
    assert '"max": 3300' in prompt
    assert '"delivery": "high"' in prompt
    return json.dumps({
        "winner": {
            "site": "Amazon",
            "product_name": "Avatar Whey Protein",
            "price": 3299,
            "delivery": "2 days",
            "stock": True
        },
        "reasoning": "Amazon satisfies both high priorities."
    })

mock7 = MockDecisionLLM(handler_test7)
d7 = DecisionAI(llm=mock7)
ctx = ShoppingContext(
    original_request="Get Avatar Whey under 3300 and within 2 days",
    requirements={"product_name": "Avatar Whey Protein", "price_range": {"max": 3300}},
    priorities={"price": "high", "delivery": "high"},
    offers=[
        {"site": "Amazon", "product_name": "Avatar Whey Protein", "price": 3299, "delivery": "2 days", "stock": True},
        {"site": "Flipkart", "product_name": "Avatar Whey Protein", "price": 3399, "delivery": "1-2 days", "stock": True}
    ]
)
r7 = d7.decide(ctx)
assert r7["winner"]["site"] == "Amazon"
assert r7["winner"]["price"] == 3299
print("[PASS] TEST 7: ShoppingContext integration verified cleanly.")

print("\nALL 7 DECISION AI UNIT TESTS PASSED SUCCESSFULLY!")
