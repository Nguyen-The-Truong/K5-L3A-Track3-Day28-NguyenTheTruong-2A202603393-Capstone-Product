"""Ca biên tự viết: mỗi dòng trong docs/BUSINESS_RULES.md có ít nhất một ca thử.

Chạy: python -m pytest -q stretch
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from logix.tools import TicketServer  # noqa: E402
from logix.world import POLICIES  # noqa: E402
from product import act, knowledge, memory, receipt, voice  # noqa: E402


@pytest.mark.parametrize("transcript,order_id", [
    ("tôi gọi về đơn DH-111, à nhầm, đơn DH-222 mới đúng", "DH-222"),
    ("tôi gọi về đơn DH-111, à không phải, là dh 222", "DH-222"),
    ("đơn đê hát một một một, à nhầm, đê hát hai không hai", "DH-202"),
    ("đơn DH-111, xin lỗi, đúng ra là đê hát hai hai hai", "DH-222"),
    ("đơn đê hát một hai ba, à nhầm, đê hát bốn...", None),
    ("Đê hát không không bảy giao trễ", "DH-007"),
    ("đơn đê hát hai không, ừ, bảy", "DH-207"),
])
def test_voice(transcript, order_id):
    out = voice.parse(transcript)
    assert out["order_id"] == order_id
    assert out["ask_back"] is (order_id is None)
    assert out["evidence"] in transcript


@pytest.mark.parametrize("raw,iso", [
    ("03/12/2026", "2026-12-03"), ("03-12-2026", "2026-12-03"), ("2026-12-03", "2026-12-03"),
    ("31/02/2026", None), ("▒▒/▒▒/▒▒▒▒", None), ("hôm qua", None),
])
def test_receipt_date(raw, iso):
    out = receipt.parse([{"text": f"Ngày giao: {raw}", "bbox": [0, 0, 1, 1]}])
    assert out["delivered_date"] == iso and out["ask_back"] is (iso is None)


@pytest.mark.parametrize("day,policy_id", [
    ("2024-12-31", None), ("2025-01-01", "LATE-2025"), ("2026-10-31", "LATE-2025"),
    ("2026-11-01", "LATE-2026"), ("2026-12-31", "LATE-2026"),
])
def test_policy_boundaries(day, policy_id):
    assert knowledge.lookup(POLICIES, day)["policy_id"] == policy_id


def test_memory_counts_only_system_events_of_this_order_and_customer():
    ev = {"type": "compensation", "order_id": "DH-111", "amount": 1000, "at": "2026-12-01",
          "by": "system", "invalidated": False}
    mem = {"A": [ev, {**ev, "by": "customer"}, {**ev, "invalidated": True}, {**ev, "order_id": "DH-222"}],
           "B": [ev]}
    assert memory.history(mem, "A", "DH-111")["prior_comp"] == 1000


@pytest.mark.parametrize("fault", [None, "timeout_before_commit", "timeout_after_commit"])
def test_exactly_one_ticket(fault):
    server = TicketServer({"C": fault} if fault else {})
    act.execute(case_id="C", decision={"outcome": "PAID", "order_id": "DH-111", "amount": 1000}, server=server)
    assert len(server.state_for("C")["tickets"]) == 1
