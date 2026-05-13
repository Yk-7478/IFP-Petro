/* API Client for IFP Petro Lead Ghost Detection */
const API_BASE = '';

const api = {
  async getLeads() {
    const res = await fetch(`${API_BASE}/api/leads`);
    if (!res.ok) throw new Error('Failed to fetch leads');
    return res.json();
  },

  async loadMockData() {
    const res = await fetch(`${API_BASE}/api/leads/mock`);
    if (!res.ok) throw new Error('Failed to load mock data');
    return res.json();
  },

  async uploadCSV(file) {
    const form = new FormData();
    form.append('file', file);
    const res = await fetch(`${API_BASE}/api/leads/upload`, { method: 'POST', body: form });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Upload failed');
    }
    return res.json();
  },

  async analyzeLead(leadId) {
    const res = await fetch(`${API_BASE}/api/analyze/${leadId}`, { method: 'POST' });
    if (!res.ok) throw new Error('Analysis failed');
    return res.json();
  },

  async analyzeBatch() {
    const res = await fetch(`${API_BASE}/api/analyze/batch`, { method: 'POST' });
    if (!res.ok) throw new Error('Batch analysis failed');
    return res.json();
  },

  async getResult(leadId) {
    const res = await fetch(`${API_BASE}/api/results/${leadId}`);
    if (!res.ok) throw new Error('Failed to fetch result');
    return res.json();
  },

  async getAllResults() {
    const res = await fetch(`${API_BASE}/api/results`);
    if (!res.ok) throw new Error('Failed to fetch results');
    return res.json();
  }
};
