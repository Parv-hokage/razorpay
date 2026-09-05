from SHOPKEEPER.context import Context
from SHOPKEEPER.state import State
from SHOPKEEPER.llm import LLM


class Shopkeeper:

    def __init__(self, name: str, system_prompt: str = ""):
        self.name = name
        self.context = Context()
        self.state = State()
        self.llm = LLM(system_prompt=system_prompt) if system_prompt else None

    def receive(self, payload):
        """
        Universal entry point called by Endpoint.post(payload).
        Decides what the payload means and handles it internally.
        """
        raise NotImplementedError
