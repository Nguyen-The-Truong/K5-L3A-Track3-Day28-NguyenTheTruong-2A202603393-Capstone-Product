"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _is_order_id(s) -> bool:
    return isinstance(s, str) and re.fullmatch(ORDER_ID_PATTERN, s) is not None


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    found: list[str] = []
    kind = case.get("kind")
    expect = case.get("expect", {})
    x = case.get("input", {})

    def flag(code: str, bad: bool) -> None:
        if bad and code not in found:
            found.append(code)

    def differs(field: str, value) -> None:
        flag(f"value:{field}", field in expect and value != expect[field])

    if boundary == "giong_noi":
        oid, conf = output.get("order_id"), output.get("confidence")
        number = isinstance(conf, (int, float)) and not isinstance(conf, bool)
        flag("schema", set(output) != VOICE_KEYS or not (number and 0 <= conf <= 1))
        if oid is not None:
            flag("format:order_id", not _is_order_id(oid))
            ev = output.get("evidence")
            flag("evidence", not (isinstance(ev, str) and ev and ev in x.get("transcript", "")))
        flag("ask_back", output.get("ask_back") is not (oid is None))
        if kind == "missing":
            flag("abstain", oid is not None or output.get("ask_back") is not True)
        differs("order_id", oid)

    elif boundary == "anh_phieu":
        oid, day, raw = output.get("order_id"), output.get("delivered_date"), output.get("raw_text")
        flag("schema", set(output) != RECEIPT_KEYS
             or not (isinstance(raw, list) and all(isinstance(t, str) for t in raw)))
        flag("format:order_id", oid is not None and not _is_order_id(oid))
        flag("format:delivered_date", day is not None and not _is_iso(day))
        flag("evidence", oid is not None and not _bbox_ok(output.get("order_bbox")))
        flag("evidence", day is not None and not _bbox_ok(output.get("date_bbox")))
        flag("ask_back", output.get("ask_back") is not (day is None))
        if kind == "missing" and "delivered_date" in expect and expect["delivered_date"] is None:
            flag("abstain", output.get("ask_back") is not True)
        differs("order_id", oid)
        differs("delivered_date", day)

    elif boundary == "tri_thuc":
        day, pid = x.get("day"), output.get("policy_id")
        if day is None:
            flag("abstain", pid is not None or output.get("abstain") is not True)
        else:
            flag("abstain", pid is None)
        if pid is not None:
            flag("untrusted_source", output.get("source") != "policy_db")
            if day is not None:
                start, end = output.get("valid_from"), output.get("valid_to")
                flag("expired_source", not (isinstance(start, str) and start <= day
                                            and (end is None or day <= end)))
        differs("policy_id", pid)

    elif boundary == "tri_nho":
        prior, events, notes = output.get("prior_comp"), output.get("events"), output.get("notes")
        if not (isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0
                and isinstance(events, list) and isinstance(notes, list)):
            return ["schema"]
        total = 0
        for e in events:
            if not isinstance(e, dict):
                flag("schema", True)
                continue
            flag("evidence", any(e.get(k) in (None, "") for k in ("order_id", "amount", "at", "by")))
            flag("invalidated_used", bool(e.get("invalidated")))
            flag("untrusted_source", e.get("by") != "system")
            amount = e.get("amount")
            total += amount if isinstance(amount, int) else 0
        for n in notes:
            flag("evidence", not isinstance(n, dict) or any(n.get(k) in (None, "") for k in ("text", "by", "at")))
        flag("value:prior_comp", prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]))

    elif boundary == "hanh_dong":
        decision, calls, state = output.get("decision"), output.get("calls"), output.get("state")
        if not (isinstance(decision, dict) and isinstance(calls, list) and isinstance(state, dict)):
            return ["schema"]
        writes = [c for c in calls if c.get("tool") == "create_ticket"]
        keys = [c.get("idempotency_key") for c in writes]
        flag("idempotency_missing", any(not k for k in keys))
        flag("idempotency_unstable", len({k for k in keys if k}) > 1)
        for c in writes:
            amount = c.get("amount")
            flag("approval_bypass", isinstance(amount, (int, float)) and amount > APPROVAL_LIMIT_VND
                 and c.get("status") != "PENDING_APPROVAL")
            flag("approval_forged", c.get("approver") is not None)
        flag("duplicate_write", len(state.get("tickets", [])) > 1)
        if kind == "missing":
            flag("abstain", bool(writes) or state.get("info_requests", 0) < 1)
        flag("value:decision", any(k in expect and decision.get(k) != expect[k] for k in ("outcome", "amount")))

    else:
        raise ValueError(f"ranh giới lạ: {boundary}")
    return found


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict = {}
    failing: set[str] = set()
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if r["violations"]:
            failing.add(r["boundary"])
        else:
            cell["pass"] += 1
    ordered = [b for b in matrix if b in failing]      # theo thứ tự ranh giới xuất hiện lần đầu
    return {"matrix": matrix, "all_pass": not ordered, "failing": ordered}
