# Aura Audio gate record

## G11 • AMP-01 • 14 December 2026

**BLOCKED** pending physical evidence. The [P0 study](../hardware/AMP-01/README.md) is based on the [handoff](../hardware/AMP-01/HANDOFF.md), software specification rev 0.2 and TI reference data. No installed hardware, power switching, mixer changes, manufacturing files or listening tests. No change in G0–G10 status is asserted here.

| Gate | Status | Evidence and next action |
|---|---|---|
| A0 inventory | BLOCKED | Owner reports ample room in a custom enclosure. No photos available. [Inventory](../hardware/AMP-01/inventory.csv) needs both revisions, reset population, actual modes, PSU labels, grounding and harness evidence. |
| A1 characterization | BLOCKED | [Plan and capture format](../hardware/AMP-01/BENCH.md) ready. No traces or measured limits. Resolve A0 and obtain approval for qualified dummy-load work. |
| A2 architecture | BLOCKED | [Review and failure table](../hardware/AMP-01/DESIGN.md). The ideal reference J28 discharge to 0.3 VDD is 120.4 µs nominal. Confirm MR slew, retention on every cable removal, warning and rail margins, then review with owner. |
| A3 schematic and PCB | BLOCKED | Functional KiCad study and space reservations only. Select parts, establish dimensions, validate all interfaces and independently review after A2. |
| A4 firmware and simulation | BLOCKED | Offline checks below pass. Board firmware, real event capture, retained latches, deployment configuration and integration still need target hardware definitions. |
| A5 board bench | NOT RUN | Current-limited low-voltage dummy interfaces after design sign-off. |
| A6 EVM dummy loads | NOT RUN | Require A5 and owner approval. Both EVMs separately and together, differential measurements and documented guard. |
| A7 appliance | NOT RUN | Verify XR18, NXP, both EVMs and panel, including lost control and sources. Record subwoofer scope. |
| A8 release | NOT RUN | No speaker testing before A6/A7 pass and owner approval. Staged cycling, listening, soak, rollback and inspection outstanding. |

### Offline evidence only

Run `python hardware/AMP-01/tools/verify.py --arm --pdf` as described in the [build notes](../hardware/AMP-01/README.md). The [record](../hardware/AMP-01/output/checks/verification.txt) covers seven analysis tests, C++17 mock protocol and sequencing tests, Cortex-M33 object compilation, schematic ERC and exported net checks, and DRC on a copper-free envelope. KiCad also rejected all 24 deliberately misplaced tracks in a throwaway copy. P0 checks do not establish pop suppression, safe readings, verified pinouts or production firmware.
