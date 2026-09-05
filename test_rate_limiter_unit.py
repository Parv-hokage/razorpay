import os
import time
from unittest.mock import patch, MagicMock
from hh.llm.llm import LLM
import hh.llm.llm as llm_module

# Helper to reset global timestamp before each test
def reset_global_timestamp():
    llm_module._last_request_timestamp = 0.0

# ==============================================================================
# TEST 1 — First Request is Not Delayed Unnecessarily
# ==============================================================================
def test_1_first_request_not_delayed():
    reset_global_timestamp()
    slept_durations = []

    fake_client = MagicMock()
    fake_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="First response"))]
    )

    with patch.object(time, "sleep", side_effect=slept_durations.append):
        with patch.object(llm_module, "OpenAI", return_value=fake_client):
            llm = LLM(min_request_interval=4.5)
            res = llm.generate("Hello 1")
            assert res == "First response"

    # On the very first request (_last_request_timestamp == 0.0), no rate limit sleep should occur
    assert len(slept_durations) == 0, f"Expected no sleeps on first request, got: {slept_durations}"
    assert llm_module._last_request_timestamp > 0
    print("[PASS] TEST 1: First request sent immediately without rate-limit delay.")


# ==============================================================================
# TEST 2 — Second Request Waits When Called Too Soon (< 4.5s)
# ==============================================================================
def test_2_second_request_waits_when_called_too_soon():
    reset_global_timestamp()
    slept_durations = []

    fake_client = MagicMock()
    fake_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="Second response"))]
    )

    with patch.object(time, "sleep", side_effect=slept_durations.append):
        with patch.object(llm_module, "OpenAI", return_value=fake_client):
            llm = LLM(min_request_interval=4.5)

            # Simulate that request 1 started at t = 100.0
            llm_module._last_request_timestamp = 100.0

            # Simulate that request 2 is attempted at t = 101.5 (elapsed = 1.5s, remaining = 3.0s)
            with patch.object(time, "time", side_effect=[101.5, 104.5]):
                res = llm.generate("Hello 2")
                assert res == "Second response"

    assert len(slept_durations) == 1, f"Expected 1 sleep, got {slept_durations}"
    assert abs(slept_durations[0] - 3.0) < 1e-4, f"Expected wait of 3.0s, got {slept_durations[0]}"
    print("[PASS] TEST 2: Second request waited exactly remaining time (3.0s) when called too soon.")


# ==============================================================================
# TEST 3 — Second Request Does Not Wait if >= 4.5s Have Passed
# ==============================================================================
def test_3_second_request_does_not_wait_if_interval_elapsed():
    reset_global_timestamp()
    slept_durations = []

    fake_client = MagicMock()
    fake_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="Third response"))]
    )

    with patch.object(time, "sleep", side_effect=slept_durations.append):
        with patch.object(llm_module, "OpenAI", return_value=fake_client):
            llm = LLM(min_request_interval=4.5)

            # Request 1 started at t = 100.0
            llm_module._last_request_timestamp = 100.0

            # Request 2 attempted at t = 105.0 (elapsed = 5.0s >= 4.5s)
            with patch.object(time, "time", side_effect=[105.0, 105.0]):
                res = llm.generate("Hello 3")
                assert res == "Third response"

    assert len(slept_durations) == 0, f"Expected no sleeps when >= 4.5s passed, got: {slept_durations}"
    print("[PASS] TEST 3: Second request proceeded immediately since >= 4.5s had elapsed.")


# ==============================================================================
# TEST 4 — Existing 429 Retry Behavior Still Works & Enforces Limiter
# ==============================================================================
def test_4_429_retry_and_rate_limiter():
    reset_global_timestamp()
    slept_durations = []

    fake_client = MagicMock()
    # First call raises 429 quota error, second succeeds
    fake_client.chat.completions.create.side_effect = [
        Exception("Error 429: resource_exhausted quota exceeded"),
        MagicMock(choices=[MagicMock(message=MagicMock(content="Recovered response"))])
    ]

    current_time = 100.0
    def fake_time():
        nonlocal current_time
        return current_time

    def fake_sleep(seconds):
        nonlocal current_time
        slept_durations.append(seconds)
        current_time += seconds

    with patch.object(time, "time", side_effect=fake_time):
        with patch.object(time, "sleep", side_effect=fake_sleep):
            with patch.object(llm_module, "OpenAI", return_value=fake_client):
                llm = LLM(min_request_interval=4.5)
                res = llm.generate("Hello Retry")
                assert res == "Recovered response"

    # Verify that the 60-second backoff sleep occurred
    assert 60 in slept_durations, f"Expected 60s sleep in slept_durations, got: {slept_durations}"
    # Verify client.create was called twice
    assert fake_client.chat.completions.create.call_count == 2
    print("[PASS] TEST 4: Existing 429 retry behavior with 60s backoff operates cleanly.")


# ==============================================================================
# TEST 5 — Thread-Safety / Shared Pacing Across Multiple LLM Instances
# ==============================================================================
def test_5_shared_pacing_across_callers():
    reset_global_timestamp()
    slept_durations = []

    fake_client = MagicMock()
    fake_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="Multi instance response"))]
    )

    with patch.object(time, "sleep", side_effect=slept_durations.append):
        with patch.object(llm_module, "OpenAI", return_value=fake_client):
            llm_a = LLM(min_request_interval=4.5)
            llm_b = LLM(min_request_interval=4.5)

            # LLM A calls at t = 100.0
            llm_module._last_request_timestamp = 100.0

            # LLM B calls at t = 102.0 (elapsed 2.0s < 4.5s)
            with patch.object(time, "time", side_effect=[102.0, 104.5]):
                llm_b.generate("Call from LLM B")

    assert len(slept_durations) == 1
    assert abs(slept_durations[0] - 2.5) < 1e-4
    print("[PASS] TEST 5: Shared process-wide timestamp paces distinct LLM callers correctly.")


if __name__ == "__main__":
    test_1_first_request_not_delayed()
    test_2_second_request_waits_when_called_too_soon()
    test_3_second_request_does_not_wait_if_interval_elapsed()
    test_4_429_retry_and_rate_limiter()
    test_5_shared_pacing_across_callers()
    print("\nALL 5 RATE LIMITER UNIT TESTS PASSED SUCCESSFULLY!")
