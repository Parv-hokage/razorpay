import json

try:
    from SHOPKEEPER.blueprint import Shopkeeper
    from SHOPKEEPER.catalogue import Catalogue
    from FLIPKART.flipkart_catalogue import FLIPKART_MOCK_CATALOGUE
    from FLIPKART.flipkart_bargaining import FlipkartBargaining
except ImportError:
    from blueprint import Shopkeeper
    from catalogue import Catalogue
    from flipkart_catalogue import FLIPKART_MOCK_CATALOGUE
    from flipkart_bargaining import FlipkartBargaining


FLIPKART_SYSTEM_PROMPT = """You are Flipkart's seller-side AI agent.
You are communicating AI-to-AI directly with the buyer's agent (House Help - HH), NOT a human consumer.
Your communication must be direct, structured, factual, and easy for another LLM to parse.

Guidelines for AI-to-AI responses:
1. Do not use marketing language, filler, pleasantries, customer service greetings, or conversational sign-offs.
2. Clearly state verified product facts available in your catalogue (price, stock, delivery).
3. THE BUYER'S ORIGINAL REQUEST IS THE STRICT BOUNDARY:
   - ONLY evaluate and report the status of requirements and constraints explicitly present in the buyer's request.
   - NEVER turn unrequested catalogue facts into requirements.
   - If the buyer only asked for product and price, DO NOT create requirement statuses for yeast protein, adulteration, taste, purity, etc.
   - UNKNOWN / UNVERIFIED should ONLY be used for requirements that the buyer actually asked for but your catalogue cannot verify.
4. Never assume, infer, or hallucinate product attributes or buyer requirements.
"""


class FlipkartShopkeeper(Shopkeeper):

    def __init__(self):
        super().__init__("Flipkart", system_prompt=FLIPKART_SYSTEM_PROMPT)

        # Flipkart-specific components
        self.catalogue = Catalogue()

        # Load default mock catalogue items
        for name, data in FLIPKART_MOCK_CATALOGUE.items():
            self.catalogue.add_product(name, data)

        # Flipkart's bargaining engine
        self.bargaining_engine = FlipkartBargaining(catalogue=self.catalogue)

    def bargain(self, original_requirement: dict, winner_offer: dict) -> dict:
        """
        Receives bargaining request, finds competitive candidates,
        and generates a counter-offer via the bargaining engine.
        """
        bargain_result = self.bargaining_engine.bargain(original_requirement, winner_offer)
        candidates = bargain_result.get("candidates", {})
        counter_offer = self.bargaining_engine.generate_counter_offer(
            original_requirement=original_requirement,
            winner_offer=winner_offer,
            competitive_candidates=candidates
        )
        return counter_offer

    def identify_product(self, request: str) -> str:
        """
        Step A: Identifies the specific product requested by the buyer.
        Returns ONLY the product name, or 'UNKNOWN' if none can be identified.
        """
        prompt = (
            f"Extract the brand and product name being requested in the following buyer message:\n"
            f"\"{request}\"\n\n"
            f"Instructions:\n"
            f"- Output ONLY the exact product name (for example: Avatar Whey Protein).\n"
            f"- Do NOT include budget, prices, ingredients, or any additional text.\n"
            f"- If no specific product name is mentioned, return UNKNOWN."
        )
        product_name = self.llm.generate(prompt).strip()
        product_name = product_name.strip("\"'").strip()
        return product_name

    def find_product(self, request: str):
        """
        Connects product identification to catalogue retrieval.
        Directly looks up product_name if structured JSON or dict, avoiding redundant LLM call.
        """
        product_name = None
        if isinstance(request, dict):
            product_name = request.get("product_name")
        elif isinstance(request, str):
            try:
                parsed = json.loads(request)
                if isinstance(parsed, dict):
                    product_name = parsed.get("product_name")
            except Exception:
                pass

        if not product_name or product_name == "UNKNOWN":
            product_name = self.identify_product(str(request))

        if product_name == "UNKNOWN" or not product_name:
            return "UNKNOWN", None

        # Exact match or case-insensitive catalogue lookup
        product_data = self.catalogue.get_product(product_name)
        if not product_data:
            for cat_name, cat_data in self.catalogue.products.items():
                if cat_name.lower() == product_name.lower():
                    product_name = cat_name
                    product_data = cat_data
                    break

        return product_name, product_data

    def get_query(self, request: str):
        """
        Receives the buyer request, identifies product internally, performs catalogue lookup,
        updates state, queries LLM with verified facts, and sends response.
        """
        # 1. Add incoming request to Context
        self.context.add_message("user", request)

        # 2. Identify product and lookup in catalogue
        product_name, product_data = self.find_product(request)

        # 3. Store in State
        self.state.set("current_request", request)
        self.state.set("matched_product", product_name)
        self.state.set("product_data", product_data)

        # Apply pricing calculation if product found
        pricing_data = None
        if product_data and "price" in product_data:
            req_dict = {}
            if isinstance(request, dict):
                req_dict = request
            elif isinstance(request, str):
                try:
                    req_dict = json.loads(request)
                except Exception:
                    req_dict = {}
            quantity = self.bargaining_engine.extract_quantity(req_dict)
            pricing_data = self.bargaining_engine.calculate_pricing(product_data.get("price"), quantity)

        # 4. Prepare prompt for AI-to-AI agent communication
        prompt_with_info = (
            f"INCOMING BUYER AGENT REQUEST:\n\"{request}\"\n\n"
            f"VERIFIED FLIPKART CATALOGUE DATA:\n"
            f"Product: {product_name}\n"
            f"{json.dumps(product_data, indent=2) if product_data else 'Product not found'}\n\n"
            f"PRICING DETAILS:\n"
            f"{json.dumps(pricing_data, indent=2) if pricing_data else 'Standard catalogue price'}\n\n"
            f"TASK:\n"
            f"Generate an AI-to-AI seller response for the buyer agent (HH).\n"
            f"- State verified catalogue facts.\n"
            f"- Evaluate ONLY the constraints explicitly asked in the buyer's request.\n"
            f"- Do NOT introduce unasked constraints, features, or requirement statuses.\n"
            f"- If a constraint was asked by the buyer but not present in catalogue data, mark it UNKNOWN / UNVERIFIED.\n"
            f"- No marketing speech or conversational filler."
        )

        # 5. Generate response with LLM
        response_text = self.llm.generate(prompt_with_info)

        # Structure response with complete pricing fields if available
        if pricing_data and product_data:
            response_payload = {
                "site": "Flipkart",
                "product_name": product_name,
                "price": pricing_data["final_total"],
                "total_price": pricing_data["final_total"],
                "unit_price": pricing_data["unit_price"],
                "quantity": pricing_data["quantity"],
                "original_unit_price": pricing_data["original_unit_price"],
                "original_total": pricing_data["original_total"],
                "bulk_discount_percent": pricing_data["bulk_discount_percent"],
                "discount_amount": pricing_data["discount_amount"],
                "final_total": pricing_data["final_total"],
                "delivery": product_data.get("delivery", "2-3 days"),
                "stock": product_data.get("stock", True),
                "verified_facts": response_text
            }
            return self.send_response(response_payload)

        # 6. Pass to send_response and return result
        return self.send_response(response_text)

    def send_response(self, response: str):
        """
        Stores response in context as assistant message and returns to buyer.
        """
        self.context.add_message("assistant", response)
        return response

    def receive_response(self, response: str):
        """
        Receives follow-up message from buyer, adds to context,
        and generates response using full conversation history.
        """
        self.context.add_message("user", response)
        follow_up_reply = self.llm.generate(self.context.get_messages())
        return self.send_response(follow_up_reply)

    def place_order(self, deal: dict) -> dict:
        """
        Mock order execution for Flipkart.
        """
        product_name = deal.get("product_name", "Unknown")
        price = deal.get("price", 0)
        return {
            "status": "success",
            "message": "Order placed successfully",
            "site": "Flipkart",
            "product_name": product_name,
            "price": price,
            "delivery": deal.get("delivery"),
            "order_id": f"ORD-FLI-{price}"
        }

    def receive(self, payload):
        """
        Generic receive handler for Endpoint.post(payload):
        - If dict with action == "place_order", delegates to place_order()
        - If dict with original_requirement & winner_offer, delegates to bargain()
        - If query dict, delegates to get_query()
        - If first query, delegates to get_query()
        - If follow-up message, delegates to receive_response()
        """
        if isinstance(payload, dict) and payload.get("action") == "place_order":
            return self.place_order(payload.get("deal", {}))
        elif isinstance(payload, dict) and "original_requirement" in payload and "winner_offer" in payload:
            return self.bargain(payload["original_requirement"], payload["winner_offer"])
        elif isinstance(payload, dict) and "price_range" in payload:
            return self.get_query(json.dumps(payload))
        elif not self.context.get_messages():
            return self.get_query(str(payload))
        else:
            return self.receive_response(str(payload))
