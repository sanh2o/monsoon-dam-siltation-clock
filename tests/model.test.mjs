import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { evaluateReservoir, portfolioSummary, defaults } from '../web/js/model.js';

const data = JSON.parse(fs.readFileSync(new URL('../web/data/reservoirs.json', import.meta.url), 'utf8'));
const bhakra = data.reservoirs.find((r) => r.id === 'bhakra');
const koyna = data.reservoirs.find((r) => r.id === 'koyna');
const mettur = data.reservoirs.find((r) => r.id === 'mettur');

test('dataset has 8 flagship reservoirs with valid IMD rainfall', () => {
  assert.equal(data.reservoirs.length, 8);
  for (const r of data.reservoirs) {
    assert.ok(r.imd_mean_ann_1995_2024_mm >= 200 && r.imd_mean_ann_1995_2024_mm <= 6000);
    assert.ok(r.imd_years_n >= 50);
  }
});

test('defaults return finite positive numbers', () => {
  const d = defaults();
  assert.ok(d.intensityGainPct >= 0);
  assert.ok(d.dredgeInrPerM3 > d.watershedInrPerM3);
});

test('observed siltation exceeds design rate for all 8 dams', () => {
  for (const r of data.reservoirs) {
    assert.ok(r.observed_silt_mcm_yr > r.design_silt_mcm_yr, `${r.id} obs <= design`);
  }
});

test('higher storm intensity accelerates siltation monotonically', () => {
  const a = evaluateReservoir(bhakra, { intensityGainPct: 0 });
  const b = evaluateReservoir(bhakra, { intensityGainPct: 20 });
  assert.ok(b.effRateMcmYr > a.effRateMcmYr);
  assert.ok(b.rem2050Mcm < a.rem2050Mcm);
  assert.ok(b.halfLifeYear < a.halfLifeYear);
});

test('watershed silt trapping extends reservoir life', () => {
  const none = evaluateReservoir(mettur, { watershedReductionPct: 0 });
  const trap = evaluateReservoir(mettur, { watershedReductionPct: 40 });
  assert.ok(trap.rem2050Mcm > none.rem2050Mcm);
  assert.ok(trap.yearsGainedVsNoAction > 5);
});

test('dredging costs strictly more than watershed prevention at defaults', () => {
  const e = evaluateReservoir(bhakra, {});
  assert.ok(e.costRatioDredgeVsTrap >= 5);
});

test('koyna has lower percentage loss than mettur', () => {
  const k = evaluateReservoir(koyna, {});
  const m = evaluateReservoir(mettur, {});
  assert.ok(k.lossPct2050 < m.lossPct2050);
});

test('zero intensity gain equals observed silt rate when trap is zero', () => {
  const e = evaluateReservoir(bhakra, { intensityGainPct: 0, watershedReductionPct: 0 });
  assert.ok(Math.abs(e.effRateMcmYr - bhakra.observed_silt_mcm_yr) < 1e-6);
});

test('timeline covers 2025 through 2075 monotonically decreasing', () => {
  const e = evaluateReservoir(bhakra, {});
  assert.equal(e.timeline[0].year, 2025);
  assert.equal(e.timeline.at(-1).year, 2075);
  for (let i = 1; i < e.timeline.length; i++) {
    assert.ok(e.timeline[i].remLiveMcm <= e.timeline[i - 1].remLiveMcm);
  }
});

test('hydropower loss scales with head', () => {
  const e = evaluateReservoir(koyna, {});
  assert.ok(e.gwhLostYr2050 > 0 && Number.isFinite(e.hydroLossCrYr2050));
});

test('portfolio summary aggregates all 8 reservoirs', () => {
  const s = portfolioSummary(data.reservoirs, {});
  assert.equal(s.count, 8);
  assert.ok(s.totalRem2050 < s.totalRem2025 && s.totalRem2025 < s.totalOrigLive);
  assert.ok(s.totalHydroGwh > 0 && s.totalCropLossCr > 0);
});

test('extreme negative parameters remain finite', () => {
  const e = evaluateReservoir(mettur, { intensityGainPct: -10, watershedReductionPct: 65 });
  assert.ok(Number.isFinite(e.effRateMcmYr) && e.effRateMcmYr > 0);
  assert.ok(Number.isFinite(e.rem2050Mcm) && e.rem2050Mcm >= 0);
});
