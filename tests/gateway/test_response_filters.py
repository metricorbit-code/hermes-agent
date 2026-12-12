from gateway.response_filters import (
    is_autonomous_silence_response,
    is_intentional_silence_agent_result,
    is_intentional_silence_response,
)


def test_exact_silence_tokens_are_intentional_silence():
    for token in ("[SILENT]", " SILENT ", "NO_REPLY", "no reply"):
        assert is_intentional_silence_response(token)


def test_autonomous_silence_accepts_marker_with_own_line_note():
    """The loose rule for cron/webhook lanes: marker + explanation suppresses."""
    assert is_autonomous_silence_response("[SILENT]")
    assert is_autonomous_silence_response("[SILENT]\n\nNothing new this tick.")
    assert is_autonomous_silence_response("2 deals filtered\n\n[SILENT]")
    assert is_autonomous_silence_response("no_reply\nduplicate inbound, already handled")
    assert is_autonomous_silence_response("[SILENT] No changes detected")
    # Trailing sentinel after prose on the SAME line must suppress the whole delivery,
    # not leak prose+marker to chat (regression: monitor emitted "[SILENT]"-appended prose).
    assert is_autonomous_silence_response("All 5 checks green, converged idle. [SILENT]")
    assert is_autonomous_silence_response("All checks green. [SILENT]")
    assert is_autonomous_silence_response("All green [SILENT].")


def test_autonomous_prose_with_marker_mentioned_midtext_is_delivered():
    """A report that merely mentions/[SILENT] mid-response must NOT be swallowed."""
    assert not is_autonomous_silence_response("The loop remained silent.")
    assert not is_autonomous_silence_response(
        "All five checks green, nothing to do")
    assert not is_autonomous_silence_response("The NO_REPLY token means silence")
    assert not is_autonomous_silence_response(
        "check1 green check2 green check3 green.")


