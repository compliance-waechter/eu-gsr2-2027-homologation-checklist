#!/usr/bin/env python3
"""Filter EU GSR II 2027 (C(2026) 9194 final) homologation transition dataset.

Zero third-party dependencies (Python 3 standard library only).

Legal notice:
    Commission Delegated Regulation C(2026) 9194 final (amending Annexes I and II
    of GSR (EU) 2019/2144) was adopted on 16 December 2026 and remains subject to
    European Parliament and Council scrutiny and Official Journal publication.
    Planned application date is 1 March 2027. Final obligations follow the
    published Official Journal text.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional

DEFAULT_DATA_CSV = Path(__file__).resolve().parents[1] / "data" / "gsr2_2027_regulations.csv"


def _parse_tri_bool(value: str) -> Optional[bool]:
    v = value.strip().lower()
    if v == "true":
        return True
    if v == "false":
        return False
    return None


def load_dataset_csv(path: Path = DEFAULT_DATA_CSV) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            categories = [c.strip().upper() for c in row["vehicle_categories"].split(";") if c.strip()]
            rows.append(
                {
                    "reg_id": row["reg_id"].strip(),
                    "jurisdiction": row["jurisdiction"].strip().upper(),
                    "change_type": row["change_type"].strip(),
                    "topic": row["topic"].strip(),
                    "vehicle_categories": categories,
                    "new_approval_date": row["new_approval_date"].strip(),
                    "registration_grace_2027_09_01": _parse_tri_bool(row["registration_grace_2027_09_01"]),
                    "small_series_2028_01_01": _parse_tri_bool(row["small_series_2028_01_01"]),
                    "small_series_grace_date": row["small_series_grace_date"].strip() or None,
                    "powertrain_scope": row["powertrain_scope"].strip(),
                    "eu_equivalent_or_choice": row["eu_equivalent_or_choice"].strip() or None,
                    "china_parallel_ref": row["china_parallel_ref"].strip() or None,
                    "engineering_notes": row["engineering_notes"].strip(),
                }
            )
    return rows


def filter_regulations(
    rows: List[Dict[str, object]],
    category: str = "ALL",
    before_date: Optional[str] = None,
    grace_2027_09: str = "any",
    small_series: str = "any",
    powertrain: str = "all",
    include_china: bool = False,
    change_type: str = "all",
) -> List[Dict[str, object]]:
    cat_upper = category.strip().upper()
    out: List[Dict[str, object]] = []

    for r in rows:
        if not include_china and r["jurisdiction"] == "CN":
            continue
        if change_type != "all" and r["change_type"] != change_type:
            continue
        if cat_upper != "ALL" and cat_upper not in r["vehicle_categories"]:
            continue
        if before_date and str(r["new_approval_date"]) > before_date:
            continue
        if grace_2027_09 == "yes" and r["registration_grace_2027_09_01"] is not True:
            continue
        if grace_2027_09 == "no" and r["registration_grace_2027_09_01"] is not False:
            continue
        if small_series == "yes" and r["small_series_2028_01_01"] is not True:
            continue
        if small_series == "no" and r["small_series_2028_01_01"] is not False:
            continue
        if powertrain == "ice" and r["powertrain_scope"] == "ev_hev":
            continue
        out.append(r)

    return out


def collect_warnings(matched: List[Dict[str, object]], small_series: str) -> List[str]:
    warnings: List[str] = []
    ids = {str(r["reg_id"]) for r in matched}
    if "UN R167.01" in ids:
        warnings.append(
            "UN R167.01 (heavy-duty direct vision) is NOT on the 1 Sep 2027 registration grace list "
            "and NOT in the 13-regulation small-series buffer. Plan approvals and registrations separately."
        )
    if small_series == "yes" or any(r["small_series_2028_01_01"] is True for r in matched):
        warnings.append(
            "Small-series buffer (1 Jan 2028; older approvals valid to 1 Sep 2028) applies ONLY to "
            "13 listed Regulations (R10, R12, R13, R13-H, R17, R26, R39, R48, R94, R95, R100, R125, R145), "
            "not to all 23 upgraded UN Regulations."
        )
    if "UN R185" in ids:
        warnings.append(
            "For automated driving systems (ADS), manufacturers have a regulatory choice between "
            "UN R185 and Commission Implementing Regulation (EU) 2022/1426."
        )
    return warnings


def _fmt_bool(val: Optional[bool]) -> str:
    if val is True:
        return "Yes"
    if val is False:
        return "No"
    return "N/A"


def render_markdown(
    matched: List[Dict[str, object]],
    filters_desc: str,
    small_series: str,
) -> str:
    warnings = collect_warnings(matched, small_series)
    eu_count = sum(1 for r in matched if r["jurisdiction"] == "EU")
    cn_count = sum(1 for r in matched if r["jurisdiction"] == "CN")

    lines: List[str] = [
        "# EU GSR II 2027 Homologation Transition Checklist",
        "",
        "- **Legal basis:** Commission Delegated Regulation `C(2026) 9194 final` amending Annexes I & II of GSR `(EU) 2019/2144` (adopted 16 Dec 2026; subject to EP/Council scrutiny and OJ publication; planned application 1 Mar 2027).",
        f"- **Active filters:** {filters_desc}",
        f"- **Matched items:** {len(matched)} total ({eu_count} EU, {cn_count} China parallel)",
        "",
    ]

    if warnings:
        lines.append("## Program Traps & Warnings")
        lines.append("")
        for w in warnings:
            lines.append(f"- {w}")
        lines.append("")

    lines.extend(
        [
            "## Filtered Regulatory Checklist",
            "",
            "| Reg ID | Jur | Type | Topic | New Approval Date | 2027-09-01 Grace | Small Series (13-Reg) | Notes / Parallel Ref |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )

    for r in matched:
        extra = r["engineering_notes"]
        if r["eu_equivalent_or_choice"]:
            extra = f"{r['eu_equivalent_or_choice']}. {extra}"
        lines.append(
            f"| [ ] {r['reg_id']} | {r['jurisdiction']} | {r['change_type']} | {r['topic']} | "
            f"{r['new_approval_date']} | {_fmt_bool(r['registration_grace_2027_09_01'])} | "
            f"{_fmt_bool(r['small_series_2028_01_01'])} | {extra} |"
        )
    lines.append("")
    return "\n".join(lines)


def render_csv(matched: List[Dict[str, object]]) -> str:
    buf = io.StringIO()
    fields = [
        "reg_id",
        "jurisdiction",
        "change_type",
        "topic",
        "vehicle_categories",
        "new_approval_date",
        "registration_grace_2027_09_01",
        "small_series_2028_01_01",
        "small_series_grace_date",
        "powertrain_scope",
        "eu_equivalent_or_choice",
        "china_parallel_ref",
        "engineering_notes",
    ]
    writer = csv.DictWriter(buf, fieldnames=fields)
    writer.writeheader()
    for r in matched:
        row_out = dict(r)
        row_out["vehicle_categories"] = ";".join(r["vehicle_categories"])
        for bcol in ("registration_grace_2027_09_01", "small_series_2028_01_01"):
            val = r[bcol]
            row_out[bcol] = "true" if val is True else ("false" if val is False else "na")
        row_out["small_series_grace_date"] = r["small_series_grace_date"] or ""
        row_out["eu_equivalent_or_choice"] = r["eu_equivalent_or_choice"] or ""
        row_out["china_parallel_ref"] = r["china_parallel_ref"] or ""
        writer.writerow(row_out)
    return buf.getvalue()


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Filter EU GSR II 2027 (C(2026) 9194 final) homologation requirements by vehicle category, dates, grace list, and small-series buffer."
    )
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_CSV, help="Path to regulations CSV dataset.")
    parser.add_argument(
        "--category",
        default="ALL",
        help="Vehicle category filter: M1, N1, M2, M3, N2, N3, O1, O2, O3, O4, or ALL (default: ALL).",
    )
    parser.add_argument("--before", help="Include items with new_approval_date <= YYYY-MM-DD.")
    parser.add_argument(
        "--grace-2027-09",
        choices=["yes", "no", "any"],
        default="any",
        help="Filter by 1 Sep 2027 registration grace eligibility for listed older approvals.",
    )
    parser.add_argument(
        "--small-series",
        choices=["yes", "no", "any"],
        default="any",
        help="Filter by the 13-regulation small-series buffer (1 Jan 2028 / older approvals to 1 Sep 2028).",
    )
    parser.add_argument(
        "--powertrain",
        choices=["all", "ev", "ice"],
        default="all",
        help="Powertrain scope filter (ice excludes EV/HEV-only items such as R100.05 and GB 38031-2025).",
    )
    parser.add_argument(
        "--include-china",
        action="store_true",
        help="Include EU-China parallel standards (GB 38031-2025, GB 47955-2026, GB 44721-2026, Plan 20253094-Q-339).",
    )
    parser.add_argument(
        "--change-type",
        choices=["all", "new_un_reg", "upgraded_series", "china_parallel"],
        default="all",
        help="Filter by regulatory change type.",
    )
    parser.add_argument(
        "--format",
        choices=["md", "csv", "json"],
        default="md",
        help="Output format (default: md).",
    )
    parser.add_argument("--output", type=Path, help="Optional output file path (prints to stdout if omitted).")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    rows = load_dataset_csv(args.data)
    matched = filter_regulations(
        rows,
        category=args.category,
        before_date=args.before,
        grace_2027_09=args.grace_2027_09,
        small_series=args.small_series,
        powertrain=args.powertrain,
        include_china=args.include_china,
        change_type=args.change_type,
    )

    filters_desc = (
        f"category={args.category.upper()}, powertrain={args.powertrain}, "
        f"before={args.before or 'any'}, grace_2027_09={args.grace_2027_09}, "
        f"small_series={args.small_series}, include_china={args.include_china}"
    )

    if args.format == "md":
        output_text = render_markdown(matched, filters_desc, args.small_series)
    elif args.format == "csv":
        output_text = render_csv(matched)
    else:
        output_text = json.dumps(matched, indent=2) + "\n"

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output_text, encoding="utf-8")
        print(f"Wrote {len(matched)} matching items to {args.output}")
    else:
        sys.stdout.write(output_text)

    return 0


if __name__ == "__main__":
    sys.exit(main())
