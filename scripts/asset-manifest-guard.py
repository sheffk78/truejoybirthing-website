#!/usr/bin/env python3
"""
asset-manifest-guard.py — enforces "changed bytes must change the URL" for images.

WHY THIS EXISTS
---------------
public/_headers serves /images/* and /*.webp with max-age=31536000 (one year).
Those filenames are stable and hand-written. So when we replace an image by
overwriting the file at the same path, the new bytes are invisible to anything
holding a cached copy — browser, edge, or both. The deploy succeeds, the HTML
is correct, and the old image keeps showing.

On 2026-12-21 that cost four deploy cycles on north-las-vegas-nv. Renaming the
files fixed it. This script makes renaming mandatory instead of remembered.

Astra 6.3 review of that incident rated this build-time invariant the strongest
available fix: it PREVENTS the bad state rather than trying to detect it by
sampling CDN edges after the fact.
(see SYSTEM/reports/2026-12-22-tjb-deploy-cache-review/astra-verdict.md)

MODES
-----
  seed            Establish the baseline from the current working tree.
                  Use after a fix lands and is verified live.
  check <slug>    FAIL if any image referenced by that city changed content at
                  an unchanged path since the baseline. Also FAILs if a
                  referenced image is missing from disk. New paths pass.
  check --all     Same, across every image in public/images (slow-ish, run
                  occasionally or in CI).
  status          Show manifest size / age.

USAGE
  python3 scripts/asset-manifest-guard.py seed
  python3 scripts/asset-manifest-guard.py check north-las-vegas-nv
  python3 scripts/asset-manifest-guard.py check --all

EXIT CODES
  0 pass    1 violation    2 usage/error
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
IMAGES_DIR = PROJECT_DIR / "public" / "images"
MANIFEST = PROJECT_DIR / "artifacts" / "asset-manifest.json"
CITIES_TS = PROJECT_DIR / "src" / "data" / "cities.ts"

IMG_EXT = r"webp|jpe?g|png|avif|gif|svg"
REF_RE = re.compile(r"""['"](/images/[^'"]+\.(?:""" + IMG_EXT + r"""))['"]""")


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest() -> dict:
    if MANIFEST.exists():
        try:
            return json.loads(MANIFEST.read_text())
        except json.JSONDecodeError:
            print(f"  ! manifest unreadable, treating as empty: {MANIFEST}")
    return {"version": 1, "created": None, "images": {}}


def save_manifest(m: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    tmp = MANIFEST.with_suffix(".tmp")
    tmp.write_text(json.dumps(m, indent=1, sort_keys=True))
    tmp.replace(MANIFEST)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def record_path(m: dict, url_path: str, disk: Path) -> None:
    m["images"][url_path] = {
        "sha256": sha256_of(disk),
        "bytes": disk.stat().st_size,
        "recorded": now(),
    }


# ---------------------------------------------------------------- city refs

def city_image_refs(slug: str) -> list[str]:
    """Image URLs referenced by one city block in cities.ts."""
    if not CITIES_TS.exists():
        return []
    text = CITIES_TS.read_text(errors="replace")
    i = text.find(f'"{slug}": {{')
    if i < 0:
        i = text.find(f"'{slug}': {{")
    if i < 0:
        return []
    block = text[i:i + 20000]
    m = re.search(r"\n\s*[\"'][a-z][a-z-]+-[a-z]{2}[\"']:\s*\{", block[10:])
    if m:
        block = block[:10 + m.start()]
    return sorted(set(REF_RE.findall(block)))


def all_image_paths() -> list[str]:
    if not IMAGES_DIR.exists():
        return []
    out = []
    for p in IMAGES_DIR.rglob("*"):
        if p.is_file() and p.suffix.lower().lstrip(".") in IMG_EXT.split("|"):
            out.append("/images/" + str(p.relative_to(IMAGES_DIR)))
    return sorted(out)


# ---------------------------------------------------------------- modes

def cmd_seed(_args) -> int:
    m = load_manifest()
    if not m.get("created"):
        m["created"] = now()
    paths = all_image_paths()
    if not paths:
        print(f"  ! no images under {IMAGES_DIR}")
        return 2
    added = updated = 0
    for url_path in paths:
        disk = PROJECT_DIR / "public" / url_path.lstrip("/")
        if not disk.exists():
            continue
        digest = sha256_of(disk)
        prev = m["images"].get(url_path)
        if prev is None:
            added += 1
        elif prev["sha256"] != digest:
            updated += 1
        m["images"][url_path] = {
            "sha256": digest,
            "bytes": disk.stat().st_size,
            "recorded": now(),
        }
    m["last_seeded"] = now()
    save_manifest(m)
    print(f"  seeded {len(m['images'])} image(s) → {MANIFEST.relative_to(PROJECT_DIR)}")
    print(f"  new: {added}   re-baselined: {updated}")
    return 0


def check_paths(paths: list[str], m: dict, label: str) -> tuple[int, list[str]]:
    """Returns (violations, messages). violation = content changed at same path."""
    violations, msgs = [], []
    missing, fresh = [], []
    for url_path in paths:
        disk = PROJECT_DIR / "public" / url_path.lstrip("/")
        if not disk.exists():
            missing.append(url_path)
            continue
        digest = sha256_of(disk)
        prev = m["images"].get(url_path)
        if prev is None:
            fresh.append(url_path)
        elif prev["sha256"] != digest:
            violations.append(url_path)
            msgs.append(
                f"CONTENT CHANGED AT SAME PATH: {url_path}\n"
                f"      baseline {prev['sha256'][:12]}… ({prev['bytes']}B) → now {digest[:12]}… ({disk.stat().st_size}B)\n"
                f"      This URL has a 1-year cache. The new bytes will NOT reach a visitor who has\n"
                f"      already loaded this path. RENAME the file (content-addressed preferred,\n"
                f"      e.g. stem-{digest[:6]}.webp) and update the reference in cities.ts."
            )
    print(f"  [{label}] checked {len(paths)} image(s): "
          f"{len(paths) - len(violations) - len(missing) - len(fresh)} unchanged, "
          f"{len(fresh)} new, {len(violations)} changed-at-same-path, {len(missing)} missing")

    for msg in msgs:
        print(f"  ✗ {msg}")

    if missing:
        for p in missing[:20]:
            print(f"  ✗ MISSING ON DISK: {p}")
        if len(missing) > 20:
            print(f"  ✗ …and {len(missing) - 20} more missing")
        violations.extend(missing)

    if fresh:
        for p in fresh[:20]:
            print(f"  · new (added to baseline): {p}")

    return len(violations), msgs


def cmd_check(args) -> int:
    m = load_manifest()
    if not m["images"]:
        print("  ! manifest is empty — run `seed` first to establish a baseline.")
        return 2

    if args.all:
        paths = all_image_paths()
        label = "all images"
    else:
        if not args.slug:
            print("  ! check needs a city slug, or --all")
            return 2
        paths = city_image_refs(args.slug)
        if not paths:
            print(f"  ! no image references found for city '{args.slug}' in cities.ts")
            return 2
        label = args.slug

    n_viol, _ = check_paths(paths, m, label)

    if n_viol:
        print(f"\n  FAIL — {n_viol} violation(s). See rename guidance above.")
        return 1

    # commit newly-seen paths to the baseline so tomorrow's run has them
    changed = False
    for url_path in paths:
        if url_path not in m["images"]:
            disk = PROJECT_DIR / "public" / url_path.lstrip("/")
            if disk.exists():
                record_path(m, url_path, disk)
                changed = True
    if changed:
        save_manifest(m)
    print(f"\n  PASS — {label}: every referenced image is unchanged at its path, or new.")
    return 0


def cmd_status(_args) -> int:
    m = load_manifest()
    imgs = m.get("images", {})
    print(f"  manifest: {MANIFEST}")
    print(f"  exists:   {MANIFEST.exists()}")
    print(f"  images:   {len(imgs)}")
    print(f"  created:  {m.get('created')}")
    print(f"  seeded:   {m.get('last_seeded')}")
    on_disk = len(all_image_paths())
    print(f"  on disk:  {on_disk} image file(s)")
    untracked = set(all_image_paths()) - set(imgs)
    if untracked:
        print(f"  untracked: {len(untracked)} (will be added as 'new' on next check)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("seed", help="establish / refresh the baseline from the working tree")
    p_check = sub.add_parser("check", help="fail if a referenced image changed at an unchanged path")
    p_check.add_argument("slug", nargs="?", help="city slug, e.g. north-las-vegas-nv")
    p_check.add_argument("--all", action="store_true", help="check every image in public/images")
    sub.add_parser("status", help="show manifest state")

    args = ap.parse_args()
    return {"seed": cmd_seed, "check": cmd_check, "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
