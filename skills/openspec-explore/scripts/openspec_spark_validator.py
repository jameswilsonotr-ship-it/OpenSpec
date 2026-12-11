#!/usr/bin/env python3
"""
openspec_spark_validator.py
Zero-dependency Python 3.11 validator implementing the exact spec-driven rules
from jameswilsonotr-ship-it/OpenSpec (commit 7413e4142d8e, schemas/spec-driven/schema.yaml).
Works identically in Gemini Spark (Node 18), Colab, Local Steel, and GitHub Actions CI.
"""
import argparse
import json
import re
import sys
from pathlib import Path


def validate_spec_markdown(spec_path: Path, is_new_capability: bool = True, strict: bool = True):
    errors = []
    warnings = []
    text = spec_path.read_text(encoding="utf-8")

    if is_new_capability:
        m_purp = re.search(r"^## Purpose\s*\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
        if not m_purp:
            errors.append(f"{spec_path}: Missing '## Purpose' section.")
        else:
            purp_body = m_purp.group(1).strip()
            if len(purp_body) < 50:
                msg = f"{spec_path}: '## Purpose' is {len(purp_body)} chars (< 50 chars minimum)."
                (errors if strict else warnings).append(msg)

    req_matches = list(re.finditer(r"^### Requirement:\s*(.+)$", text, flags=re.M))
    if not req_matches:
        errors.append(f"{spec_path}: Must contain at least one '### Requirement: <name>' block.")

    for idx, rm in enumerate(req_matches):
        req_name = rm.group(1).strip()
        start = rm.end()
        end = req_matches[idx + 1].start() if idx + 1 < len(req_matches) else len(text)
        next_h2 = re.search(r"^## ", text[start:end], flags=re.M)
        if next_h2:
            end = start + next_h2.start()
        block = text[start:end]

        scen_matches = list(re.finditer(r"^#### Scenario:\s*(.+)$", block, flags=re.M))
        if not scen_matches:
            errors.append(f"{spec_path}: Requirement '{req_name}' has zero '#### Scenario:' blocks.")
            continue

        desc = block[:scen_matches[0].start()].strip()
        if len(desc) > 500:
            msg = f"{spec_path}: Requirement '{req_name}' description is {len(desc)} chars (> 500 limit)."
            (errors if strict else warnings).append(msg)
        if not re.search(r"\b(SHALL|MUST)\b", desc):
            msg = f"{spec_path}: Requirement '{req_name}' should use normative SHALL or MUST."
            (errors if strict else warnings).append(msg)

        for s_idx, sm in enumerate(scen_matches):
            scen_name = sm.group(1).strip()
            s_start = sm.end()
            s_end = scen_matches[s_idx + 1].start() if s_idx + 1 < len(scen_matches) else len(block)
            s_body = block[s_start:s_end]
            has_when = bool(re.search(r"\*\*(WHEN|GIVEN)\*\*", s_body))
            has_then = bool(re.search(r"\*\*THEN\*\*", s_body))
            if not (has_when and has_then):
                msg = f"{spec_path}: Scenario '{scen_name}' missing **WHEN**/**GIVEN** or **THEN** step."
                (errors if strict else warnings).append(msg)

    bad_3hash = re.findall(r"^### Scenario:", text, flags=re.M)
    if bad_3hash:
        errors.append(f"{spec_path}: Found '### Scenario:' (3 hashtags); OpenSpec requires '#### Scenario:' (4 hashtags).")

    return errors, warnings


def validate_openspec_root(project_root: Path, strict: bool = True) -> dict:
    openspec_dir = project_root / "openspec"
    errors = []
    warnings = []
    checked_files = []

    cfg = openspec_dir / "config.yaml"
    if not cfg.exists():
        errors.append(f"Missing {cfg}")
    else:
        checked_files.append(str(cfg))
        cfg_txt = cfg.read_text(encoding="utf-8")
        if "schema:" not in cfg_txt:
            errors.append(f"{cfg}: Missing 'schema:' declaration.")

    specs_dir = openspec_dir / "specs"
    if specs_dir.exists():
        for sp in sorted(specs_dir.glob("**/spec.md")):
            checked_files.append(str(sp))
            e, w = validate_spec_markdown(sp, is_new_capability=True, strict=strict)
            errors.extend(e)
            warnings.extend(w)

    changes_dir = openspec_dir / "changes"
    if changes_dir.exists():
        for ch_dir in sorted(p for p in changes_dir.iterdir() if p.is_dir() and p.name != "archive"):
            meta = ch_dir / ".openspec.yaml"
            prop = ch_dir / "proposal.md"
            tasks = ch_dir / "tasks.md"
            for req_file in [meta, prop, tasks]:
                if not req_file.exists():
                    errors.append(f"Change '{ch_dir.name}' missing required {req_file.name}")
                else:
                    checked_files.append(str(req_file))

            if tasks.exists():
                t_txt = tasks.read_text(encoding="utf-8")
                checkboxes = re.findall(r"^- \[[ xX]\] \d+\.\d+\s+.+$", t_txt, flags=re.M)
                if not checkboxes:
                    errors.append(f"{tasks}: Must contain numbered checkboxes '- [ ] X.Y ...'")

            ch_specs = list((ch_dir / "specs").glob("**/spec.md")) if (ch_dir / "specs").exists() else []
            skip_specs = meta.exists() and "skip_specs: true" in meta.read_text(encoding="utf-8")
            if not ch_specs and not skip_specs:
                errors.append(f"Change '{ch_dir.name}' has zero delta specs and skip_specs is not true.")
            for sp in ch_specs:
                checked_files.append(str(sp))
                e, w = validate_spec_markdown(sp, is_new_capability=True, strict=strict)
                errors.extend(e)
                warnings.extend(w)

    return {
        "project_root": str(project_root),
        "strict": strict,
        "valid": len(errors) == 0,
        "checked_file_count": len(checked_files),
        "errors": errors,
        "warnings": warnings,
    }


def main():
    ap = argparse.ArgumentParser(description="Validate an OpenSpec project directory.")
    ap.add_argument("project_root", nargs="?", default=".")
    ap.add_argument("--strict", action="store_true", default=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = validate_openspec_root(Path(args.project_root), strict=args.strict)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        status = "PASS" if res["valid"] else "FAIL"
        print(f"[OpenSpec Validator] {status} | root={res['project_root']} | files={res['checked_file_count']} | errors={len(res['errors'])} | warnings={len(res['warnings'])}")
        for err in res["errors"]:
            print(f"  ERROR: {err}")
        for warn in res["warnings"]:
            print(f"  WARN:  {warn}")
    sys.exit(0 if res["valid"] else 1)


if __name__ == "__main__":
    main()
