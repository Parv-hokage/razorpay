import json
import re

try:
    from llm.llm import LLM
    from llm.context import Context
    from llm.state import State
except ImportError:
    from hh.llm.llm import LLM
    from hh.llm.context import Context
    from hh.llm.state import State


HH_SYSTEM_PROMPT = """You are the buyer-side AI agent (House Help - HH).
Your task is to convert the user's natural-language shopping request into a strictly structured, generic JSON message intended for seller AI agents.

The generated JSON message MUST always have EXACTLY these 3 top-level keys and NO others:
{
  "product_name": "<string or null>",
  "price_range": {
    "min": <number or null>,
    "max": <number or null>
  },
  "preferences": {
    <dynamic key-value pairs>
  }
}

Rules:
1. "product_name": The specific or general product being requested.
2. "price_range": Minimum and maximum numerical prices only when specified by the user. If not specified, set min and max to null. Do not invent a price.
3. "preferences": MUST be a JSON object containing dynamic key-value pairs for ALL other requirements, constraints, qualities, ingredients, specifications, dietary needs, exclusions, materials, dimensions, colors, or preferences mentioned by the user. If the user mentions delivery timeframe requirements (e.g. "within 3 days"), represent it as "max_delivery_days": <integer number of days>. Do NOT invent or include a delivery requirement if not mentioned by the user.
4. NEVER create domain-specific top-level keys (such as "purity_requirements", "dietary_requirements", "technical_requirements", "clothing_requirements", "additional_preferences", etc.).
5. Dynamic keys are ONLY allowed inside the "preferences" object.
6. Preserve all user constraints accurately. Do NOT invent, assume, or hallucinate information.
7. Return valid JSON only. Do not return markdown code blocks, explanations, or conversational text.
"""


class HH:

    def __init__(self):
        self.llm = LLM(
            system_prompt=HH_SYSTEM_PROMPT
        )
        self.context = Context()
        self.state = State()
        self.responses = {}

    def receive_response(self, shop_name: str, response):
        """
        Stores the response from a shopkeeper into responses dictionary.
        """
        self.responses[shop_name] = response

    def user_input(self, prompt_text=None):
        """
        Takes user natural-language request, stores in Context, and returns it.
        """
        if prompt_text is not None:
            user_msg = prompt_text
        else:
            user_msg = input("Enter your request: ")
        
        self.context.add_message("user", user_msg)
        return user_msg

    def create_query(self, request: str) -> str:
        """
        Converts the user's natural-language request into an AI-to-AI message with strictly 3 top-level keys.
        """
        prompt = (
            f"User Shopping Request:\n\"{request}\"\n\n"
            f"Generate the generic AI-to-AI JSON query with exactly 3 top-level keys ('product_name', 'price_range', 'preferences').\n"
            f"Return ONLY valid raw JSON."
        )
        ai_query = self.llm.generate(prompt).strip()

        # Clean markdown codeblocks if returned
        if ai_query.startswith("```json"):
            ai_query = ai_query[len("```json"):].strip()
        elif ai_query.startswith("```"):
            ai_query = ai_query[len("```"):].strip()
        if ai_query.endswith("```"):
            ai_query = ai_query[:-3].strip()

        # Validate JSON or format nicely
        try:
            parsed = json.loads(ai_query)
            formatted_query = json.dumps(parsed, indent=2)
        except json.JSONDecodeError:
            match = re.search(r"(\{.*\})", ai_query, re.DOTALL)
            if match:
                try:
                    parsed = json.loads(match.group(1))
                    formatted_query = json.dumps(parsed, indent=2)
                except json.JSONDecodeError:
                    formatted_query = ai_query
            else:
                formatted_query = ai_query

        self.context.add_message("assistant", formatted_query)
        return formatted_query

    def explain_deal(self, final_deal: dict, user_request: str = "", alternatives: list = None) -> str:
        """
        Formulates a natural, conversational message from House Help (HH) to the user
        explaining the winning deal, including quantity, bulk discount, final total, and delivery.
        If better alternatives exist from sellers, presents both the exact requested deal
        and the alternative deal so the user can choose.
        """
        prompt = (
            f"USER ORIGINAL REQUEST: \"{user_request}\"\n\n"
            f"EXACT / WINNING DEAL DATA:\n{json.dumps(final_deal, indent=2)}\n\n"
            f"ALTERNATIVE OFFERS FOUND:\n{json.dumps(alternatives, indent=2) if alternatives else 'None'}\n\n"
            f"TASK:\n"
            f"As House Help (HH), provide a clear, concise, conversational response to the user explaining the offers.\n"
            f"- All prices are strictly in Indian Rupees (INR / ₹). Preserve price values exactly as provided.\n"
            f"- Always display prices using ₹ or INR (e.g. ₹3299). NEVER convert INR to USD ($) and NEVER interpret INR amounts as cents.\n"
            f"- If ALTERNATIVE OFFERS FOUND is not 'None' and has items: State what the exact requested offer is (merchant, product, price, delivery), state what the alternative offer is (merchant, product, price, delivery, and why it's better, e.g. savings/faster delivery), and ask the user whether they would like the exact product or the alternative.\n"
            f"- If no alternatives are present: State the winning merchant, product name, quantity, price, delivery, and any bulk discount applied.\n"
            f"- Keep it natural, direct, and helpful (1-3 sentences).\n"
            f"- Do NOT use markdown code blocks or JSON."
        )
        explanation = self.llm.generate(prompt).strip()
        self.context.add_message("assistant", explanation)
        return explanation

    def user_display(self, response):
        """
        Displays the response to the user.
        """
        print(response)
