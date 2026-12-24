import { useEffect, useState } from 'react';
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { getKpis, getResult, getSummary } from '../api';

function Chart({ title, unit, field, data, color, domain }) {
  return (
    <div className="chart-card">
      <div className="chart-title">
        {title}
        <span>{unit}</span>
      </div>
      <ResponsiveContainer width="100%" height={180}>
        <LineChart data={data} margin={{ top: 8, right: 12, left: -18, bottom: 0 }}>
          <CartesianGrid stroke="#e8edf0" vertical={false} />
          <XAxis
            dataKey="t"
            tickLine={false}
            axisLine={false}
            tick={{ fill: '#84919a', fontSize: 10 }}
            tickFormatter={(v) => `${Math.round(v / 60)}m`}
          />
          <YAxis
            domain={domain || ['auto', 'auto']}
            tickLine={false}
            axisLine={false}
            tick={{ fill: '#84919a', fontSize: 10 }}
          />
          <Tooltip contentStyle={{ borderRadius: 8, border: '1px solid #e5eaed', fontSize: 12 }} />
          <Line type="monotone" dataKey={field} stroke={color} strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
export default function ResultView({ run }) {
  const [result, setResult] = useState(null),
    [kpis, setKpis] = useState(null),
    [summary, setSummary] = useState(null),
    [error, setError] = useState('');
  useEffect(() => {
    let active = true;
    setResult(null);
    setKpis(null);
    setSummary(null);
    setError('');
    if (run?.status === 'COMPLETED')
      Promise.all([getResult(run.runId), getKpis(run.runId)])
        .then(([r, k]) => {
          if (active) {
            setResult(r);
            setKpis(k);
          }
        })
        .catch((e) => active && setError(e.message));
    return () => {
      active = false;
    };
  }, [run?.runId, run?.status]);
  if (!run)
    return (
      <section className="panel result-empty">
        Select a completed run to inspect its simulation data.
      </section>
    );
  if (run.status !== 'COMPLETED')
    return (
      <section className="panel result-empty">
        <span className={`badge ${run.status.toLowerCase()}`}>
          <i />
          {run.status}
        </span>
        <p>Results and telemetry appear here when this run completes.</p>
        {run.error && <p className="error">{run.error}</p>}
      </section>
    );
  if (error) return <section className="panel error">{error}</section>;
  if (!result || !kpis)
    return <section className="panel result-empty">Loading run telemetry…</section>;
  const samples = result.series.filter(
    (_, i) => i % Math.max(1, Math.floor(result.series.length / 100)) === 0,
  );
  async function explain() {
    try {
      setSummary(await getSummary(run.runId));
    } catch (e) {
      setSummary({ summary: e.message, flags: [] });
    }
  }
  return (
    <section className="panel results-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">RUN INSIGHTS</span>
          <h2>{run.name}</h2>
        </div>
        <button className="secondary" onClick={explain}>
          ✳ Explain results
        </button>
      </div>
      <div className="kpi-grid">
        <div className="kpi">
          <span>DISTANCE</span>
          <b>
            {kpis.distance_km}
            <small> km</small>
          </b>
        </div>
        <div className="kpi">
          <span>ENERGY USE</span>
          <b>
            {kpis.energy_kwh}
            <small> kWh</small>
          </b>
        </div>
        <div className="kpi">
          <span>EFFICIENCY</span>
          <b>
            {kpis.wh_per_km ?? '—'}
            <small> Wh/km</small>
          </b>
        </div>
        <div className="kpi">
          <span>PEAK BATTERY TEMP</span>
          <b>
            {kpis.peak_temp_c}
            <small> °C</small>
          </b>
        </div>
      </div>
      <div className="charts-grid">
        <Chart
          title="Battery state of charge"
          unit="fraction"
          field="soc"
          data={samples}
          color="#4d9479"
          domain={[0, 1]}
        />
        <Chart title="Vehicle speed" unit="km/h" field="speed_kph" data={samples} color="#4476a8" />
        <Chart
          title="Battery temperature"
          unit="°C"
          field="temp_c"
          data={samples}
          color="#d1824f"
        />
        <Chart title="Battery power" unit="kW" field="power_kw" data={samples} color="#8162a1" />
      </div>
      {summary && (
        <div className="summary">
          <strong>
            Simulation summary{' '}
            <span>{summary.source === 'llm' ? 'AI assisted' : 'rule based'}</span>
          </strong>
          <p>{summary.summary}</p>
          {summary.flags?.length > 0 && (
            <ul>
              {summary.flags.map((x) => (
                <li key={x}>{x}</li>
              ))}
            </ul>
          )}
        </div>
      )}
    </section>
  );
}
