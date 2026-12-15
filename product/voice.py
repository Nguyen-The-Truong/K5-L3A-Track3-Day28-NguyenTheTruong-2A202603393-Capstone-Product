"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}   # "không" KHÔNG phải từ đệm: nó là chữ số 0
_WRITTEN = re.compile(r"\bdh[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"\bđê\s+hát\b", re.I)
_TOKEN = re.compile(r"[^\s,.!?…]+")


def _read_spoken(transcript: str, start: int) -> tuple[str, int]:
    """Đọc tối đa 3 chữ số sau "đê hát". Trả (các chữ số đọc được, vị trí kết thúc)."""
    digits, end = "", start
    for m in _TOKEN.finditer(transcript, start):
        tok = m.group(0).lower()
        if tok in FILLERS:
            continue
        step = WORD2DIGIT.get(tok) or (tok if tok.isdecimal() else None)
        if step is None:
            break
        digits, end = digits + step, m.end()
        if len(digits) >= 3:
            break
    return digits, end


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách tự sửa trong cùng cuộc gọi thì lần nhắc SAU CÙNG thắng. Lần sau cùng đọc dở -> hỏi lại,
    không lùi về mã đã nói trước đó và không tự điền chữ số.
    """
    mentions = [(m.start(), m.group(1), m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    for m in _SPOKEN.finditer(transcript):
        digits, end = _read_spoken(transcript, m.end())
        mentions.append((m.start(), digits, transcript[m.start():end], 0.8))
    if mentions:
        _, digits, evidence, confidence = max(mentions)
        if len(digits) == 3:
            return {"order_id": f"DH-{digits}", "confidence": confidence, "evidence": evidence, "ask_back": False}
    return {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
