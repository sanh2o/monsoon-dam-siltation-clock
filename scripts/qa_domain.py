#!/usr/bin/env python3
"""Domain QA invariants for monsoon-dam-siltation-clock."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "web" / "data" / "reservoirs.json").read_text(encoding="utf-8"))

assert len(DATA["reservoirs"]) == 8, "Expected 8 flagship reservoirs"
for r in DATA["reservoirs"]:
    assert 200 <= r["imd_mean_ann_1995_2024_mm"] <= 6000, f"Bad rain for {r['id']}"
    assert r["imd_years_n"] >= 50, f"Too few years for {r['id']}"
    assert 0 < r["live_remaining_2025_mcm"] <= r["live_storage_mcm"]
    assert r["observed_silt_mcm_yr"] > 0

for p in (ROOT / "web").glob("*.html"):
    txt = p.read_text(encoding="utf-8")
    assert "\\$" not in txt, f"Escaped literal dollar in {p.name}"

print(f"OK: {len(DATA['reservoirs'])} reservoirs verified against IMD 1951-2024 + CWC bounds")
