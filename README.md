# Monsoon Dam Siltation Clock · India

Interactive calculation study pairing **74 years of IMD 0.25° gridded daily rainfall (1951–2024)** with **CWC reservoir sedimentation benchmarks** across eight flagship Indian dams: Bhakra, Hirakud, Tungabhadra, Nagarjuna Sagar, Koyna, Mettur, Ukai, and Tehri.

**Live app:** https://sanh2o.github.io/monsoon-dam-siltation-clock/

## Key Findings
- **Observed vs. design siltation:** All eight dams silt faster than their original design rates (1.22× at Bhakra to **1.96× at Ukai**).
- **Extreme-rain trend:** IMD heavy-rain days (≥64.5 mm/day) rose **+50.5%** in the Tungabhadra catchment (1995–2024 vs. 1951–1980).
- **Forest buffer:** Koyna receives 2,245 mm/yr of monsoon rain and 8.37 heavy-rain days/yr yet lost only **3.6%** of gross capacity thanks to dense Western Ghats forest cover.
- **Remediation economics:** Catchment check-dams and reforestation (₹40–₹90/m³ prevented) beat mechanical dredging (₹350–₹600/m³) by **~7×**.

## Run Locally
```bash
node --test tests/model.test.mjs
node scripts/results.mjs
python3 scripts/qa_domain.py
```

## License
MIT (see `LICENSE`).
