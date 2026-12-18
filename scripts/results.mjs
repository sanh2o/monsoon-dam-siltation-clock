import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { portfolioSummary } from '../web/js/model.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const data = JSON.parse(fs.readFileSync(path.join(root, 'web/data/reservoirs.json'), 'utf8'));
const sum = portfolioSummary(data.reservoirs, {});

const header = 'id,name,imd_rain_95_24_mm,heavy_days_trend_pct,silt_ratio_obs_design,gross_loss_2025_pct,loss_2050_pct,half_life_year,hydro_loss_2050_gwh,dredge_vs_trap_ratio';
const lines = [header];
const md = [
  '# Monsoon Dam Siltation Clock — Headline Results',
  '',
  `- Reservoirs audited: **${sum.count}**`,
  `- Combined remaining live storage (2025): **${sum.totalRem2025.toFixed(0)} MCM** (${sum.totalLostPct2025.toFixed(1)}% lost)`,
  `- Projected live storage loss by 2050 (+12% erosivity): **${sum.totalLostPct2050.toFixed(1)}%**`,
  `- Hydro loss by 2050: **${sum.totalHydroGwh.toFixed(0)} GWh/yr** · Crop value at risk: **₹${sum.totalCropLossCr.toFixed(0)} cr/yr**`,
  '',
  '| Reservoir | IMD rain (mm) | Heavy trend | Obs/Design | 2025 loss | 2050 live loss | 50% live yr |',
  '|---|---:|---:|---:|---:|---:|---:|',
];

for (let i = 0; i < data.reservoirs.length; i++) {
  const r = data.reservoirs[i];
  const e = sum.evals[i];
  lines.push([
    r.id,
    `"${r.name}"`,
    r.imd_mean_ann_1995_2024_mm.toFixed(1),
    r.imd_heavy_days_trend_pct.toFixed(1),
    r.silt_ratio_obs_vs_design.toFixed(2),
    r.gross_loss_pct_2025.toFixed(1),
    e.lossPct2050.toFixed(1),
    e.halfLifeYear ? Math.round(e.halfLifeYear) : '',
    e.gwhLostYr2050.toFixed(1),
    e.costRatioDredgeVsTrap.toFixed(2),
  ].join(','));
  md.push(`| ${r.name} | ${r.imd_mean_ann_1995_2024_mm.toFixed(0)} | ${r.imd_heavy_days_trend_pct > 0 ? '+' : ''}${r.imd_heavy_days_trend_pct.toFixed(1)}% | ${r.silt_ratio_obs_vs_design.toFixed(2)}× | ${r.gross_loss_pct_2025.toFixed(1)}% | ${e.lossPct2050.toFixed(1)}% | ${e.halfLifeYear ? Math.round(e.halfLifeYear) : '—'} |`);
}

fs.mkdirSync(path.join(root, 'results'), { recursive: true });
fs.writeFileSync(path.join(root, 'results/results.csv'), lines.join('\n') + '\n');
fs.writeFileSync(path.join(root, 'results/RESULTS.md'), md.join('\n') + '\n');
console.log(`Wrote ${sum.count} rows to results/results.csv and results/RESULTS.md`);
