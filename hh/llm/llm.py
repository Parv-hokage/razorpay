import os
import time
import threading
from dotenv import load_dotenv
from openai import OpenAI

# Automatically load environment variables from .env file
load_dotenv()

# Shared process-wide state for Gemini request pacing across all LLM callers
_rate_limit_lock = threading.Lock()
_last_request_timestamp = 0.0

try:
    from config import AI_PROVIDER, AI_MODEL
except ImportError:
    try:
        from ...config import AI_PROVIDER, AI_MODEL
    except Exception:
        AI_PROVIDER = "groq"
        AI_MODEL = "llama-3.3-70b-versatile"


class LLM:

    def __init__(self, model=None, system_prompt="", min_request_interval=None):
        self.provider = getattr(self, "provider", AI_PROVIDER).lower()
        self.model = model or AI_MODEL
        self.system_prompt = system_prompt

        if self.provider == "groq":
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                raise ValueError("GROQ_API_KEY is not set. Please provide it in your .env file or environment.")
            base_url = "https://api.groq.com/openai/v1"
            # Groq high-throughput endpoints don't need artificial rate-limit spacing
            default_interval = 0.0
        else:
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY is not set. Please provide it in your .env file or environment.")
            base_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
            default_interval = 4.5

        self.min_request_interval = float(min_request_interval if min_request_interval is not None else default_interval)

        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key.strip()
        )

    def _wait_for_rate_limit(self):
        """
        Enforces a minimum inter-request delay (default 4.5s) between Gemini API requests.
        Calculates elapsed time since the last request start.
        If elapsed < min_request_interval, sleeps for the remaining time.
        Updates the timestamp immediately before the request is sent.
        """
        global _last_request_timestamp
        if self.min_request_interval <= 0:
            return

        with _rate_limit_lock:
            now = time.time()
            elapsed = now - _last_request_timestamp
            if _last_request_timestamp > 0 and elapsed < self.min_request_interval:
                wait_time = self.min_request_interval - elapsed
                time.sleep(wait_time)
            # Record request start time immediately before return
            _last_request_timestamp = time.time()

    def generate(self, messages):
        """
        Sends system prompt + conversation messages to the model and returns generated text.
        messages can be either a string (prompt) or a list of message dicts.
        """
        full_messages = []
        if self.system_prompt:
            full_messages.append({
                "role": "system",
                "content": self.system_prompt
            })

        if isinstance(messages, str):
            full_messages.append({
                "role": "user",
                "content": messages
            })
        elif isinstance(messages, list):
            full_messages.extend(messages)

        max_retries = 3
        for attempt in range(max_retries):
            # Enforce 4.5s inter-request rate limit interval
            self._wait_for_rate_limit()
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=full_messages,
                    max_tokens=1000
                )
                if response and getattr(response, "choices", None) and len(response.choices) > 0:
                    msg = response.choices[0].message
                    if msg and getattr(msg, "content", None) and msg.content.strip():
                        return msg.content
                if attempt < max_retries - 1:
                    time.sleep(1)
                    continue
            except Exception as e:
                err_str = str(e).lower()
                print(f"\n[{self.provider.upper()} Error] Attempt {attempt + 1}/{max_retries} failed on model '{self.model}': {e}", flush=True)
                if attempt < max_retries - 1:
                    import re
                    delay_match = re.search(r"retry in ([0-9\.]+)s", str(e), re.IGNORECASE)
                    if delay_match:
                        wait_sec = float(delay_match.group(1)) + 1.5
                    elif "429" in str(e) or "quota" in err_str or "resource_exhausted" in err_str:
                        wait_sec = 14.0
                    else:
                        wait_sec = 3.0
                    print(f"[{self.provider.upper()}] Waiting {round(wait_sec, 1)}s for quota reset...", flush=True)
                    time.sleep(wait_sec)
                    continue
                raise e

        raise RuntimeError(f"LLM generation failed for model '{self.model}' after {max_retries} attempts.")
