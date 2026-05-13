/* UI Components for IFP Petro */
const components = {

  createLeadCard(lead, result) {
    const riskClass = result ? (result.risk_analysis.risk_score >= 60 ? 'risk-high' : result.risk_analysis.risk_score >= 30 ? 'risk-medium' : 'risk-low') : '';
    const badgeClass = result ? (result.risk_analysis.risk_score >= 60 ? 'high' : result.risk_analysis.risk_score >= 30 ? 'medium' : 'low') : 'pending';
    const badgeText = result ? `${result.risk_analysis.risk_score}%` : 'Pending';
    const temp = result ? 100 - result.risk_analysis.risk_score : 50;
    const tempClass = temp >= 66 ? 'hot' : temp >= 33 ? 'warm' : 'cold';
    const tempLabel = temp >= 66 ? 'Hot' : temp >= 33 ? 'Warm' : 'Cold';

    const card = document.createElement('div');
    card.className = `lead-card ${riskClass}`;
    card.dataset.leadId = lead.lead_id;
    card.dataset.riskLevel = badgeClass;
    card.innerHTML = `
      <div class="card-top">
        <div>
          <div class="card-name">${lead.name}</div>
          <div class="card-company">${lead.company}</div>
          <div class="card-role">${lead.role}</div>
        </div>
        <span class="card-risk-badge ${badgeClass}">${badgeText}</span>
      </div>
      <div class="card-meta">
        <span class="card-meta-item">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          ${lead.days_since_last_contact}d ago
        </span>
        <span class="card-meta-item">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>
          ${lead.total_interactions} touches
        </span>
        <span class="card-meta-item">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
          ${lead.last_interaction_type}
        </span>
      </div>
      <div class="temp-bar-container">
        <div class="temp-bar-label"><span>Lead Temperature</span><span>${tempLabel}</span></div>
        <div class="temp-bar"><div class="temp-bar-fill ${tempClass}" style="width:${temp}%"></div></div>
      </div>
      <div class="card-actions">
        <button class="btn btn-primary btn-sm btn-analyze" data-lead-id="${lead.lead_id}" ${result ? 'disabled' : ''}>
          ${result ? '✓ Analyzed' : '⚡ Analyze'}
        </button>
        ${result ? `<button class="btn btn-secondary btn-sm btn-view-results" data-lead-id="${lead.lead_id}">View Results</button>` : ''}
      </div>
    `;
    return card;
  },

  createRiskGauge(score) {
    const r = 50, c = 2 * Math.PI * r;
    const offset = c - (score / 100) * c;
    const color = score >= 60 ? '#ef4444' : score >= 30 ? '#f59e0b' : '#10b981';
    return `
      <div class="risk-gauge">
        <svg width="120" height="120" viewBox="0 0 120 120">
          <circle class="risk-gauge-bg" cx="60" cy="60" r="${r}"/>
          <circle class="risk-gauge-fill" cx="60" cy="60" r="${r}" stroke="${color}" stroke-dasharray="${c}" stroke-dashoffset="${offset}"/>
        </svg>
        <div class="risk-gauge-text">
          <span class="risk-gauge-value" style="color:${color}">${score}%</span>
          <span class="risk-gauge-label">Ghost Risk</span>
        </div>
      </div>`;
  },

  renderRiskTab(result) {
    const ra = result.risk_analysis;
    const signals = ra.ghosting_signals.map(s => `<li class="signal-item"><span class="signal-dot"></span>${s}</li>`).join('');
    const entropyColor = ra.entropy_level === 'High' ? 'var(--danger)' : ra.entropy_level === 'Medium' ? 'var(--warning)' : 'var(--success)';
    return `
      <div style="display:flex;gap:1.5rem;align-items:flex-start;flex-wrap:wrap">
        <div>${this.createRiskGauge(ra.risk_score)}</div>
        <div style="flex:1;min-width:200px">
          <div class="analysis-section">
            <div class="analysis-section-title">Entropy Level</div>
            <span style="color:${entropyColor};font-weight:600;font-size:1.1rem">${ra.entropy_level}</span>
          </div>
          <div class="analysis-section">
            <div class="analysis-section-title">Ghosting Signals</div>
            <ul class="signal-list">${signals || '<li class="signal-item" style="color:var(--success)">No major signals detected</li>'}</ul>
          </div>
        </div>
      </div>
      <div class="analysis-section" style="margin-top:1.25rem">
        <div class="analysis-section-title">Temporal Decay Analysis</div>
        <div class="analysis-card"><p class="analysis-text">${ra.temporal_decay_note}</p></div>
      </div>
      <div class="analysis-section">
        <div class="analysis-section-title">Signal Viscosity Analysis</div>
        <div class="analysis-card"><p class="analysis-text">${ra.signal_viscosity_note}</p></div>
      </div>
      ${ra.friction_analysis ? `<div class="analysis-section"><div class="analysis-section-title">Friction Analysis</div><div class="analysis-card"><p class="analysis-text">${ra.friction_analysis}</p></div></div>` : ''}
    `;
  },

  renderStrategyTab(result) {
    const rs = result.recovery_strategy;
    const m = rs.manoeuvre;
    const badgeClass = m === 'The Value-Add' ? 'value-add' : m === 'The Soft Check-in' ? 'soft-checkin' : 'escalation';
    const icon = m === 'The Value-Add' ? '📄' : m === 'The Soft Check-in' ? '👋' : '📈';
    return `
      <div class="analysis-section">
        <div class="analysis-section-title">Recommended Manoeuvre</div>
        <div class="strategy-badge ${badgeClass}">${icon} ${m}</div>
        <div style="display:inline-block;margin-left:0.75rem;padding:0.3rem 0.7rem;border-radius:20px;font-size:0.72rem;font-weight:600;background:var(--bg-glass);border:1px solid var(--border);color:var(--text-secondary)">Urgency: ${rs.urgency}</div>
      </div>
      <div class="analysis-section">
        <div class="analysis-section-title">Justification</div>
        <div class="analysis-card"><p class="analysis-text">${rs.justification}</p></div>
      </div>
      <div class="analysis-section">
        <div class="analysis-section-title">Lifetime Value Assessment</div>
        <div class="analysis-card"><p class="analysis-text">${rs.ltv_assessment}</p></div>
      </div>
    `;
  },

  renderOutreachTab(result) {
    const oc = result.outreach_content;
    return `
      <div class="outreach-block">
        <div class="outreach-label">
          <span>💬 LinkedIn Message</span>
          <button class="copy-btn" onclick="components.copyText(this,'linkedin')">Copy</button>
        </div>
        <div class="outreach-content" id="outreach-linkedin">${oc.linkedin_message}</div>
      </div>
      <div class="outreach-block">
        <div class="outreach-label">
          <span>📧 Email — Subject: ${oc.email_subject}</span>
          <button class="copy-btn" onclick="components.copyText(this,'email')">Copy</button>
        </div>
        <div class="outreach-content" id="outreach-email">${oc.email_body}</div>
      </div>
    `;
  },

  copyText(btn, type) {
    const el = document.getElementById(`outreach-${type}`);
    navigator.clipboard.writeText(el.textContent).then(() => {
      btn.textContent = 'Copied!';
      setTimeout(() => btn.textContent = 'Copy', 1500);
    });
  },

  showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 300); }, 3500);
  }
};
