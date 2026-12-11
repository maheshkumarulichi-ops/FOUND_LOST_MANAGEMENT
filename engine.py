"""Attribute + keyword matching. Output is a suggestion score, not proof of ownership."""
import re

WEIGHTS = {"category": 30, "colour": 20, "brand": 20, "keywords": 20, "location": 10}
STOP = {"a", "an", "the", "is", "of", "with", "and", "in", "on", "my", "near", "has", "have"}

def _words(text):
    return {w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if w not in STOP}

def _same(a, b):
    return bool(a) and bool(b) and a.strip().lower() == b.strip().lower()

def score(a, b):
    """a, b: dict-like items. Returns (score 0-100, list of matched fields)."""
    total, hits = 0, []
    if _same(a["category"], b["category"]):
        total += WEIGHTS["category"]; hits.append("category")
    if _same(a["colour"], b["colour"]):
        total += WEIGHTS["colour"]; hits.append("colour")
    if _same(a["brand"], b["brand"]):
        total += WEIGHTS["brand"]; hits.append("brand")
    wa = _words(a["title"] + " " + (a["description"] or ""))
    wb = _words(b["title"] + " " + (b["description"] or ""))
    if wa and wb:
        overlap = len(wa & wb) / len(wa | wb)
        if overlap > 0:
            total += round(WEIGHTS["keywords"] * min(1, overlap * 2))
            hits.append("description")
    if _words(a["location"]) & _words(b["location"]):
        total += WEIGHTS["location"]; hits.append("location")
    return total, hits

def find_matches(item, candidates, threshold):
    """Compare a lost item against found items (or vice versa)."""
    results = []
    for c in candidates:
        s, hits = score(item, c)
        if s >= threshold:
            results.append({"item": dict(c), "score": s, "matched_on": hits})
    return sorted(results, key=lambda r: r["score"], reverse=True)
