import { useCallback, useEffect, useState } from 'react';
import { listRuns } from './api';
import ScenarioForm from './components/ScenarioForm';
import RunTable from './components/RunTable';
import ResultView from './components/ResultView';

export default function App() {
  const [runs, setRuns] = useState([]),
    [selected, setSelected] = useState(null),
    [apiError, setApiError] = useState('');
  const refresh = useCallback(
    () =>
      listRuns()
        .then((items) => {
          setRuns(items);
          setApiError('');
        })
        .catch((e) => setApiError(e.message)),
    [],
  );
  useEffect(() => {
    refresh();
    const timer = setInterval(refresh, 2000);
    return () => clearInterval(timer);
  }, [refresh]);
  const active = runs.filter((r) => r.status === 'RUNNING').length,
    done = runs.filter((r) => r.status === 'COMPLETED').length;
  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#">
          <span className="brand-mark">E</span>
          <span>
            EV <i>SIMULATION CLOUD</i>
          </span>
        </a>
        <span className="environment">
          <i /> LOCAL ENVIRONMENT
        </span>
      </header>
      <section className="hero">
        <div>
          <span className="eyebrow">VEHICLE ENGINEERING · DIGITAL TWIN</span>
          <h1>
            Simulation, <em>at scale.</em>
          </h1>
          <p>
            Configure electric vehicle scenarios, run them in parallel, and explore the telemetry
            behind every result.
          </p>
        </div>
        <div className="hero-stats">
          <div>
            <b>{runs.length}</b>
            <span>TOTAL RUNS</span>
          </div>
          <div>
            <b>{active}</b>
            <span>IN PROGRESS</span>
          </div>
          <div>
            <b>{done}</b>
            <span>COMPLETED</span>
          </div>
        </div>
      </section>
      {apiError && (
        <div className="notice">
          API connection unavailable. Start the stack with <code>docker compose up --build</code>.
        </div>
      )}
      <ScenarioForm onSubmitted={refresh} />
      <div className="content-grid">
        <RunTable runs={runs} selected={selected} onSelect={setSelected} />
        <ResultView run={runs.find((r) => r.runId === selected)} />
      </div>
      <footer>
        EV SIMULATION CLOUD <span>LOCAL FIRST · CONTAINERIZED WORKERS · AWS COMPATIBLE</span>
      </footer>
    </main>
  );
}
