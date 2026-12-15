"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

from datetime import date


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day or not isinstance(day, str):
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    try:
        date.fromisoformat(day)
    except ValueError:
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không hợp lệ"}

    for p in policies:
        if p.get("source") != "policy_db":
            continue
        vf = p.get("valid_from")
        vt = p.get("valid_to")
        if vf is not None and vf <= day and (vt is None or day <= vt):
            return {**p, "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
