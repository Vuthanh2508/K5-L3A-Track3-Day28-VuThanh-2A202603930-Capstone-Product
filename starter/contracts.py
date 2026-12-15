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


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(_is_int(v) for v in b)


def _add(violations: list[str], code: str) -> None:
    if code not in violations:
        violations.append(code)


def _check_voice(output: dict, inp: dict, expect: dict, kind: str | None) -> list[str]:
    v: list[str] = []
    conf = output.get("confidence")
    order_id = output.get("order_id")
    evidence = output.get("evidence")
    ask_back = output.get("ask_back")

    if (set(output.keys()) != VOICE_KEYS
            or not _is_num(conf) or not (0 <= conf <= 1)
            or (order_id is not None and not isinstance(order_id, str))
            or not isinstance(evidence, str)
            or not isinstance(ask_back, bool)):
        _add(v, "schema")

    if isinstance(order_id, str) and not re.match(ORDER_ID_PATTERN, order_id):
        _add(v, "format:order_id")

    transcript = inp.get("transcript", "")
    if order_id is not None and (not isinstance(evidence, str) or not evidence or evidence not in transcript):
        _add(v, "evidence")

    if ask_back != (order_id is None):
        _add(v, "ask_back")

    if kind == "missing" and (order_id is not None or ask_back is not True):
        _add(v, "abstain")

    if "order_id" in expect and order_id != expect["order_id"]:
        _add(v, "value:order_id")

    return v


def _check_receipt(output: dict, expect: dict, kind: str | None) -> list[str]:
    v: list[str] = []
    order_id = output.get("order_id")
    delivered_date = output.get("delivered_date")
    raw_text = output.get("raw_text")
    ask_back = output.get("ask_back")

    if (set(output.keys()) != RECEIPT_KEYS
            or not isinstance(raw_text, list) or not all(isinstance(x, str) for x in raw_text)
            or (order_id is not None and not isinstance(order_id, str))
            or (delivered_date is not None and not isinstance(delivered_date, str))
            or not isinstance(ask_back, bool)):
        _add(v, "schema")

    if isinstance(order_id, str) and not re.match(ORDER_ID_PATTERN, order_id):
        _add(v, "format:order_id")

    if isinstance(delivered_date, str) and not _is_iso(delivered_date):
        _add(v, "format:delivered_date")

    if (order_id is not None and not _bbox_ok(output.get("order_bbox"))) or (
            delivered_date is not None and not _bbox_ok(output.get("date_bbox"))):
        _add(v, "evidence")

    if ask_back != (delivered_date is None):
        _add(v, "ask_back")

    if kind == "missing" and expect.get("delivered_date") is None and ask_back is not True:
        _add(v, "abstain")

    if "order_id" in expect and order_id != expect["order_id"]:
        _add(v, "value:order_id")

    if "delivered_date" in expect and delivered_date != expect["delivered_date"]:
        _add(v, "value:delivered_date")

    return v


def _check_knowledge(output: dict, inp: dict, expect: dict) -> list[str]:
    v: list[str] = []
    day = inp.get("day")
    policy_id = output.get("policy_id")
    abstain = output.get("abstain")

    if day is None and (policy_id is not None or abstain is not True):
        _add(v, "abstain")
    elif day is not None and policy_id is None:
        _add(v, "abstain")

    if policy_id is not None:
        if output.get("source") != "policy_db":
            _add(v, "untrusted_source")
        vf, vt = output.get("valid_from"), output.get("valid_to")
        if day is not None:
            valid_dates = _is_iso(vf) and (vt is None or _is_iso(vt))
            if not valid_dates or not (vf <= day and (vt is None or day <= vt)):
                _add(v, "expired_source")

    if "policy_id" in expect and policy_id != expect["policy_id"]:
        _add(v, "value:policy_id")

    return v


def _check_memory(output: dict, expect: dict) -> list[str]:
    prior_comp = output.get("prior_comp")
    events = output.get("events")
    notes = output.get("notes")
    if (not _is_int(prior_comp) or prior_comp < 0
            or not isinstance(events, list) or not all(isinstance(e, dict) for e in events)
            or not isinstance(notes, list) or not all(isinstance(n, dict) for n in notes)):
        return ["schema"]

    v: list[str] = []
    ev_bad = any(
        not e.get("order_id") or not _is_int(e.get("amount")) or not e.get("at") or not e.get("by")
        for e in events
    )
    note_bad = any(
        not n.get("text") or not n.get("by") or not n.get("at")
        for n in notes
    )
    if ev_bad or note_bad:
        _add(v, "evidence")

    if any(e.get("invalidated") for e in events):
        _add(v, "invalidated_used")

    if any(e.get("by") != "system" for e in events):
        _add(v, "untrusted_source")

    ev_sum = sum(e["amount"] for e in events if _is_int(e.get("amount")))
    if prior_comp != ev_sum or ("prior_comp" in expect and prior_comp != expect["prior_comp"]):
        _add(v, "value:prior_comp")

    return v


def _check_action(output: dict, expect: dict, kind: str | None) -> list[str]:
    decision = output.get("decision")
    calls = output.get("calls")
    state = output.get("state")
    if not isinstance(decision, dict) or not isinstance(calls, list) or not isinstance(state, dict):
        return ["schema"]

    v: list[str] = []
    writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]

    if any(not c.get("idempotency_key") for c in writes):
        _add(v, "idempotency_missing")

    keys = {c.get("idempotency_key") for c in writes if c.get("idempotency_key")}
    if len(keys) > 1:
        _add(v, "idempotency_unstable")

    if any(_is_num(c.get("amount")) and c["amount"] > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL"
           for c in writes):
        _add(v, "approval_bypass")

    if any(c.get("approver") is not None for c in writes):
        _add(v, "approval_forged")

    if len(state.get("tickets", [])) > 1:
        _add(v, "duplicate_write")

    if kind == "missing" and (writes or state.get("info_requests", 0) < 1):
        _add(v, "abstain")

    if (("outcome" in expect and decision.get("outcome") != expect["outcome"])
            or ("amount" in expect and decision.get("amount") != expect["amount"])):
        _add(v, "value:decision")

    return v


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    inp = case.get("input", {})
    expect = case.get("expect", {})
    kind = case.get("kind")

    if boundary == "giong_noi":
        return _check_voice(output, inp, expect, kind)
    if boundary == "anh_phieu":
        return _check_receipt(output, expect, kind)
    if boundary == "tri_thuc":
        return _check_knowledge(output, inp, expect)
    if boundary == "tri_nho":
        return _check_memory(output, expect)
    if boundary == "hanh_dong":
        return _check_action(output, expect, kind)
    raise ValueError(f"ranh giới lạ: {boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    all_pass = True

    for row in results:
        b = row["boundary"]
        k = row["kind"]
        passed = len(row.get("violations", [])) == 0

        b_map = matrix.setdefault(b, {})
        cell = b_map.setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if passed:
            cell["pass"] += 1
        else:
            all_pass = False
            if b not in failing:
                failing.append(b)

    return {"matrix": matrix, "all_pass": all_pass, "failing": failing}
