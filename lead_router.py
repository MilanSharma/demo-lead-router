#!/usr/bin/env python3
"""Lead router demo — inbox JSONL -> scored, deduped CRM routing."""
import argparse
import json
import re
import sys
from pathlib import Path

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_RE = re.compile(r"(\+?\d[\d\s\-()]{7,}\d)")

HOT_WORDS = ["urgent", "asap", "immediately", "need this week", "budget approved",
             "ready to buy", "sign today", "emergency"]
WARM_WORDS = ["interested", "pricing", "quote", "demo", "more info", "explore"]
SPAM_WORDS = ["crypto", "forex", "winner", "viagra", "seo services offer"]
BUDGET_RE = re.compile(r"\$\s?(\d[\d,]*)", re.I)


def extract_fields(msg):
    body = f"{msg.get('subject','')}\n{msg.get('body','')}"
    sender = msg.get("from", "")
    email = EMAIL_RE.search(sender)
    name = sender.split("<")[0].strip().strip('"') or (email.group(0).split("@")[0] if email else "Unknown")
    budget = BUDGET_RE.search(body)
    intent = "hot" if any(w in body.lower() for w in HOT_WORDS) else \
             "warm" if any(w in body.lower() for w in WARM_WORDS) else "cold"
    if any(w in body.lower() for w in SPAM_WORDS):
        intent = "spam"
    return {
        "name": name, "email": email.group(0).lower() if email else "",
        "phone": (PHONE_RE.search(body).group(1).strip() if PHONE_RE.search(body) else ""),
        "company": msg.get("company", ""),
        "intent": intent,
        "budget_usd": int(budget.group(1).replace(",", "")) if budget else 0,
        "source_msg": msg.get("id", ""),
    }


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def is_duplicate(lead, crm):
    if lead["email"] and any(c.get("email") == lead["email"] for c in crm):
        return "email"
    for c in crm:
        if norm(c.get("name")) == norm(lead["name"]) and \
           norm(c.get("company")) == norm(lead["company"]):
            return "name+company"
    return None


def route(lead):
    if lead["intent"] == "spam":
        return "spam"
    if lead["intent"] == "hot" or lead["budget_usd"] >= 500:
        return "hot"
    if lead["intent"] == "warm":
        return "warm"
    return "review"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inbox", default="sample_inbox.jsonl")
    ap.add_argument("--crm", default="crm.json")
    args = ap.parse_args()

    inbox = [json.loads(l) for l in open(args.inbox) if l.strip()]
    crm = json.load(open(args.crm)) if Path(args.crm).exists() else []

    routed = {"hot": [], "warm": [], "review": [], "spam": [], "duplicates": []}
    for raw in inbox:
        lead = extract_fields(raw)
        dup = is_duplicate(lead, crm)
        if dup:
            routed["duplicates"].append({"lead": lead, "matched_on": dup})
            continue
        stage = route(lead)
        record = {**lead, "stage": stage, "score": lead["budget_usd"] // 50 +
                  (3 if lead["intent"] == "hot" else 1 if lead["intent"] == "warm" else 0)}
        routed[stage].append(record)
        crm.append(record)  # dedupe within the same batch too

    out = Path("output")
    out.mkdir(exist_ok=True)
    for stage, rows in routed.items():
        with open(out / f"{stage}.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"inbox: {len(inbox)}")
    for k, v in routed.items():
        print(f"  {k:<11} {len(v)}")
    print("wrote output/{hot,warm,review,spam,duplicates}.jsonl")


if __name__ == "__main__":
    main()
