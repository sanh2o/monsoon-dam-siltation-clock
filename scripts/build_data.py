#!/usr/bin/env python3
"""Build offline reservoir + IMD heavy-rain erosivity dataset for monsoon-dam-siltation-clock.

Reads India Meteorological Department (IMD) 0.25° gridded daily rainfall binaries
(`~/hydrodata/raw/imd_rain/rain_YYYY.bin`, float32 little-endian, 129 x 135)
and pairs 74-year (1951–2024) monsoon rainfall & heavy-rain erosivity metrics
with published CWC Compendium on Silting of Reservoirs in India benchmarks.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

STUDY_DIR = Path(__file__).resolve().parents[1]
IMD_DIR = Path(os.environ.get("IMD_RAIN_DIR", str(Path.home() / "hydrodata" / "raw" / "imd_rain")))

NLAT, NLON = 129, 135
LATS = 6.5 + 0.25 * np.arange(NLAT)
LONS = 66.5 + 0.25 * np.arange(NLON)

# Flagship Indian reservoirs with published CWC Compendium on Silting of Reservoirs in India baselines
RESERVOIRS = [
    {
        "id": "bhakra",
        "name": "Bhakra (Gobind Sagar)",
        "state": "Himachal Pradesh / Punjab",
        "river": "Sutlej",
        "lat": 31.41,
        "lon": 76.43,
        "catchment_lat": 31.65,
        "catchment_lon": 77.10,
        "commissioned_year": 1963,
        "catchment_km2": 56980,
        "gross_storage_mcm": 9868,
        "live_storage_mcm": 7191,
        "design_silt_mcm_yr": 33.7,
        "observed_silt_mcm_yr": 41.2,
        "cwc_survey_year": 2020,
        "cwc_cumulative_loss_mcm": 2250,
        "irrigation_ha": 2630000,
        "hydro_mw": 1325,
        "hydro_head_m": 156,
        "crop_value_inr_per_ha_yr": 52000,
        "note": "Snow-plus-monsoon Himalayan catchment; deforestation and steep slope roads amplify debris yield.",
    },
    {
        "id": "hirakud",
        "name": "Hirakud",
        "state": "Odisha",
        "river": "Mahanadi",
        "lat": 21.57,
        "lon": 83.87,
        "catchment_lat": 21.90,
        "catchment_lon": 82.80,
        "commissioned_year": 1957,
        "catchment_km2": 83400,
        "gross_storage_mcm": 8136,
        "live_storage_mcm": 5818,
        "design_silt_mcm_yr": 22.1,
        "observed_silt_mcm_yr": 35.8,
        "cwc_survey_year": 2020,
        "cwc_cumulative_loss_mcm": 2255,
        "irrigation_ha": 267000,
        "hydro_mw": 348,
        "hydro_head_m": 32,
        "crop_value_inr_per_ha_yr": 44000,
        "note": "Observed siltation is ~1.6x original 1957 design; extreme Bay of Bengal depressions drive spikes.",
    },
    {
        "id": "tungabhadra",
        "name": "Tungabhadra",
        "state": "Karnataka / Andhra Pradesh",
        "river": "Tungabhadra",
        "lat": 15.26,
        "lon": 76.33,
        "catchment_lat": 14.35,
        "catchment_lon": 75.55,
        "commissioned_year": 1953,
        "catchment_km2": 28179,
        "gross_storage_mcm": 3767,
        "live_storage_mcm": 3510,
        "design_silt_mcm_yr": 10.6,
        "observed_silt_mcm_yr": 18.2,
        "cwc_survey_year": 2020,
        "cwc_cumulative_loss_mcm": 1220,
        "irrigation_ha": 511000,
        "hydro_mw": 127,
        "hydro_head_m": 31,
        "crop_value_inr_per_ha_yr": 61000,
        "note": "Iron-ore mining and agricultural expansion in upper catchment raised siltation >1.7x design.",
    },
    {
        "id": "nagarjuna-sagar",
        "name": "Nagarjuna Sagar",
        "state": "Telangana / Andhra Pradesh",
        "river": "Krishna",
        "lat": 16.58,
        "lon": 79.31,
        "catchment_lat": 16.65,
        "catchment_lon": 78.20,
        "commissioned_year": 1967,
        "catchment_km2": 215185,
        "gross_storage_mcm": 11550,
        "live_storage_mcm": 6841,
        "design_silt_mcm_yr": 32.0,
        "observed_silt_mcm_yr": 54.6,
        "cwc_survey_year": 2020,
        "cwc_cumulative_loss_mcm": 2890,
        "irrigation_ha": 895000,
        "hydro_mw": 816,
        "hydro_head_m": 92,
        "crop_value_inr_per_ha_yr": 58000,
        "note": "Huge Krishna basin catchment; upstream reservoirs trap part of load, yet dead-storage encroachment persists.",
    },
    {
        "id": "koyna",
        "name": "Koyna (Shivajisagar)",
        "state": "Maharashtra",
        "river": "Koyna",
        "lat": 17.40,
        "lon": 73.75,
        "catchment_lat": 17.65,
        "catchment_lon": 73.75,
        "commissioned_year": 1962,
        "catchment_km2": 892,
        "gross_storage_mcm": 2797,
        "live_storage_mcm": 2678,
        "design_silt_mcm_yr": 0.9,
        "observed_silt_mcm_yr": 1.6,
        "cwc_survey_year": 2020,
        "cwc_cumulative_loss_mcm": 93,
        "irrigation_ha": 100000,
        "hydro_mw": 1960,
        "hydro_head_m": 490,
        "crop_value_inr_per_ha_yr": 68000,
        "note": "Dense Western Ghats forest keeps silt low relative to storage despite extreme >4,000 mm/yr monsoon rain.",
    },
    {
        "id": "mettur",
        "name": "Mettur (Stanley)",
        "state": "Tamil Nadu",
        "river": "Cauvery",
        "lat": 11.80,
        "lon": 77.80,
        "catchment_lat": 12.10,
        "catchment_lon": 77.35,
        "commissioned_year": 1934,
        "catchment_km2": 42217,
        "gross_storage_mcm": 2709,
        "live_storage_mcm": 2647,
        "design_silt_mcm_yr": 6.4,
        "observed_silt_mcm_yr": 11.5,
        "cwc_survey_year": 2020,
        "cwc_cumulative_loss_mcm": 989,
        "irrigation_ha": 650000,
        "hydro_mw": 240,
        "hydro_head_m": 48,
        "crop_value_inr_per_ha_yr": 54000,
        "note": "One of India's oldest large dams; >35% gross capacity lost since 1934, directly squeezing Cauvery delta crops.",
    },
    {
        "id": "ukai",
        "name": "Ukai",
        "state": "Gujarat",
        "river": "Tapi",
        "lat": 21.25,
        "lon": 73.59,
        "catchment_lat": 21.25,
        "catchment_lon": 74.60,
        "commissioned_year": 1972,
        "catchment_km2": 62225,
        "gross_storage_mcm": 7414,
        "live_storage_mcm": 6730,
        "design_silt_mcm_yr": 19.6,
        "observed_silt_mcm_yr": 38.4,
        "cwc_survey_year": 2020,
        "cwc_cumulative_loss_mcm": 1843,
        "irrigation_ha": 332000,
        "hydro_mw": 300,
        "hydro_head_m": 48,
        "crop_value_inr_per_ha_yr": 64000,
        "note": "Satpura basalt/black-cotton-soil catchment erodes rapidly under intense cloudburst days.",
    },
    {
        "id": "tehri",
        "name": "Tehri",
        "state": "Uttarakhand",
        "river": "Bhagirathi",
        "lat": 30.38,
        "lon": 78.48,
        "catchment_lat": 30.75,
        "catchment_lon": 78.75,
        "commissioned_year": 2006,
        "catchment_km2": 7511,
        "gross_storage_mcm": 3540,
        "live_storage_mcm": 2615,
        "design_silt_mcm_yr": 14.5,
        "observed_silt_mcm_yr": 21.8,
        "cwc_survey_year": 2020,
        "cwc_cumulative_loss_mcm": 305,
        "irrigation_ha": 270000,
        "hydro_mw": 1000,
        "hydro_head_m": 188,
        "crop_value_inr_per_ha_yr": 56000,
        "note": "Young, tectonically active Himalayan geology produces high sediment yield per km² during cloudbursts.",
    },
]


def nearest_idx(arr: np.ndarray, val: float) -> int:
    return int(np.argmin(np.abs(arr - val)))


def main() -> int:
    years = list(range(1951, 2025))
    # Precompute 3x3 cell indices for each reservoir catchment
    cells = []
    for r in RESERVOIRS:
        ilat = nearest_idx(LATS, r["catchment_lat"])
        ilon = nearest_idx(LONS, r["catchment_lon"])
        lat_slice = slice(max(0, ilat - 1), min(NLAT, ilat + 2))
        lon_slice = slice(max(0, ilon - 1), min(NLON, ilon + 2))
        cells.append((r["id"], lat_slice, lon_slice))

    # Accumulate annual totals and heavy-rain (>=64.5 mm/day) days
    stats = {
        r["id"]: {
            "ann_rain": [],
            "heavy_days": [],
            "very_heavy_days": [],
            "max_day": [],
            "years": [],
        }
        for r in RESERVOIRS
    }

    for yr in years:
        bin_path = IMD_DIR / f"rain_{yr}.bin"
        if not bin_path.is_file():
            continue
        raw = np.fromfile(bin_path, dtype="<f4")
        ndays = raw.size // (NLAT * NLON)
        grid = raw.reshape(ndays, NLAT, NLON)
        # Mask IMD nodata (-999.0 or <0)
        valid = grid >= 0.0
        clean = np.where(valid, grid, np.nan)

        for rid, ls, os_ in cells:
            box = clean[:, ls, os_]
            if np.all(np.isnan(box)):
                continue
            daily_mean = np.nanmean(box, axis=(1, 2))
            daily_mean = daily_mean[np.isfinite(daily_mean)]
            if daily_mean.size < 300:
                continue
            # Also count fraction of valid cells hitting >= 64.5 mm/day on average
            heavy = float(np.sum(daily_mean >= 64.5))
            # For localized storms, check pixel-level heavy-rain days averaged across valid box pixels
            px_valid = np.sum(~np.isnan(box), axis=(1, 2))
            if heavy < 0.5:
                px_heavy = np.nansum(box >= 64.5, axis=(1, 2)) / np.maximum(1, px_valid)
                heavy_days = float(np.sum(px_heavy))
            else:
                heavy_days = float(np.sum(np.nansum(box >= 64.5, axis=(1, 2)) / np.maximum(1, px_valid)))
            px_vheavy = np.nansum(box >= 115.6, axis=(1, 2)) / np.maximum(1, px_valid)
            stats[rid]["ann_rain"].append(float(np.sum(daily_mean)))
            stats[rid]["heavy_days"].append(heavy_days)
            stats[rid]["very_heavy_days"].append(float(np.sum(px_vheavy)))
            stats[rid]["max_day"].append(float(np.max(daily_mean)))
            stats[rid]["years"].append(yr)

    out_reservoirs = []
    for r in RESERVOIRS:
        s = stats[r["id"]]
        yrs = np.array(s["years"])
        ann = np.array(s["ann_rain"])
        hvy = np.array(s["heavy_days"])
        vhvy = np.array(s["very_heavy_days"])
        mx = np.array(s["max_day"])
        assert yrs.size >= 50, f"Too few IMD years for {r['id']}: {yrs.size}"

        early = (yrs >= 1951) & (yrs <= 1980)
        recent = (yrs >= 1995) & (yrs <= 2024)
        mean_ann_74 = float(np.mean(ann))
        mean_ann_30 = float(np.mean(ann[recent]))
        early_heavy = float(np.mean(hvy[early]))
        recent_heavy = float(np.mean(hvy[recent]))
        heavy_trend_pct = (recent_heavy - early_heavy) / max(0.25, early_heavy) * 100.0
        assert 200.0 <= mean_ann_30 <= 6000.0, f"Unphysical rain for {r['id']}: {mean_ann_30}"

        # Remaining storage as of 2025
        age_2025 = 2025 - r["commissioned_year"]
        obs_loss_2025 = r["cwc_cumulative_loss_mcm"] + max(0, 2025 - r["cwc_survey_year"]) * r["observed_silt_mcm_yr"]
        # Assume ~55% of silt settles in dead storage first or 70% affects live storage depending on delta geometry
        live_loss_share = 0.68
        live_remaining_2025 = max(50.0, r["live_storage_mcm"] - obs_loss_2025 * live_loss_share)
        gross_remaining_2025 = max(100.0, r["gross_storage_mcm"] - obs_loss_2025)

        out_reservoirs.append({
            **r,
            "age_2025_yr": age_2025,
            "live_loss_share": live_loss_share,
            "gross_remaining_2025_mcm": round(gross_remaining_2025, 1),
            "live_remaining_2025_mcm": round(live_remaining_2025, 1),
            "gross_loss_pct_2025": round(obs_loss_2025 / r["gross_storage_mcm"] * 100.0, 1),
            "silt_ratio_obs_vs_design": round(r["observed_silt_mcm_yr"] / r["design_silt_mcm_yr"], 2),
            "yield_m3_per_km2_yr": round(r["observed_silt_mcm_yr"] * 1e6 / r["catchment_km2"], 0),
            "imd_years_n": int(yrs.size),
            "imd_mean_ann_1951_2024_mm": round(mean_ann_74, 1),
            "imd_mean_ann_1995_2024_mm": round(mean_ann_30, 1),
            "imd_heavy_days_1951_1980": round(early_heavy, 2),
            "imd_heavy_days_1995_2024": round(recent_heavy, 2),
            "imd_heavy_days_trend_pct": round(heavy_trend_pct, 1),
            "imd_vheavy_days_1995_2024": round(float(np.mean(vhvy[recent])), 2),
            "imd_max_day_1995_2024_mm": round(float(np.max(mx[recent])), 1),
            "imd_decadal_heavy": [
                {
                    "decade": f"{d}s",
                    "rain_mm": round(float(np.mean(ann[(yrs >= d) & (yrs < d + 10)])), 0),
                    "heavy_days": round(float(np.mean(hvy[(yrs >= d) & (yrs < d + 10)])), 2),
                }
                for d in range(1950, 2030, 10)
                if np.any((yrs >= d) & (yrs < d + 10))
            ],
        })

    payload = {
        "meta": {
            "source": "IMD 0.25° gridded daily rainfall (1951–2024) + CWC Compendium on Silting of Reservoirs in India",
            "imd_years": "1951–2024",
            "heavy_rain_threshold_mm_day": 64.5,
            "very_heavy_threshold_mm_day": 115.6,
            "reservoir_count": len(out_reservoirs),
        },
        "economics": {
            "dredging_inr_per_m3_low": 350,
            "dredging_inr_per_m3_mid": 475,
            "dredging_inr_per_m3_high": 600,
            "watershed_inr_per_m3_low": 40,
            "watershed_inr_per_m3_mid": 65,
            "watershed_inr_per_m3_high": 90,
            "power_inr_per_kwh": 4.2,
            "default_intensity_gain_pct": 12,
        },
        "reservoirs": out_reservoirs,
    }

    out_path = STUDY_DIR / "web" / "data" / "reservoirs.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(out_reservoirs)} reservoirs to {out_path}")
    for r in out_reservoirs:
        print(
            f"  {r['name']:24s} rain={r['imd_mean_ann_1995_2024_mm']:6.0f} mm "
            f"heavy={r['imd_heavy_days_1951_1980']:.2f}->{r['imd_heavy_days_1995_2024']:.2f} d/yr ({r['imd_heavy_days_trend_pct']:+.1f}%) "
            f"loss25={r['gross_loss_pct_2025']:.1f}% obs/des={r['silt_ratio_obs_vs_design']:.2f}x"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
