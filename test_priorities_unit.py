import json
from hh.priorities import PriorityAI
from hh.contract import ShoppingContext

class MockLLM:
    def __init__(self, response_map):
        self.response_map = response_map

    def generate(self, prompt):
        for key, resp in self.response_map.items():
            if key in prompt:
                return resp
        return "{}"

# Test 1: Price under 3300
mock1 = MockLLM({"under 3300": json.dumps({"price": "high"})})
p1 = PriorityAI(llm=mock1)
r1 = p1.extract("Get Avatar Whey under 3300", {"product_name": "Avatar Whey", "price_range": {"min": None, "max": 3300}})
assert r1 == {"price": "high"}, f"Test 1 failed: {r1}"

# Test 2: Tomorrow, price doesn't matter
mock2 = MockLLM({"tomorrow": json.dumps({"delivery": "high", "price": "low"})})
p2 = PriorityAI(llm=mock2)
r2 = p2.extract("I need Avatar Whey tomorrow, price doesn't matter", {"product_name": "Avatar Whey"})
assert r2 == {"delivery": "high", "price": "low"}, f"Test 2 failed: {r2}"

# Test 3: under 3300 and within 2 days (with markdown block to test parsing)
mock3 = MockLLM({"within 2 days": "```json\n" + json.dumps({"price": "high", "delivery": "high"}) + "\n```"})
p3 = PriorityAI(llm=mock3)
r3 = p3.extract("Get Avatar Whey under 3300 and within 2 days", {"product_name": "Avatar Whey", "price_range": {"max": 3300}, "preferences": {"max_delivery_days": 2}})
assert r3 == {"price": "high", "delivery": "high"}, f"Test 3 failed: {r3}"

# Test 4: highest rated Avatar Whey
mock4 = MockLLM({"highest rated": json.dumps({"rating": "high"})})
p4 = PriorityAI(llm=mock4)
r4 = p4.extract("Get the highest rated Avatar Whey", {"product_name": "Avatar Whey"})
assert r4 == {"rating": "high"}, f"Test 4 failed: {r4}"

# Test 5: No explicit preference
mock5 = MockLLM({"Get Avatar Whey": "{}"})
p5 = PriorityAI(llm=mock5)
r5 = p5.extract("Get Avatar Whey", {"product_name": "Avatar Whey"})
assert r5 == {}, f"Test 5 failed: {r5}"

# Test 6: Empty input
assert p5.extract("") == {}
assert p5.extract(None) == {}

# Test 7: ShoppingContext integration
ctx = ShoppingContext(
    original_request="Get Avatar Whey under 3300 and within 2 days",
    requirements={"product_name": "Avatar Whey", "price_range": {"max": 3300}},
    priorities=r3
)
assert ctx.priorities == {"price": "high", "delivery": "high"}
assert ctx.get_decision_context()["priorities"] == {"price": "high", "delivery": "high"}

print("ALL 7 UNIT TESTS PASSED SUCCESSFULLY!")
