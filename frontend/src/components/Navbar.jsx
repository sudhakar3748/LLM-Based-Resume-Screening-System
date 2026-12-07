import React, { useState, useEffect } from 'react';
import { Briefcase, Plus, FileText, Sparkles, RefreshCw, Cpu, Zap } from 'lucide-react';

export default function Navbar({
  jobs,
  selectedJobId,
  onSelectJob,
  onOpenNewJobModal,
  onOpenReportModal,
  onSeedDemo,
  isSeeding
}) {
  const [aiStatus, setAiStatus] = useState(null);

  useEffect(() => {
    fetch('/api/status')
      .then(r => r.json())
      .then(data => setAiStatus(data))
      .catch(() => setAiStatus(null));
  }, []);

  const geminiActive = aiStatus?.gemini_configured;
  const stActive = aiStatus?.embedding_backend?.includes('SentenceTransformer');

  return (
    <header style={{
      position: 'sticky',
      top: 0,
      zIndex: 100,
      background: 'rgba(9, 12, 19, 0.85)',
      backdropFilter: 'blur(16px)',
      borderBottom: '1px solid var(--border-subtle)',
      padding: '14px 0'
    }}>
      <div className="container" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '16px', flexWrap: 'wrap' }}>
        
        {/* Brand Logo */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{
            width: '40px',
            height: '40px',
            borderRadius: '12px',
            background: 'var(--primary-gradient)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 4px 16px rgba(99, 102, 241, 0.4)'
          }}>
            <Sparkles size={22} color="#ffffff" />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontFamily: 'var(--font-heading)', fontSize: '18px', fontWeight: 800, letterSpacing: '-0.02em' }}>
                Resume Screening System
              </span>
              <span style={{
                background: 'rgba(99, 102, 241, 0.15)',
                color: 'var(--primary-light)',
                border: '1px solid rgba(99, 102, 241, 0.3)',
                padding: '2px 6px',
                borderRadius: '6px',
                fontSize: '11px',
                fontWeight: 700,
                fontFamily: 'var(--font-mono)'
              }}>
                v2.0
              </span>
            </div>
            {/* AI Backend Status Pills */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '3px', flexWrap: 'wrap' }}>
              {aiStatus ? (
                <>
                  {/* Gemini pill */}
                  <span title={aiStatus.llm_provider} style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '4px',
                    fontSize: '10px',
                    fontWeight: 700,
                    fontFamily: 'var(--font-mono)',
                    padding: '2px 7px',
                    borderRadius: '20px',
                    background: geminiActive
                      ? 'rgba(16, 185, 129, 0.15)'
                      : 'rgba(100, 116, 139, 0.15)',
                    color: geminiActive ? '#10b981' : '#94a3b8',
                    border: `1px solid ${geminiActive ? 'rgba(16,185,129,0.35)' : 'rgba(100,116,139,0.3)'}`,
                    letterSpacing: '0.02em'
                  }}>
                    <Zap size={9} />
                    {geminiActive ? 'Gemini ✦ Active' : 'LLM: Offline'}
                  </span>
                  {/* Embeddings pill */}
                  <span title={aiStatus.embedding_backend} style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '4px',
                    fontSize: '10px',
                    fontWeight: 700,
                    fontFamily: 'var(--font-mono)',
                    padding: '2px 7px',
                    borderRadius: '20px',
                    background: stActive
                      ? 'rgba(99, 102, 241, 0.15)'
                      : 'rgba(100, 116, 139, 0.15)',
                    color: stActive ? 'var(--primary-light)' : '#94a3b8',
                    border: `1px solid ${stActive ? 'rgba(99,102,241,0.35)' : 'rgba(100,116,139,0.3)'}`,
                    letterSpacing: '0.02em'
                  }}>
                    <Cpu size={9} />
                    {stActive ? 'Neural Embeddings' : 'TF-IDF'}
                  </span>
                </>
              ) : (
                <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                  <span className="pulse-dot" /> AI Recruitment Decision Engine
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Job Selection Dropdown */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: 'var(--bg-surface-elevated)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '6px 12px'
          }}>
            <Briefcase size={16} color="var(--primary-light)" />
            <select
              id="job-select-dropdown"
              value={selectedJobId || ''}
              onChange={(e) => onSelectJob(Number(e.target.value))}
              style={{
                background: 'transparent',
                border: 'none',
                color: 'var(--text-main)',
                fontSize: '14px',
                fontWeight: 600,
                outline: 'none',
                cursor: 'pointer',
                minWidth: '220px'
              }}
            >
              {jobs.map((j) => (
                <option key={j.id} value={j.id} style={{ background: '#101522', color: '#f1f5f9' }}>
                  {j.title} ({j.department})
                </option>
              ))}
            </select>
          </div>

          {/* Action Buttons */}
          <button
            id="new-job-btn"
            className="btn btn-secondary btn-sm"
            onClick={onOpenNewJobModal}
            title="Create or paste a new Job Description"
          >
            <Plus size={15} /> New Job
          </button>

          <button
            id="seed-demo-btn"
            className="btn btn-outline btn-sm"
            onClick={onSeedDemo}
            disabled={isSeeding}
            title="Reload realistic benchmark candidates and jobs"
          >
            <RefreshCw size={14} className={isSeeding ? 'spin' : ''} />
            {isSeeding ? 'Seeding...' : 'Demo Data'}
          </button>

          <button
            id="view-report-btn"
            className="btn btn-primary btn-sm"
            onClick={onOpenReportModal}
            title="Generate recruitment summary report"
          >
            <FileText size={15} /> Screening Report
          </button>
        </div>

      </div>
    </header>
  );
}
