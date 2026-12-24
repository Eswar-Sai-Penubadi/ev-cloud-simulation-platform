const labels = { QUEUED: 'Queued', RUNNING: 'Running', COMPLETED: 'Completed', FAILED: 'Failed' };
export default function RunTable({ runs, selected, onSelect }) {
  return (
    <section className="panel runs-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">RECENT ACTIVITY</span>
          <h2>
            Simulation runs <span className="count">{runs.length}</span>
          </h2>
        </div>
        <span className="muted">Auto refresh · 2 sec</span>
      </div>
      {!runs.length ? (
        <div className="empty">
          No runs yet. Configure a scenario above to start the first simulation.
        </div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>SCENARIO</th>
                <th>RUN ID</th>
                <th>STATUS</th>
                <th>CREATED</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {runs.map((run) => (
                <tr
                  key={run.runId}
                  className={selected === run.runId ? 'selected' : ''}
                  onClick={() => onSelect(run.runId)}
                >
                  <td className="run-name">{run.name}</td>
                  <td className="mono">{run.runId.slice(0, 8)}</td>
                  <td>
                    <span className={`badge ${run.status.toLowerCase()}`}>
                      <i />
                      {labels[run.status] || run.status}
                    </span>
                  </td>
                  <td>
                    {new Date(run.createdAt * 1000).toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </td>
                  <td className="arrow">↗</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
