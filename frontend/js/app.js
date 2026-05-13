/* Main Application Logic */
const state = { leads: [], results: {}, currentFilter: 'all' };

document.addEventListener('DOMContentLoaded', () => {
  initEventListeners();
  loadInitialData();
});

async function loadInitialData() {
  try {
    const data = await api.getLeads();
    if (data.total > 0) { state.leads = data.leads; renderLeads(); components.showToast(`${data.total} leads loaded`, 'success'); }
  } catch (e) { /* no leads yet */ }
  try {
    const cached = await api.getAllResults();
    if (cached.results) cached.results.forEach(r => { state.results[r.lead_id] = r; });
    if (Object.keys(state.results).length > 0) { renderLeads(); updateStats(); }
  } catch (e) { /* no results */ }
}

function initEventListeners() {
  // Mock data
  document.getElementById('btn-load-mock').addEventListener('click', async () => {
    try {
      const data = await api.loadMockData();
      state.leads = data.leads; state.results = {};
      renderLeads(); updateStats();
      components.showToast(`Loaded ${data.total} mock leads`, 'success');
    } catch (e) { components.showToast(e.message, 'error'); }
  });

  // File upload
  const dropzone = document.getElementById('upload-dropzone');
  const fileInput = document.getElementById('file-input');
  dropzone.addEventListener('click', () => fileInput.click());
  dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('drag-over'); });
  dropzone.addEventListener('dragleave', () => dropzone.classList.remove('drag-over'));
  dropzone.addEventListener('drop', e => { e.preventDefault(); dropzone.classList.remove('drag-over'); if (e.dataTransfer.files[0]) handleFileUpload(e.dataTransfer.files[0]); });
  fileInput.addEventListener('change', e => { if (e.target.files[0]) handleFileUpload(e.target.files[0]); });

  // Analyze all
  document.getElementById('btn-analyze-all').addEventListener('click', handleBatchAnalysis);

  // Filters
  document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      state.currentFilter = btn.dataset.filter;
      filterCards();
    });
  });

  // Modal close
  document.getElementById('modal-close').addEventListener('click', closeModal);
  document.getElementById('analysis-modal').addEventListener('click', e => { if (e.target === e.currentTarget) closeModal(); });

  // Modal tabs
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
    });
  });
}

async function handleFileUpload(file) {
  try {
    const data = await api.uploadCSV(file);
    state.leads = data.leads; state.results = {};
    renderLeads(); updateStats();
    components.showToast(`Uploaded ${data.total} leads from ${file.name}`, 'success');
  } catch (e) { components.showToast(e.message, 'error'); }
}

function renderLeads() {
  const grid = document.getElementById('leads-grid');
  const empty = document.getElementById('empty-state');
  const analyzeBtn = document.getElementById('btn-analyze-all');

  if (!state.leads.length) { grid.classList.add('hidden'); empty.classList.remove('hidden'); analyzeBtn.disabled = true; return; }

  empty.classList.add('hidden'); grid.classList.remove('hidden'); analyzeBtn.disabled = false;
  grid.innerHTML = '';

  state.leads.forEach(lead => {
    const result = state.results[lead.lead_id] || null;
    const card = components.createLeadCard(lead, result);

    card.querySelector('.btn-analyze')?.addEventListener('click', e => { e.stopPropagation(); handleSingleAnalysis(lead.lead_id); });
    card.querySelector('.btn-view-results')?.addEventListener('click', e => { e.stopPropagation(); openModal(lead.lead_id); });
    card.addEventListener('click', () => { if (state.results[lead.lead_id]) openModal(lead.lead_id); });

    grid.appendChild(card);
  });

  updateStats();
  filterCards();
}

async function handleSingleAnalysis(leadId) {
  const overlay = document.getElementById('loading-overlay');
  overlay.classList.remove('hidden');
  setLoadingStep(1);

  try {
    // Simulate step progression visually
    setTimeout(() => setLoadingStep(2), 2500);
    setTimeout(() => setLoadingStep(3), 5000);

    const data = await api.analyzeLead(leadId);
    if (data.success) {
      state.results[leadId] = data.result;
      renderLeads();
      components.showToast(`Analysis complete for ${data.result.lead_name}`, 'success');
      setTimeout(() => openModal(leadId), 300);
    } else {
      components.showToast(data.error || 'Analysis failed', 'error');
    }
  } catch (e) { components.showToast(e.message, 'error'); }
  finally { overlay.classList.add('hidden'); resetLoadingSteps(); }
}

async function handleBatchAnalysis() {
  const btn = document.getElementById('btn-analyze-all');
  const progress = document.getElementById('batch-progress');
  const progressFill = document.getElementById('batch-progress-fill');
  const progressText = document.getElementById('batch-progress-text');

  btn.disabled = true;
  progress.classList.remove('hidden');

  try {
    const total = state.leads.length;
    progressText.textContent = `Analyzing ${total} leads...`;
    progressFill.style.width = '10%';

    const data = await api.analyzeBatch();
    data.results.forEach(r => { state.results[r.lead_id] = r; });

    progressFill.style.width = '100%';
    progressText.textContent = `${data.total_processed} / ${total} leads analyzed`;

    renderLeads();
    components.showToast(`Batch analysis complete: ${data.total_processed} leads processed`, 'success');
    if (data.errors.length) components.showToast(`${data.errors.length} leads failed`, 'error');
  } catch (e) { components.showToast(e.message, 'error'); }
  finally { btn.disabled = false; setTimeout(() => progress.classList.add('hidden'), 2000); }
}

function openModal(leadId) {
  const result = state.results[leadId];
  if (!result) return;

  document.getElementById('modal-lead-name').textContent = result.lead_name;
  document.getElementById('modal-lead-company').textContent = result.company;
  document.getElementById('tab-risk').innerHTML = components.renderRiskTab(result);
  document.getElementById('tab-strategy').innerHTML = components.renderStrategyTab(result);
  document.getElementById('tab-outreach').innerHTML = components.renderOutreachTab(result);

  // Reset to first tab
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  document.querySelector('.tab-btn[data-tab="risk"]').classList.add('active');
  document.getElementById('tab-risk').classList.add('active');

  document.getElementById('analysis-modal').classList.remove('hidden');
}

function closeModal() { document.getElementById('analysis-modal').classList.add('hidden'); }

function filterCards() {
  document.querySelectorAll('.lead-card').forEach(card => {
    const level = card.dataset.riskLevel;
    if (state.currentFilter === 'all') { card.style.display = ''; }
    else if (state.currentFilter === 'unanalyzed') { card.style.display = level === 'pending' ? '' : 'none'; }
    else { card.style.display = level === state.currentFilter ? '' : 'none'; }
  });
}

function updateStats() {
  document.getElementById('stat-total-value').textContent = state.leads.length;
  let high = 0, med = 0, low = 0;
  Object.values(state.results).forEach(r => {
    const s = r.risk_analysis.risk_score;
    if (s >= 60) high++; else if (s >= 30) med++; else low++;
  });
  document.getElementById('stat-high-risk-value').textContent = high;
  document.getElementById('stat-medium-risk-value').textContent = med;
  document.getElementById('stat-low-risk-value').textContent = low;
}

function setLoadingStep(n) {
  for (let i = 1; i <= 3; i++) {
    const icon = document.querySelector(`#loading-step-${i} .loading-step-icon`);
    icon.className = 'loading-step-icon ' + (i < n ? 'done' : i === n ? 'active' : 'pending');
  }
}
function resetLoadingSteps() { for (let i = 1; i <= 3; i++) { document.querySelector(`#loading-step-${i} .loading-step-icon`).className = 'loading-step-icon pending'; } }
