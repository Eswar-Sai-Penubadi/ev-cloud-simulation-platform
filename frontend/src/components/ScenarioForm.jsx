import { useState } from 'react';
import { createRun } from '../api';

const initial = {
  name: 'Urban EV drive',
  duration_s: 600,
  profile: 'city',
  mass_kg: 1500,
  payload_kg: 100,
  slope_deg: 1,
  ambient_c: 25,
  battery_kwh: 40,
  fault: 'none',
};
export default function ScenarioForm({ onSubmitted }) {
  const [form, setForm] = useState(initial);
  const [batch, setBatch] = useState(1);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const change = (event) =>
    setForm({
      ...form,
      [event.target.name]: ['name', 'profile', 'fault'].includes(event.target.name)
        ? event.target.value
        : Number(event.target.value),
    });
  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      const count = Math.min(20, Math.max(1, Number(batch)));
      await Promise.all(
        Array.from({ length: count }, (_, i) =>
          createRun({
            ...form,
            name: count > 1 ? `${form.name} ${i + 1}` : form.name,
            payload_kg:
              count > 1 ? Math.round((500 * i) / Math.max(count - 1, 1)) : form.payload_kg,
          }),
        ),
      );
      onSubmitted();
    } catch (err) {
      setError(err.message || 'Could not submit scenario');
    } finally {
      setBusy(false);
    }
  }
  return (
    <form className="panel scenario-form" onSubmit={submit}>
      <div className="section-heading">
        <div>
          <span className="eyebrow">CONFIGURE A SIMULATION</span>
          <h2>Scenario setup</h2>
        </div>
        <span className="live-dot">QUEUE READY</span>
      </div>
      <div className="form-grid">
        <label className="wide">
          Scenario name
          <input name="name" value={form.name} onChange={change} required maxLength="120" />
        </label>
        <label>
          Drive profile
          <select name="profile" value={form.profile} onChange={change}>
            <option value="city">City cycle</option>
            <option value="highway">Highway cycle</option>
          </select>
        </label>
        <label>
          Vehicle fault
          <select name="fault" value={form.fault} onChange={change}>
            <option value="none">No fault</option>
            <option value="cell_imbalance">Cell imbalance</option>
            <option value="poor_cooling">Poor cooling</option>
            <option value="sensor_drift">Sensor drift</option>
          </select>
        </label>
        <label>
          Duration <small>seconds</small>
          <input
            type="number"
            name="duration_s"
            min="60"
            max="7200"
            step="60"
            value={form.duration_s}
            onChange={change}
          />
        </label>
        <label>
          Vehicle mass <small>kg</small>
          <input
            type="number"
            name="mass_kg"
            min="500"
            max="5000"
            value={form.mass_kg}
            onChange={change}
          />
        </label>
        <label>
          Payload <small>kg</small>
          <input
            type="number"
            name="payload_kg"
            min="0"
            max="1500"
            value={form.payload_kg}
            onChange={change}
          />
        </label>
        <label>
          Road slope <small>degrees</small>
          <input
            type="number"
            name="slope_deg"
            min="-10"
            max="15"
            step="0.1"
            value={form.slope_deg}
            onChange={change}
          />
        </label>
        <label>
          Ambient temp <small>°C</small>
          <input
            type="number"
            name="ambient_c"
            min="-40"
            max="80"
            value={form.ambient_c}
            onChange={change}
          />
        </label>
        <label>
          Battery capacity <small>kWh</small>
          <input
            type="number"
            name="battery_kwh"
            min="10"
            max="120"
            value={form.battery_kwh}
            onChange={change}
          />
        </label>
        <label>
          Batch runs <small>max 20 · payload sweep</small>
          <input
            type="number"
            min="1"
            max="20"
            value={batch}
            onChange={(e) => setBatch(e.target.value)}
          />
        </label>
      </div>
      {error && <p className="error">{error}</p>}
      <div className="form-footer">
        <span>Each run executes independently in a worker container.</span>
        <button className="primary" disabled={busy}>
          {busy ? 'Submitting…' : batch > 1 ? `Launch ${batch} runs ↗` : 'Launch simulation ↗'}
        </button>
      </div>
    </form>
  );
}
