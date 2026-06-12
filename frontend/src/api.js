const API_BASE = '/api'

async function fetchJson(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || res.statusText)
  }
  return res.json()
}

export const api = {
  listAudits: () => fetchJson('/audits'),
  getAudit: (id) => fetchJson(`/audits/${id}`),
  createAudit: (data) => fetchJson('/audits', { method: 'POST', body: JSON.stringify(data) }),
  runAudit: (id) => fetchJson(`/audits/${id}/run`, { method: 'POST' }),
  deleteAudit: (id) => fetchJson(`/audits/${id}`, { method: 'DELETE' }),
  getBreakdown: (id) => fetchJson(`/audits/${id}/breakdown`),
  generateReport: (id) => fetchJson(`/audits/${id}/report`, { method: 'POST' }),
}
