#!/usr/bin/env python3
"""
Once Human Public Archive — Automated Hygiene, OpSec, DMCA & Parity Checker
===========================================================================
Run before publishing to verify:
  1. ZERO PII leaks (local user-profile paths, file:/// URIs)
  2. ZERO unmasked API/signing tokens or secrets
  3. ZERO proprietary game files (.pyc, .npk, .dll, .exe, *_dis.txt)
  4. Valid JSON, CSV, and Python syntax across all archive assets
  5. All relative Markdown links resolve to existing files
  6. 100% file-structure & key-metric parity across docs/en/, docs/zh-CN/, and docs/tr/
"""
import csv
import json
import os
import py_compile
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_EXTS = {".pyc", ".npk", ".dll", ".exe", ".so", ".pyd"}
FORBIDDEN_NAMES = re.compile(r"(_dis\.txt$|disasm\.txt$|npk_all_names\.txt$)", re.I)

PII_PATTERNS = [
    ("WIN_USERS_PATH", re.compile(r"(?i)[A-Z]:[/\\]Users[/\\](?!<)")),
    ("FILE_URI", re.compile(r"file:///")),
]

def _secret_prefix(*codes):
    """Assemble a token prefix from code points so no secret fragment is stored verbatim."""
    return "".join(chr(c) for c in codes)


SECRET_PATTERNS = [
    ("BIGDATA_TOKEN_GLOBAL", re.compile(_secret_prefix(105, 52, 48, 116) + r"[A-Za-z0-9]{6,}")),
    ("BIGDATA_TOKEN_CN", re.compile(_secret_prefix(122, 77, 98, 119) + r"[A-Za-z0-9]{6,}")),
    ("SIGN_TOKEN_HEX", re.compile(_secret_prefix(102, 102, 99, 98) + r"[A-Za-z0-9]{6,}")),
    ("AWS_KEY", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GITHUB_TOKEN", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}")),
    ("PRIVATE_KEY_BLOCK", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")

# Core numeric anchors that MUST remain exact in key English & Chinese docs
PARITY_ANCHORS = {
    "phase1/01_lootbox_gacha_audit.md": ["1600115", "320003", "0.107%", "7.00%", "77.98%", "80.17%", "0.50%"],
    "phase2/02_deep_audit_monetization_bots_telemetry.md": ["635", "720", "251", "478", "3,114", "1e-06", "246", "794", "1,500,000"],
    "phase3/03_master_audit.md": ["330003", "35.85", "794", "11,832", "limit_ad_tracking"],
    "phase3_corrections/corrections_report.md": ["17.4749", "349.50", "35.85", "67.47", "100,972", "794"],
    "phase4/04_phase4_stage1_report.md": ["1,890", "1,321", "693", "670", "66.67", "34,865", "114083c7"],
    "phase4/study1_market_wtb_min_fee.md": ["2,241", "1,890", "1,321", "L985", "1,000", "240"],
    "phase4/study2_bundle_deduction_pricing.md": ["478", "180100013", "670", "170100001", "2,080", "2,340"],
    "phase4/study3_deviation_traits_shiny.md": ["69:1", "42:1", "38:1", "34:1", "52", "175", "L5004"],
    "phase4/study4_live_patch_delta_and_reverify.md": ["114083c7", "3e14b370", "87000540", "forbiden_pcdn", "34,865"],
}


def norm_num(s: str) -> str:
    # Allow dot/comma thousand separators across locales
    return s.replace(",", "").replace(".", "")


def main():
    errors = []
    warnings = []
    checked_files = 0

    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        if ".git" in p.parts or "__pycache__" in p.parts:
            continue
        rel = p.relative_to(ROOT).as_posix()
        checked_files += 1

        # 1. Forbidden proprietary binaries / disasm dumps
        if p.suffix.lower() in FORBIDDEN_EXTS or FORBIDDEN_NAMES.search(p.name):
            errors.append(f"[DMCA] Forbidden proprietary/dump file present: {rel}")
            continue

        # Skip self when scanning regex definitions
        is_self = (p.resolve() == Path(__file__).resolve())
        txt = p.read_text(encoding="utf-8", errors="replace")

        if not is_self:
            for label, pat in PII_PATTERNS:
                if pat.search(txt):
                    errors.append(f"[PII:{label}] Found in {rel}")
            for label, pat in SECRET_PATTERNS:
                if pat.search(txt):
                    errors.append(f"[SECRET:{label}] Found in {rel}")

        # 2. Format validation
        if p.suffix == ".json":
            try:
                json.loads(txt)
            except Exception as e:
                errors.append(f"[JSON] Invalid JSON in {rel}: {e}")
        elif p.suffix == ".csv":
            try:
                rows = list(csv.reader(txt.splitlines()))
                if len(rows) < 2:
                    errors.append(f"[CSV] Empty CSV: {rel}")
            except Exception as e:
                errors.append(f"[CSV] Invalid CSV in {rel}: {e}")
        elif p.suffix == ".py":
            try:
                py_compile.compile(str(p), doraise=True)
            except Exception as e:
                errors.append(f"[PY] Syntax error in {rel}: {e}")
        elif p.suffix == ".md":
            # Strip fenced code blocks and inline code spans before validating Markdown links
            prose = re.sub(r"```[\s\S]*?```", "", txt)
            prose = re.sub(r"`[^`\n]+`", "", prose)
            for m in MD_LINK_RE.finditer(prose):
                href = m.group(1).strip()
                if href.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = href.split("#")[0]
                if not target_path:
                    continue
                resolved = (p.parent / target_path).resolve()
                if not resolved.exists():
                    errors.append(f"[LINK] Broken relative link '{href}' in {rel}")

    # 3. Directory parity across tr / en / zh-CN
    tr_dir = ROOT / "docs" / "tr"
    en_dir = ROOT / "docs" / "en"
    zh_dir = ROOT / "docs" / "zh-CN"

    tr_files = {p.relative_to(tr_dir).as_posix() for p in tr_dir.rglob("*.md")}
    en_files = {p.relative_to(en_dir).as_posix() for p in en_dir.rglob("*.md")}
    zh_files = {p.relative_to(zh_dir).as_posix() for p in zh_dir.rglob("*.md")}

    for lang_name, fset in [("en", en_files), ("zh-CN", zh_files)]:
        missing = sorted(tr_files - fset)
        for m in missing:
            errors.append(f"[PARITY:{lang_name}] Missing translated file: docs/{lang_name}/{m}")
        if "MASTER_SUMMARY.md" not in fset:
            errors.append(f"[PARITY:{lang_name}] Missing docs/{lang_name}/MASTER_SUMMARY.md")

    # 4. Numeric parity check in EN & zh-CN
    for lang_name, base_dir in [("en", en_dir), ("zh-CN", zh_dir)]:
        for rel, anchors in PARITY_ANCHORS.items():
            fp = base_dir / rel
            if not fp.exists():
                continue
            txt = fp.read_text(encoding="utf-8", errors="replace")
            flat = txt.replace(",", "").replace(".", "")
            for a in anchors:
                if a not in txt and norm_num(a) not in flat:
                    errors.append(f"[NUMERIC:{lang_name}] Anchor '{a}' missing in docs/{lang_name}/{rel}")

    print("=" * 88)
    print(f"ARCHIVE HYGIENE CHECK — Scanned {checked_files} files under {ROOT.name}")
    print(f"Docs parity: tr={len(tr_files)} | en={len(en_files)} | zh-CN={len(zh_files)}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    print("=" * 88)
    for e in errors[:60]:
        print("  FAIL:", e)
    if len(errors) > 60:
        print(f"  ... and {len(errors) - 60} more errors.")
    sys.exit(0 if not errors else 1)


if __name__ == "__main__":
    main()
