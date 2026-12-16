# -*- coding: utf-8 -*-
"""Nạp và bốc câu hỏi."""
import json, random
from .config import QFILE


# ---------- câu hỏi ----------
FALLBACK = [
    {"question": "AI là viết tắt của cụm từ nào?", "correct": "Artificial Intelligence (Trí tuệ nhân tạo)",
     "wrong": ["Automatic Internet (Mạng tự động)", "Awesome Idea (Ý tưởng tuyệt vời)", "Animal Index (Chỉ số động vật)"],
     "explanation": "AI là Artificial Intelligence: trí tuệ nhân tạo."},
    {"question": "AI có thể trả lời sai không?", "correct": "Có, AI đôi khi trả lời sai",
     "wrong": ["Không, AI luôn đúng 100%", "Không, AI không bao giờ sai"],
     "explanation": "Hãy kiểm tra lại thông tin quan trọng."},
]
_QS, _DECK = [], []
def _s(v):
    return str(v).strip() if isinstance(v, (str, int, float)) and not isinstance(v, bool) else ""


def load_questions():
    global _QS, _DECK
    items = []
    try:
        with open(QFILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for it in (data if isinstance(data, list) else data.get("questions", [])):
            q = _s(it.get("question", it.get("q"))); c = _s(it.get("correct", it.get("answer")))
            w = it.get("wrong", it.get("wrongs", it.get("incorrect", [])))
            w = [x for x in (_s(v) for v in (w if isinstance(w, list) else [w])) if x]
            if q and c and w:
                items.append({"question": q, "correct": c, "wrong": w, "explanation": _s(it.get("explanation", it.get("explain")))})
    except Exception as e:
        print("[!] Không đọc được question.json:", e)
    _QS, _DECK = items or FALLBACK, []
    print(f"[*] {len(_QS)} câu hỏi")


def next_question():
    global _DECK
    if not _DECK:
        _DECK = list(range(len(_QS))); random.shuffle(_DECK)
    q = _QS[_DECK.pop()]
    opts = [(q["correct"], True)] + [(t, False) for t in random.sample(q["wrong"], min(3, len(q["wrong"])))]
    random.shuffle(opts)
    return {"question": q["question"], "options": [o[0] for o in opts],
            "ok": [o[1] for o in opts].index(True), "explanation": q["explanation"]}
