const API = import.meta.env.VITE_API || '';
async function request(path, options) {
  const response = await fetch(`${API}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!response.ok)
    throw new Error((await response.text()) || `Request failed (${response.status})`);
  return response.status === 204 ? null : response.json();
}
export const createRun = (scenario) =>
  request('/api/runs', { method: 'POST', body: JSON.stringify(scenario) });
export const listRuns = () => request('/api/runs');
export const getResult = (id) => request(`/api/runs/${id}/result`);
export const getKpis = (id) => request(`/api/runs/${id}/kpis`);
export const getSummary = (id) => request(`/api/runs/${id}/summary`, { method: 'POST' });
