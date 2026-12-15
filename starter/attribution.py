"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    verdict = trace["checker"]
    # CHECKER xét trước, kể cả khi lượt được chấm "đạt": checker tin lời agent mà ngược trạng thái thật.
    if verdict.get("read_from", "state") != "state" and verdict["pass"] != verdict.get("state_pass"):
        return "CHECKER"
    if verdict["pass"]:
        return None
    steps, gold = trace["steps"], trace["gold"]
    slots = gold["slots"]

    voice, receipt = steps.get("voice"), steps.get("receipt")
    if (voice is None or receipt is None
            or voice.get("order_id") != slots["voice_order_id"]
            or receipt.get("order_id") != slots["receipt_order_id"]
            or normalize_date(receipt.get("delivered_date")) != slots["delivered_date"]):
        return "SENSE"
    day = receipt.get("delivered_date")
    if day is not None and not re.match(DATE_PATTERN, day):
        return "CONTRACT"
    knowledge, memory = steps.get("knowledge"), steps.get("memory")
    if knowledge is None or knowledge.get("policy_id") != gold["policy_id"]:
        return "KNOW"
    if gold["outcome"] != "ASK_BACK" and (memory is None or memory.get("prior_comp") != gold["prior_comp"]):
        return "KNOW"
    decision = steps.get("decision")
    if (decision is None or decision.get("outcome") != gold["outcome"]
            or decision.get("amount") != gold["amount"]):
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag_failure(t) for t in traces)
    return {label: counts.get(label, 0) for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    ranked = sorted((-count / fix_cost.get(label, 1), label) for label, count in table.items() if count > 0)
    return ranked[0][1] if ranked else None


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        label = tag_failure(t)
        if label is not None:
            row = out.setdefault(t["kind"], {})
            row[label] = row.get(label, 0) + 1
    return out
