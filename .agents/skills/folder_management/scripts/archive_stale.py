#!/usr/bin/env python3
"""Zero-dependency routine to auto-archive stale prepared applications (>30 days)."""

from __future__ import annotations

import argparse
import csv
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path


def resolve_root(override: str | None) -> Path:
    if override:
        return Path(override).resolve()
    candidate = Path(__file__).resolve().parents[4]
    if (candidate / "data").exists():
        return candidate
    return Path.cwd().resolve()


def parse_slug_date(folder_name: str, fallback_mtime: float) -> date:
    match = re.search(r"_(\d{8})(?:_v\d+)?$", folder_name)
    if match:
        try:
            return datetime.strptime(match.group(1), "%Y%m%d").date()
        except ValueError:
            pass
    return datetime.fromtimestamp(fallback_mtime).date()


def update_tracker(tracker_path: Path, archived_slugs: set[str], reference_date: date) -> int:
    if not tracker_path.exists():
        return 0

    with tracker_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)

    updated_count = 0
    for row in rows:
        notes = (row.get("notes") or "").strip()
        status = (row.get("status") or "").strip().lower()

        # Check if row corresponds to an archived slug
        matches = False
        for slug in archived_slugs:
            if slug in notes:
                matches = True
                break

        if matches and status == "packaged":
            row["status"] = "archived"
            tag = f"auto-archived on {reference_date} (>30d prepared)"
            if tag not in notes:
                row["notes"] = f"{notes}; {tag}" if notes else tag
            updated_count += 1

    if updated_count > 0:
        with tracker_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    return updated_count


def archive_stale(
    prepared_dir: Path,
    archive_dir: Path,
    tracker_path: Path,
    days: int = 30,
    ref_date: date | None = None,
    dry_run: bool = False,
    quiet: bool = False,
) -> list[str]:
    if ref_date is None:
        ref_date = date.today()

    if not prepared_dir.exists():
        if not quiet:
            print(f"Prepared directory does not exist: {prepared_dir}")
        return []

    archive_dir.mkdir(parents=True, exist_ok=True)

    archived_slugs: list[str] = []

    for entry in sorted(prepared_dir.iterdir()):
        if not entry.is_dir() or entry.name.startswith("."):
            continue

        item_date = parse_slug_date(entry.name, entry.stat().st_mtime)
        age = (ref_date - item_date).days

        if age > days:
            target = archive_dir / entry.name
            if target.exists():
                # Avoid clobbering existing target by appending a timestamp
                timestamp = ref_date.strftime("%Y%m%d")
                target = archive_dir / f"{entry.name}_archived_{timestamp}"

            if dry_run:
                archived_slugs.append(f"{entry.name} (age: {age}d -> would move to {target.name})")
            else:
                shutil.move(str(entry), str(target))
                archived_slugs.append(entry.name)

    if not dry_run and archived_slugs:
        update_tracker(tracker_path, set(archived_slugs), ref_date)

    if archived_slugs:
        prefix = "[dry-run] Would auto-archive" if dry_run else "📦 Auto-archived"
        print(f"{prefix} {len(archived_slugs)} stale prepared application(s) (>{days} days):")
        for slug in archived_slugs:
            print(f"  - {slug}")
    elif not quiet:
        print(f"No stale prepared applications (>{days} days).")

    return archived_slugs


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-archive prepared applications older than 30 days")
    parser.add_argument("--days", type=int, default=30, help="Age threshold in days (default: 30)")
    parser.add_argument("--date", default=None, help="Reference date YYYY-MM-DD (default: today)")
    parser.add_argument("--dry-run", action="store_true", help="Inspect without moving folders or editing tracker")
    parser.add_argument("--quiet", action="store_true", help="Suppress output when no applications are archived")
    parser.add_argument("--root", default=None, help="Override repository root directory")
    args = parser.parse_args()

    root = resolve_root(args.root)
    prepared_dir = root / "applications" / "prepared"
    archive_dir = root / "applications" / "archive"
    tracker_path = root / "data" / "tracker.csv"

    ref_date = datetime.strptime(args.date, "%Y-%m-%d").date() if args.date else date.today()

    archive_stale(
        prepared_dir=prepared_dir,
        archive_dir=archive_dir,
        tracker_path=tracker_path,
        days=args.days,
        ref_date=ref_date,
        dry_run=args.dry_run,
        quiet=args.quiet,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
