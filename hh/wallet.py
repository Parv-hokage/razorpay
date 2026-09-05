"""
hh/wallet.py - Sanchay Credit Wallet (Demo In-Memory System)

Manages persistent-in-session Sanchay demo credit balance and transaction history.
Default starting demo balance: ₹7,100.00
"""
import time
import threading
from typing import List, Dict, Tuple, Optional


class SanchayWallet:
    def __init__(self, initial_balance: float = 7100.0):
        self._lock = threading.Lock()
        self.initial_balance = float(initial_balance)
        self.balance: float = self.initial_balance
        self.currency: str = "INR"
        self.transactions: List[Dict] = []
        self._record_transaction("credit", self.initial_balance, "Demo Starting Balance")

    def reset(self, initial_balance: Optional[float] = None):
        """Resets the wallet state for clean test isolation."""
        with self._lock:
            if initial_balance is not None:
                self.initial_balance = float(initial_balance)
            self.balance = self.initial_balance
            self.transactions = []
            self._record_transaction("credit", self.initial_balance, "Demo Starting Balance")

    def _record_transaction(self, tx_type: str, amount: float, description: str) -> Dict:
        """Internal helper to append a transaction record."""
        tx = {
            "id": f"tx_{int(time.time() * 1000)}_{len(self.transactions) + 1}",
            "type": tx_type,  # 'credit' | 'debit'
            "amount": round(float(amount), 2),
            "description": description,
            "balance_after": round(self.balance, 2),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.transactions.append(tx)
        return tx

    def get_balance(self) -> float:
        """Returns the current available credit balance."""
        with self._lock:
            return round(self.balance, 2)

    def get_wallet_data(self) -> Dict:
        """Returns a snapshot of the wallet."""
        with self._lock:
            return {
                "balance": round(self.balance, 2),
                "currency": self.currency,
                "transactions": list(reversed(self.transactions))
            }

    def get_transactions(self) -> List[Dict]:
        """Returns the list of transaction records."""
        with self._lock:
            return list(reversed(self.transactions))

    def has_sufficient_credits(self, amount: float) -> Tuple[bool, float, float]:
        """
        Checks if available credits >= required amount.
        Returns: (is_sufficient, available_balance, needed_amount)
        """
        with self._lock:
            req = round(float(amount), 2)
            avail = round(self.balance, 2)
            if avail >= req:
                return True, avail, 0.0
            needed = round(req - avail, 2)
            return False, avail, needed

    def add_credits(self, amount: float, description: str = "Credits Added") -> Dict:
        """
        Adds demo credits to the wallet balance.
        """
        if amount <= 0:
            raise ValueError("Credit amount must be greater than zero.")

        with self._lock:
            self.balance = round(self.balance + float(amount), 2)
            tx = self._record_transaction("credit", amount, description)

        return {
            "success": True,
            "added_amount": round(float(amount), 2),
            "new_balance": round(self.balance, 2),
            "transaction": tx
        }

    def deduct_credits(self, amount: float, description: str = "Order Payment") -> Dict:
        """
        Deducts credits after an order has succeeded.
        """
        if amount <= 0:
            raise ValueError("Deduction amount must be greater than zero.")

        with self._lock:
            req = round(float(amount), 2)
            if self.balance < req:
                needed = round(req - self.balance, 2)
                raise ValueError(
                    f"Insufficient credits: Available ₹{self.balance:.2f}, required ₹{req:.2f} (needs ₹{needed:.2f} more)"
                )

            self.balance = round(self.balance - req, 2)
            tx = self._record_transaction("debit", req, description)

        return {
            "success": True,
            "deducted_amount": req,
            "new_balance": round(self.balance, 2),
            "transaction": tx
        }


# Global singleton instance for in-session demo
sanchay_wallet = SanchayWallet()
