"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    candidates: list[tuple[int, str, float, str]] = []

    for m in _WRITTEN.finditer(transcript):
        candidates.append((m.start(), f"DH-{m.group(2)}", 0.95, m.group(0)))

    low = transcript.lower()
    prefix = "đê hát"
    for m in re.finditer(re.escape(prefix), low):
        pos = m.start()
        tail_start = pos + len(prefix)
        digits: list[str] = []
        end_offset = 0
        for tok_m in re.finditer(r"[^\s,.!?]+", low[tail_start:]):
            tok = tok_m.group(0)
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end_offset = tok_m.end()
            elif tok in FILLERS:
                end_offset = tok_m.end()
                continue
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:
            span = transcript[pos:tail_start + end_offset]
            candidates.append((pos, "DH-" + "".join(digits), 0.8, span))

    if not candidates:
        return {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}

    _, oid, conf, evidence = max(candidates, key=lambda c: c[0])
    return {"order_id": oid, "confidence": conf, "evidence": evidence, "ask_back": False}
