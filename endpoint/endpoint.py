"""
Endpoint module - Universal communication bridge supporting:
1. Direct Python Shopkeeper instances (self.shopkeeper.receive(payload))
2. Real HTTP REST endpoints (via requests.post(url, json=payload))
"""
import requests
from typing import Any, Union


class Endpoint:

    def __init__(self, shopkeeper_or_url: Union[Any, str], name: str = None):
        self.target = shopkeeper_or_url
        if isinstance(shopkeeper_or_url, str):
            self.url = shopkeeper_or_url.rstrip("/") + "/"
            self.is_http = True
            self.name = name or ("Amazon" if "8001" in shopkeeper_or_url else ("Flipkart" if "8002" in shopkeeper_or_url else "Seller"))
            self.shopkeeper = None
        else:
            self.target = shopkeeper_or_url
            self.shopkeeper = shopkeeper_or_url
            self.is_http = False
            self.url = None
            self.name = getattr(shopkeeper_or_url, "name", name or "Seller")

    def post(self, payload):
        """
        Transmits payload to the seller.
        - If configured with an HTTP URL, performs real HTTP POST requests.post(url, json=payload).
        - If configured with a Python object, invokes shopkeeper.receive(payload).
        """
        if self.is_http:
            resp = requests.post(self.url, json=payload, timeout=75)
            resp.raise_for_status()
            return resp.json()
        return self.shopkeeper.receive(payload)
