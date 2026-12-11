#!/usr/bin/env python3
"""
openspec_crossplay_linter.py
Deterministic stdlib-only Cross-Play Output Stylesheet linter for openspec-explore v2.0.0.

Enforces:
  1. ERR_LOCAL_PATH_LEAK       - Zero local sandbox/container paths in output.
  2. ERR_HIDDEN_MARKDOWN_LINK  - Zero [label](url) links in terminal_plain mode
                                 (emits WARN_DEPRECATED_MODE in legacy_inline_unlinked).
  3. ERR_UNVERIFIED_DRIVE_ID   - Every Drive ID in URLs or Drive ID fields must exist in manifest.
  4. ERR_INCOMPLETE_DRIVE_REF  - Every referenced manifest file/folder must include all 4 parts:
                                 exact filename, full_path starting with "My Drive",
                                 quoted drive_id, and exact expanded URL.
  5. ERR_MISSING_TURN_PDF      - Turn PDF must exist in manifest and appear in output
                                 (unless --allow-no-turn-pdf is passed).
  6. ERR_TRUNCATED_SHARDS      - Every manifest file with is_shard=true must appear in output
                                 with its drive_id, filename, and expanded URL.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Set


LOCAL_PATH_PATTERNS = [
    re.compile(r"/working_dir/[^\s\"'<>`)\]]*"),
    re.compile(r"/tmp/[^\s\"'<>`)\]]*"),
    re.compile(r"/dev/shm/[^\s\"'<>`)\]]*"),
    re.compile(r"(?:^|[\s\"'(`])(artifacts/file_generation/[^\s\"'<>`)\]]*)"),
]

MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(https?://[^)\s]+\)")

DRIVE_FILE_URL_RE = re.compile(
    r"https?://drive\.google\.com/file/d/([A-Za-z0-9_-]{8,})"
)
DRIVE_FOLDER_URL_RE = re.compile(
    r"https?://drive\.google\.com/drive/folders/([A-Za-z0-9_-]{8,})"
)
DRIVE_OPEN_URL_RE = re.compile(
    r"https?://drive\.google\.com/open\?id=([A-Za-z0-9_-]{8,})"
)
DRIVE_ID_FIELD_RE = re.compile(
    r"Drive\s+ID\s*:\s*[\"']?([A-Za-z0-9_-]{8,})[\"']?", re.IGNORECASE
)


def _add_issue(bucket: List[Dict[str, str]], code: str, message: str) -> None:
    bucket.append({"code": code, "message": message})


def _extract_drive_ids(text: str) -> Set[str]:
    found: Set[str] = set()
    for pattern in (
        DRIVE_FILE_URL_RE,
        DRIVE_FOLDER_URL_RE,
        DRIVE_OPEN_URL_RE,
        DRIVE_ID_FIELD_RE,
    ):
        for match in pattern.finditer(text):
            found.add(match.group(1))
    return found


def _has_four_part_ref_near_id(
    text: str,
    drive_id: str,
    filename: str,
    full_path: str,
    url: str,
    window: int = 800,
) -> List[str]:
    """
    Check all occurrences of drive_id in text. If at least one occurrence has all 4
    required elements within +/- `window` chars, return [] (valid). Otherwise return
    the minimal list of missing elements from the closest/best occurrence.
    """
    quoted_double = f'"{drive_id}"'
    quoted_single = f"'{drive_id}'"

    positions = [m.start() for m in re.finditer(re.escape(drive_id), text)]
    if not positions:
        return ["drive_id_not_found"]

    best_missing: List[str] | None = None
    for pos in positions:
        start = max(0, pos - window)
        end = min(len(text), pos + len(drive_id) + window)
        snippet = text[start:end]

        missing: List[str] = []
        if not filename or filename not in snippet:
            missing.append(f"exact filename ({filename!r})")
        if not full_path or not full_path.startswith("My Drive") or full_path not in snippet:
            missing.append(f"full_path starting with 'My Drive' ({full_path!r})")
        if quoted_double not in snippet and quoted_single not in snippet:
            missing.append(f"explicitly quoted drive_id ({quoted_double})")
        if not url or url not in snippet:
            missing.append(f"exact expanded url ({url!r})")

        if not missing:
            return []
        if best_missing is None or len(missing) < len(best_missing):
            best_missing = missing

    return best_missing or ["unknown"]


def lint_output(
    text: str,
    manifest: Dict[str, Any],
    mode: str = "terminal_plain",
    allow_no_turn_pdf: bool = False,
) -> Dict[str, Any]:
    errors: List[Dict[str, str]] = []
    warnings: List[Dict[str, str]] = []

    # 1. ERR_LOCAL_PATH_LEAK
    leaked_paths: List[str] = []
    for pat in LOCAL_PATH_PATTERNS:
        for m in pat.finditer(text):
            val = m.group(1) if m.lastindex else m.group(0)
            if val not in leaked_paths:
                leaked_paths.append(val)
    for leak in leaked_paths:
        _add_issue(
            errors,
            "ERR_LOCAL_PATH_LEAK",
            f"Local sandbox/container path leaked in output: {leak}",
        )

    # 2. ERR_HIDDEN_MARKDOWN_LINK / WARN_DEPRECATED_MODE
    md_links = MARKDOWN_LINK_RE.findall(text)
    if mode == "legacy_inline_unlinked":
        _add_issue(
            warnings,
            "WARN_DEPRECATED_MODE",
            "Output mode 'legacy_inline_unlinked' is deprecated; migrate to 'terminal_plain'.",
        )
    else:
        for link in md_links:
            _add_issue(
                errors,
                "ERR_HIDDEN_MARKDOWN_LINK",
                f"Hidden markdown anchor link forbidden in terminal_plain mode: {link}",
            )

    # Collect valid manifest IDs and entries
    files: List[Dict[str, Any]] = list(manifest.get("files") or [])
    bay_folder_id: str | None = manifest.get("bay_folder_id")
    bay_folder_path: str = manifest.get("bay_folder_path") or ""
    bay_name: str = manifest.get("bay_name") or (
        bay_folder_path.split("/")[-1].strip() if bay_folder_path else ""
    )
    turn_pdf_id: str | None = manifest.get("turn_pdf_id")

    valid_ids: Set[str] = set()
    if bay_folder_id:
        valid_ids.add(str(bay_folder_id))
    if turn_pdf_id:
        valid_ids.add(str(turn_pdf_id))
    files_by_id: Dict[str, Dict[str, Any]] = {}
    for entry in files:
        did = entry.get("drive_id")
        if did:
            did_str = str(did)
            valid_ids.add(did_str)
            files_by_id[did_str] = entry

    # 3. ERR_UNVERIFIED_DRIVE_ID
    referenced_ids = _extract_drive_ids(text)
    for rid in sorted(referenced_ids):
        if rid not in valid_ids:
            _add_issue(
                errors,
                "ERR_UNVERIFIED_DRIVE_ID",
                f"Drive ID '{rid}' appears in output but is missing from the verified manifest.",
            )

    # 4. ERR_INCOMPLETE_DRIVE_REF
    checked_ids: Set[str] = set()
    for entry in files:
        did = str(entry.get("drive_id") or "")
        if not did or did not in text:
            continue
        checked_ids.add(did)
        filename = str(entry.get("filename") or "")
        full_path = str(entry.get("full_path") or "")
        url = str(entry.get("url") or "")
        if not url:
            if entry.get("is_folder"):
                url = f"https://drive.google.com/drive/folders/{did}"
            else:
                url = f"https://drive.google.com/file/d/{did}/view"

        missing = _has_four_part_ref_near_id(text, did, filename, full_path, url)
        if missing:
            _add_issue(
                errors,
                "ERR_INCOMPLETE_DRIVE_REF",
                f"Incomplete 4-part Drive reference for '{filename}' (ID: {did}); missing: {', '.join(missing)}.",
            )

    if bay_folder_id and str(bay_folder_id) in text and str(bay_folder_id) not in checked_ids:
        bf_id = str(bay_folder_id)
        bf_url = f"https://drive.google.com/drive/folders/{bf_id}"
        missing = _has_four_part_ref_near_id(
            text, bf_id, bay_name, bay_folder_path, bf_url
        )
        if missing:
            _add_issue(
                errors,
                "ERR_INCOMPLETE_DRIVE_REF",
                f"Incomplete 4-part Drive reference for bay folder '{bay_name}' (ID: {bf_id}); missing: {', '.join(missing)}.",
            )

    # 5. ERR_MISSING_TURN_PDF
    if not allow_no_turn_pdf:
        turn_pdf_entries = [e for e in files if e.get("is_turn_pdf") is True]
        if turn_pdf_id and str(turn_pdf_id) in files_by_id:
            if files_by_id[str(turn_pdf_id)] not in turn_pdf_entries:
                turn_pdf_entries.append(files_by_id[str(turn_pdf_id)])

        if not turn_pdf_entries and not turn_pdf_id:
            _add_issue(
                errors,
                "ERR_MISSING_TURN_PDF",
                "Manifest does not declare a Turn PDF (set turn_pdf_id or a file with is_turn_pdf: true).",
            )
        else:
            matched_turn_pdf = False
            for entry in turn_pdf_entries:
                did = str(entry.get("drive_id") or "")
                url = str(entry.get("url") or f"https://drive.google.com/file/d/{did}/view")
                if did and did in text and url in text:
                    matched_turn_pdf = True
                    break
            if not matched_turn_pdf and turn_pdf_id:
                did = str(turn_pdf_id)
                url = f"https://drive.google.com/file/d/{did}/view"
                if did in text and url in text:
                    matched_turn_pdf = True
            if not matched_turn_pdf:
                _add_issue(
                    errors,
                    "ERR_MISSING_TURN_PDF",
                    "Mandatory Turn PDF Drive ID and expanded URL do not appear in output text.",
                )

    # 6. ERR_TRUNCATED_SHARDS
    shard_entries = [e for e in files if e.get("is_shard") is True]
    for shard in shard_entries:
        did = str(shard.get("drive_id") or "")
        fname = str(shard.get("filename") or "")
        url = str(shard.get("url") or (f"https://drive.google.com/file/d/{did}/view" if did else ""))
        missing_parts: List[str] = []
        if not did or did not in text:
            missing_parts.append("drive_id")
        if not fname or fname not in text:
            missing_parts.append("filename")
        if not url or url not in text:
            missing_parts.append("url")
        if missing_parts:
            _add_issue(
                errors,
                "ERR_TRUNCATED_SHARDS",
                f"Shard '{fname}' (ID: {did}) is truncated or missing from output ({', '.join(missing_parts)}).",
            )

    return {
        "status": "PASS" if len(errors) == 0 else "FAIL",
        "valid": len(errors) == 0,
        "mode": mode,
        "allow_no_turn_pdf": allow_no_turn_pdf,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Lint OpenSpec cross-play output against a verified Google Drive manifest."
    )
    parser.add_argument(
        "--output-file",
        required=True,
        help="Path to the drafted OpenSpec output text/markdown file.",
    )
    parser.add_argument(
        "--manifest",
        required=True,
        help="Path to the verified Drive manifest JSON file.",
    )
    parser.add_argument(
        "--mode",
        choices=["terminal_plain", "legacy_inline_unlinked"],
        default="terminal_plain",
        help="Output stylesheet mode (default: terminal_plain).",
    )
    parser.add_argument(
        "--allow-no-turn-pdf",
        action="store_true",
        default=False,
        help="Bypass the mandatory Turn PDF check (use only for special maintenance runs).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Print structured JSON report to stdout.",
    )
    args = parser.parse_args()

    out_path = Path(args.output_file)
    manifest_path = Path(args.manifest)

    if not out_path.is_file():
        print(f"ERROR: Output file not found: {out_path}", file=sys.stderr)
        sys.exit(1)
    if not manifest_path.is_file():
        print(f"ERROR: Manifest file not found: {manifest_path}", file=sys.stderr)
        sys.exit(1)

    text = out_path.read_text(encoding="utf-8")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: Invalid manifest JSON: {exc}", file=sys.stderr)
        sys.exit(1)

    report = lint_output(
        text=text,
        manifest=manifest,
        mode=args.mode,
        allow_no_turn_pdf=args.allow_no_turn_pdf,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status = "PASS" if report["valid"] else "FAIL"
        print(
            f"[OpenSpec Cross-Play Linter] {status} | mode={report['mode']} "
            f"| errors={report['error_count']} | warnings={report['warning_count']}"
        )
        for err in report["errors"]:
            print(f"  ERROR [{err['code']}]: {err['message']}")
        for warn in report["warnings"]:
            print(f"  WARN  [{warn['code']}]: {warn['message']}")

    sys.exit(0 if report["valid"] else 1)


if __name__ == "__main__":
    main()
