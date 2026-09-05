import json
from AMAZON.amazon_bargaining import AmazonBargaining
from FLIPKART.flipkart_bargaining import FlipkartBargaining
from AMAZON.amazon_catalogue import AMAZON_MOCK_CATALOGUE
from FLIPKART.flipkart_catalogue import FLIPKART_MOCK_CATALOGUE
from SHOPKEEPER.catalogue import Catalogue

# Setup Amazon
amz_cat = Catalogue()
for k, v in AMAZON_MOCK_CATALOGUE.items():
    amz_cat.add_product(k, v)
amz_b = AmazonBargaining(catalogue=amz_cat)

# Setup Flipkart
flp_cat = Catalogue()
for k, v in FLIPKART_MOCK_CATALOGUE.items():
    flp_cat.add_product(k, v)
flp_b = FlipkartBargaining(catalogue=flp_cat)

# -------------------------------------------------------------
# TEST 1: Amazon quantity = 2 -> exactly 5% total discount (2.5% off each)
# Example: 1000 each -> 975 each, 1950 total
# -------------------------------------------------------------
p1000 = amz_b.calculate_bulk_pricing(1000, 2)
assert p1000["unit_price"] == 975, f"Expected 975 for 1000, got {p1000['unit_price']}"
assert p1000["total_price"] == 1950, f"Expected 1950 total, got {p1000['total_price']}"
assert p1000["discount_applied"] is True

p_avatar_2 = amz_b.calculate_bulk_pricing(3299, 2)
assert p_avatar_2["unit_price"] == 3217, f"Expected 3217 for 3299, got {p_avatar_2['unit_price']}"
assert p_avatar_2["total_price"] == 6434, f"Expected 6434 total, got {p_avatar_2['total_price']}"
assert p_avatar_2["discount_applied"] is True
print("[PASS] 1. Amazon quantity = 2 gives exactly 5% total discount (2.5% off each unit: Rs 1000 -> Rs 975, total Rs 1950)")

# -------------------------------------------------------------
# TEST 2: Amazon quantity = 1 -> normal price
# -------------------------------------------------------------
p_avatar_1 = amz_b.calculate_bulk_pricing(3299, 1)
assert p_avatar_1["unit_price"] == 3299
assert p_avatar_1["total_price"] == 3299
assert p_avatar_1["discount_applied"] is False
print("[PASS] 2. Amazon quantity = 1 gives normal price (Rs 3299)")

# -------------------------------------------------------------
# TEST 3: Amazon quantity > 2 -> no automatic bulk discount
# -------------------------------------------------------------
p_avatar_3 = amz_b.calculate_bulk_pricing(3299, 3)
assert p_avatar_3["unit_price"] == 3299
assert p_avatar_3["total_price"] == 3299 * 3
assert p_avatar_3["discount_applied"] is False
print("[PASS] 3. Amazon quantity > 2 has no automatic bulk discount (Rs 3299 each)")

# -------------------------------------------------------------
# TEST 4: Flipkart does NOT automatically give 10% off
# -------------------------------------------------------------
req = {"product_name": "Avatar Whey Protein"}
flp_facts = flp_b.prepare_facts(req, {"site": "Amazon", "price": 3299})
assert flp_facts["exact_product"]["price"] == 3399, "Flipkart must preserve exact catalogue price 3399 without automatic 10% cut"
print("[PASS] 4. Flipkart does NOT apply automatic 10% discount (retains catalogue price Rs 3399)")

# -------------------------------------------------------------
# TEST 5: Flipkart identifies cheaper relevant alternative
# -------------------------------------------------------------
alts = flp_facts["cheaper_relevant_alternatives"]
alt_names = [a["product_name"] for a in alts]
assert "MuscleBlaze Biozyme Whey" in alt_names, f"Expected MuscleBlaze in cheaper alts, got {alt_names}"
mb_alt = next(a for a in alts if a["product_name"] == "MuscleBlaze Biozyme Whey")
assert mb_alt["price"] == 3099
assert mb_alt["savings_vs_winner"] == 200, f"Expected 200 savings, got {mb_alt['savings_vs_winner']}"
print(f"[PASS] 5. Flipkart identified cheaper relevant alternative: {mb_alt['product_name']} at Rs {mb_alt['price']} (saves Rs {mb_alt['savings_vs_winner']})")

# -------------------------------------------------------------
# TEST 6: Facts passed cleanly to LLM prompt without hardcoded responses
# -------------------------------------------------------------
class MockPromptLLM:
    def __init__(self):
        self.last_prompt = ""
    def generate(self, prompt):
        self.last_prompt = prompt
        return json.dumps({
            "type": "counter_offer",
            "site": "Amazon",
            "product_name": "Avatar Whey Protein",
            "price": 3217,
            "delivery": "2-3 days",
            "stock": True
        })

amz_mock_llm = MockPromptLLM()
amz_b.llm = amz_mock_llm
req_qty2 = {"product_name": "Avatar Whey Protein", "quantity": 2}
res = amz_b.generate_counter_offer(req_qty2, {"site": "Flipkart", "price": 3399})

assert "5% total bulk discount for 2 units" in amz_mock_llm.last_prompt
assert "3217" in amz_mock_llm.last_prompt
print("[PASS] 6. LLM prompt receives clear, transparent seller facts and makes conversational decision.")

print("\nALL TARGETED SELLER TESTS PASSED CLEANLY!")
