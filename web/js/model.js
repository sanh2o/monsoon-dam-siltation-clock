// Pure ES module: Monsoon Dam Siltation Clock (no DOM dependencies)

export function defaults() {
  return {
    intensityGainPct: 12,      // % increase in heavy-rain erosivity by 2050
    erosivityExponent: 1.5,    // USLE/R-factor nonlinear sediment response to storm intensity
    watershedReductionPct: 0,  // % siltation avoided via check-dams / reforestation (0-65%)
    dredgeInrPerM3: 475,       // mechanical dredging unit cost (INR/m³)
    watershedInrPerM3: 65,     // check-dam + afforestation unit cost per m³ prevented
    powerInrPerKwh: 4.2,       // hydro replacement tariff (INR/kWh)
    horizonYear: 2075,
  };
}

const g = 9.81;

export function evaluateReservoir(res, rawParams = {}) {
  const d = defaults();
  const intensityGainPct = rawParams.intensityGainPct !== undefined ? +rawParams.intensityGainPct : d.intensityGainPct;
  const erosivityExponent = rawParams.erosivityExponent !== undefined ? +rawParams.erosivityExponent : d.erosivityExponent;
  const watershedReductionPct = rawParams.watershedReductionPct !== undefined ? +rawParams.watershedReductionPct : d.watershedReductionPct;
  const dredgeInrPerM3 = rawParams.dredgeInrPerM3 !== undefined ? +rawParams.dredgeInrPerM3 : d.dredgeInrPerM3;
  const watershedInrPerM3 = rawParams.watershedInrPerM3 !== undefined ? +rawParams.watershedInrPerM3 : d.watershedInrPerM3;
  const powerInrPerKwh = rawParams.powerInrPerKwh !== undefined ? +rawParams.powerInrPerKwh : d.powerInrPerKwh;
  const horizonYear = rawParams.horizonYear !== undefined ? +rawParams.horizonYear : d.horizonYear;

  const baseRate = Math.max(0.01, +res.observed_silt_mcm_yr);
  const rainMult = Math.pow(Math.max(0.5, 1 + intensityGainPct / 100), erosivityExponent);
  const trapFactor = Math.max(0.2, 1 - Math.max(0, Math.min(0.75, watershedReductionPct / 100)));
  const effRateMcmYr = baseRate * rainMult * trapFactor;
  const effBaselineMcmYr = baseRate * rainMult;

  const live0 = Math.max(1, +res.live_storage_mcm);
  const live2025 = Math.max(1, +res.live_remaining_2025_mcm);
  const liveShare = +res.live_loss_share || 0.68;
  const liveLossRate = effRateMcmYr * liveShare;
  const baseLiveLossRate = effBaselineMcmYr * liveShare;

  // Timeline 2025 -> horizonYear
  const years = [];
  let yr50 = null;
  let yrDead = null;
  for (let yr = 2025; yr <= Math.max(2030, horizonYear); yr += 5) {
    const dt = yr - 2025;
    const remLive = Math.max(0, live2025 - liveLossRate * dt);
    const remBase = Math.max(0, live2025 - baseLiveLossRate * dt);
    const pctLive = (remLive / live0) * 100;
    const pctBase = (remBase / live0) * 100;
    years.push({ year: yr, remLiveMcm: remLive, remBaseMcm: remBase, pctLive, pctBase });
  }

  // Exact years from 2025 to 50% of original live storage remaining
  const halfTarget = 0.5 * live0;
  if (live2025 <= halfTarget) {
    yr50 = 2025;
  } else if (liveLossRate > 0) {
    yr50 = 2025 + (live2025 - halfTarget) / liveLossRate;
  }
  if (liveLossRate > 0) {
    yrDead = 2025 + live2025 / liveLossRate;
  }

  const rem2050 = Math.max(0, live2025 - liveLossRate * 25);
  const lossPct2050 = (1 - rem2050 / live0) * 100;
  const lostSinceOrig2025Frac = Math.max(0, 1 - live2025 / live0);
  const lostBy2050Frac = Math.max(0, 1 - rem2050 / live0);

  // Economic losses proportional to live storage fraction lost
  const irrigatedLostHa2050 = res.irrigation_ha * lostBy2050Frac * 0.55; // partial rabi/summer squeeze
  const cropLossCrYr2050 = (irrigatedLostHa2050 * res.crop_value_inr_per_ha_yr) / 1e7;

  // Hydro energy lost per MCM of live storage lost (potential energy rho*g*H*eta)
  const kwhPerM3 = (1000 * g * res.hydro_head_m * 0.85) / 3.6e6;
  const gwhLostYr2025 = (live0 - live2025) * kwhPerM3; // 1 MCM = 1e6 m3 -> GWh
  const gwhLostYr2050 = (live0 - rem2050) * kwhPerM3;
  const hydroLossCrYr2050 = (gwhLostYr2050 * 1e6 * powerInrPerKwh) / 1e7;

  // Annual cost comparison: dredge 1 MCM vs prevent 1 MCM via watershed check-dams/afforestation
  const annualDredgeAllCr = (effBaselineMcmYr * 1e6 * dredgeInrPerM3) / 1e7;
  const annualWatershedPreventedMcm = effBaselineMcmYr - effRateMcmYr;
  const annualWatershedCr = (annualWatershedPreventedMcm * 1e6 * watershedInrPerM3) / 1e7;
  const costRatioDredgeVsTrap = dredgeInrPerM3 / Math.max(1, watershedInrPerM3);
  const yearsGainedVsNoAction = liveLossRate > 0 && baseLiveLossRate > 0
    ? Math.max(0, (live2025 / liveLossRate) - (live2025 / baseLiveLossRate))
    : 0;

  return {
    id: res.id,
    name: res.name,
    effRateMcmYr,
    effBaselineMcmYr,
    liveLossRate,
    rainMult,
    live2025Mcm: live2025,
    live2025Pct: (live2025 / live0) * 100,
    rem2050Mcm: rem2050,
    lossPct2050,
    lostSinceOrig2025Pct: lostSinceOrig2025Frac * 100,
    halfLifeYear: yr50,
    emptyYear: yrDead,
    irrigatedLostHa2050,
    cropLossCrYr2050,
    gwhLostYr2025,
    gwhLostYr2050,
    hydroLossCrYr2050,
    annualDredgeAllCr,
    annualWatershedCr,
    annualWatershedPreventedMcm,
    costRatioDredgeVsTrap,
    yearsGainedVsNoAction,
    timeline: years,
  };
}

export function portfolioSummary(reservoirs, rawParams = {}) {
  const evals = reservoirs.map((r) => evaluateReservoir(r, rawParams));
  const totalOrigLive = reservoirs.reduce((s, r) => s + r.live_storage_mcm, 0);
  const totalRem2025 = evals.reduce((s, e) => s + e.live2025Mcm, 0);
  const totalRem2050 = evals.reduce((s, e) => s + e.rem2050Mcm, 0);
  const totalEffRate = evals.reduce((s, e) => s + e.effRateMcmYr, 0);
  const totalCropLossCr = evals.reduce((s, e) => s + e.cropLossCrYr2050, 0);
  const totalHydroGwh = evals.reduce((s, e) => s + e.gwhLostYr2050, 0);
  const totalDredgeCr = evals.reduce((s, e) => s + e.annualDredgeAllCr, 0);
  return {
    count: evals.length,
    totalOrigLive,
    totalRem2025,
    totalRem2050,
    totalLostPct2025: (1 - totalRem2025 / Math.max(1, totalOrigLive)) * 100,
    totalLostPct2050: (1 - totalRem2050 / Math.max(1, totalOrigLive)) * 100,
    totalEffRate,
    totalCropLossCr,
    totalHydroGwh,
    totalDredgeCr,
    evals,
  };
}
