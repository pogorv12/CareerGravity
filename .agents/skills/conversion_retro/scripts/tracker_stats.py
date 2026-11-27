#!/usr/bin/env python3
"""Zero-dependency conversion analytics calculator for data/tracker.csv."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

REPLIED_STATUSES = {"replied", "interviewing", "offer"}
INTERVIEW_STATUSES = {"interviewing", "offer"}
APPLIED_STATUSES = {"applied", "replied", "interviewing", "offer", "rejected", "ghosted"}


def resolve_root(override: str | None) -> Path:
    if override:
        return Path(override).resolve()
    candidate = Path(__file__).resolve().parents[4]
    if (candidate / "data_example").exists() or (candidate / "data").exists():
        return candidate
    return Path.cwd().resolve()


def score_band(raw: str) -> str:
    try:
        val = float(raw)
    except (TypeError, ValueError):
        return "unknown"
    if val >= 80:
        return "80-100 (Strong)"
    if val >= 65:
        return "65-79 (Solid)"
    if val >= 50:
        return "50-64 (Stretch)"
    return "<50 (Weak)"


def summarize_group(rows: list[dict[str, str]]) -> dict[str, Any]:
    total = len(rows)
    applied = [r for r in rows if (r.get("status") or "").strip().lower() in APPLIED_STATUSES]
    replied = [
        r for r in applied
        if (r.get("status") or "").strip().lower() in REPLIED_STATUSES
        or ((r.get("reply_days") or "").strip() != "")
    ]
    interviews = [
        r for r in applied
        if (r.get("status") or "").strip().lower() in INTERVIEW_STATUSES
        or ((r.get("interview_stage") or "none").strip().lower() not in {"", "none"})
    ]
    offers = [r for r in applied if (r.get("status") or "").strip().lower() == "offer"]

    reply_days_vals: list[float] = []
    for r in replied:
        try:
            reply_days_vals.append(float(r["reply_days"]))
        except (KeyError, TypeError, ValueError):
            pass

    n_app = len(applied)
    return {
        "total_rows": total,
        "applied": n_app,
        "replied": len(replied),
        "interviews": len(interviews),
        "offers": len(offers),
        "reply_rate_pct": round(100.0 * len(replied) / n_app, 1) if n_app else 0.0,
        "interview_rate_pct": round(100.0 * len(interviews) / n_app, 1) if n_app else 0.0,
        "avg_reply_days": round(sum(reply_days_vals) / len(reply_days_vals), 1) if reply_days_vals else None,
    }


def group_by(rows: list[dict[str, str]], key_fn) -> dict[str, dict[str, Any]]:
    buckets: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in rows:
        buckets[key_fn(r)].append(r)
    return {k: summarize_group(v) for k, v in sorted(buckets.items())}


def main() -> int:
    parser = argparse.ArgumentParser(description="CareerGravity tracker.csv conversion analytics (stdlib only)")
    parser.add_argument("--file", default="", help="Override tracker.csv path (default: data/tracker.csv)")
    parser.add_argument("--root", default=None, help="Override repository root directory")
    args = parser.parse_args()

    root = resolve_root(args.root)
    csv_path = Path(args.file).resolve() if args.file else root / "data" / "tracker.csv"
    if not csv_path.exists():
        print(json.dumps({"error": f"Missing tracker file: {csv_path}"}), file=sys.stderr)
        return 1

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    status_counts: dict[str, int] = defaultdict(int)
    missing_archetype = 0
    for r in rows:
        status_counts[(r.get("status") or "unknown").strip().lower()] += 1
        if not (r.get("archetype") or "").strip():
            missing_archetype += 1

    payload = {
        "tracker_file": str(csv_path),
        "overall": summarize_group(rows),
        "status_counts": dict(sorted(status_counts.items())),
        "data_quality": {
            "rows_missing_archetype": missing_archetype,
            "rows_packaged_not_yet_applied": status_counts.get("packaged", 0),
        },
        "by_archetype": group_by(rows, lambda r: (r.get("archetype") or "(unassigned)").strip() or "(unassigned)"),
        "by_score_band": group_by(rows, lambda r: score_band(r.get("match_score", ""))),
        "by_channel": group_by(rows, lambda r: (r.get("channel") or "unknown").strip().lower() or "unknown"),
        "by_outreach": group_by(rows, lambda r: (r.get("outreach_sent") or "no").strip().lower() or "no"),
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
