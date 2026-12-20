# EU GSR II 2027 Homologation Transition Dataset & Checklist CLI

A machine-readable CSV/JSON dataset and zero-dependency Python 3 filter CLI for automotive type-approval and homologation engineers planning vehicle transitions under **Commission Delegated Regulation `C(2026) 9194 final`**, amending Annexes I and II of General Safety Regulation **`(EU) 2019/2144`**.

> **Legal status notice:** Commission Delegated Regulation `C(2026) 9194 final` was adopted on **16 December 2026**. It remains subject to European Parliament and Council scrutiny and Official Journal (OJ) publication (entry into force 20 days after publication). Planned application date is **1 March 2027**. Final legal obligations follow the published Official Journal text.

## The Three Dates and Two Common Program Traps

Homologation teams building reverse-schedules for 2027 and 2028 need to separate three distinct cutoffs:

| Date | Legal Effect | Scope |
| --- | --- | --- |
| **1 March 2027** | Planned application to new type-approval applications | All 9 new UN Regulations and 23 upgraded UN Regulation series in `C(2026) 9194 final`; unaffected existing approvals stay valid |
| **1 September 2027** | End of registration grace for listed older approvals granted before 1 March 2027 | Listed older approvals only. **UN R167 (heavy-duty direct vision) is NOT on this grace list** |
| **1 January 2028** | Small-series transition date (older small-series approvals valid to **1 September 2028**) | **13 listed Regulations only**: R10, R12, R13, R13-H, R17, R26, R39, R48, R94, R95, R100, R125, R145 |

Two traps repeatedly cause missed SOP or registration stops:

1. **Assuming UN R167 gets the 1 September 2027 grace period**: It does not. M2, M3, N2, and N3 programs must schedule UN R167.01 direct-vision work separately.
2. **Assuming the small-series buffer covers all 23 upgraded UN Regulations**: It covers only the 13 listed regulations above. Upgrades such as UN R171.01 (DCAS), UN R131.02 (heavy-duty AEBS with pedestrian collision avoidance), and UN R167.01 do not get the 1 January 2028 small-series delay.

## Scope Covered in the Dataset

- **9 new UN Regulations**:
  - `UN R164` (studded tyres, when marked with the studded-tyre snow grip symbol)
  - `UN R170` (child restraint systems in M2/M3 buses and coaches, if fitted)
  - `UN R172` (retreaded tyres, snow performance)
  - `UN R173` (safety-belt installation, split out of UN R16)
  - `UN R174` (safety-belt reminders, split out of UN R16)
  - `UN R178` (ELKS, equivalent to `(EU) 2021/646`)
  - `UN R182` (DDAW, equivalent to `(EU) 2021/1341`)
  - `UN R183` (ADDW, equivalent to `(EU) 2023/2590`)
  - `UN R185` (ADS, manufacturer choice between `UN R185` or `(EU) 2022/1426`)
- **All 13 small-series buffered upgrades** (`R10.07`, `R12`, `R13.15`, `R13-H.02`, `R17`, `R26`, `R39`, `R48.09`, `R94.05`, `R95.06`, `R100.05`, `R125`, `R145`) plus key non-small-series upgrades (`R131.02`, `R167.01`, `R171.01`).
- **EU-China parallel watch items** (optional via `--include-china`):
  - `GB 38031-2025` (EV traction battery thermal propagation, in force since 1 July 2026)
  - `GB 47955-2026` (combined driver assistance, applies from 1 January 2027)
  - `GB 44721-2026` (L3/L4 automated driving systems, applies from 1 July 2027)
  - `Plan 20253094-Q-339` (heavy-duty AEBS, in approval, planned 1 January 2028)

## What Is Included

- `data/gsr2_2027_regulations.csv` and `data/gsr2_2027_regulations.json`: Machine-readable regulatory dataset (kept in sync and verified by unit tests).
- `scripts/gsr2_filter.py`: Pure Python 3 standard-library CLI to filter by vehicle category (`M1`, `N1`, `M2`, `M3`, `N2`, `N3`, `O1`-`O4`), cutoff date, 1 September 2027 grace eligibility, 13-regulation small-series buffer, powertrain scope, and China parallel standards.
- `examples/m1_ev_checklist.md`: Generated checklist for an M1 EV program targeting EU and China.
- `tests/test_gsr2_filter.py`: Unit tests checking CSV/JSON parity, the 9 new UN Regulations, the exact 13 small-series regulations, the UN R167.01 grace exclusion, and CLI exports.

## Quickstart

### 1. Export an M1 EV Transition Checklist (EU + China Parallel Items)

```bash
python3 scripts/gsr2_filter.py \
  --category M1 \
  --powertrain ev \
  --include-china \
  --format md \
  --output examples/m1_ev_checklist.md
```

Observed output:

```text
Wrote 24 matching items to examples/m1_ev_checklist.md
```

### 2. Isolate Heavy-Duty Items Excluded from the 1 September 2027 Grace List

```bash
python3 scripts/gsr2_filter.py --category N3 --grace-2027-09 no --format md
```

Observed output:

```text
# EU GSR II 2027 Homologation Transition Checklist

- **Legal basis:** Commission Delegated Regulation `C(2026) 9194 final` amending Annexes I & II of GSR `(EU) 2019/2144` (adopted 16 Dec 2026; subject to EP/Council scrutiny and OJ publication; planned application 1 Mar 2027).
- **Active filters:** category=N3, powertrain=all, before=any, grace_2027_09=no, small_series=any, include_china=False
- **Matched items:** 1 total (1 EU, 0 China parallel)

## Program Traps & Warnings

- UN R167.01 (heavy-duty direct vision) is NOT on the 1 Sep 2027 registration grace list and NOT in the 13-regulation small-series buffer. Plan approvals and registrations separately.
```

### 3. List Only the 13 Small-Series Buffered Regulations as CSV

```bash
python3 scripts/gsr2_filter.py --small-series yes --format csv
```

### 4. Run Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

## Related Tools & Resources

- EU-China automotive homologation and compliance engineering: [Compliance-Wächter GmbH](https://compliance-waechter.com/)
- European vehicle market-access overview: [Compliance-Wächter Compass](https://compass-iaa.netlify.app/en/compass/)
- Companion open-source QA toolkit for European road-test video anonymization: [road-test-video-gdpr-qa](https://github.com/compliance-waechter/road-test-video-gdpr-qa)

## License

MIT License. Copyright (c) 2026 Compliance-Wächter GmbH.
