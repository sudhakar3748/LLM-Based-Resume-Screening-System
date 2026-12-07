import React, { useEffect, useState } from 'react';
import { X, Printer, FileText, CheckCircle2, AlertCircle } from 'lucide-react';
import { fetchReport } from '../services/api';

export default function ReportModal({ jobId, onClose }) {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function loadReport() {
      if (!jobId) return;
      setLoading(true);
      try {
        const data = await fetchReport(jobId);
        setReport(data);
      } catch (err) {
        setError(err.message || 'Failed to load report');
      } finally {
        setLoading(false);
      }
    }
    loadReport();
  }, [jobId]);

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content print-modal" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '900px', padding: '36px' }}>
        
        {/* Actions Bar */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <FileText size={20} color="var(--primary-light)" />
            <h2 style={{ fontSize: '22px', fontWeight: 800, color: '#ffffff' }}>
              Candidate Screening & Evaluation Report
            </h2>
          </div>

          <div style={{ display: 'flex', gap: '10px' }}>
            <button className="btn btn-secondary btn-sm" onClick={handlePrint}>
              <Printer size={15} /> Print / Export PDF
            </button>
            <button
              onClick={onClose}
              style={{
                background: 'rgba(255, 255, 255, 0.06)',
                border: 'none',
                borderRadius: '50%',
                width: '32px',
                height: '32px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'var(--text-muted)',
                cursor: 'pointer'
              }}
            >
              <X size={18} />
            </button>
          </div>
        </div>

        {loading ? (
          <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
            Generating report summary...
          </div>
        ) : error ? (
          <div style={{ color: 'var(--accent-rose)', textAlign: 'center', padding: '20px' }}>
            {error}
          </div>
        ) : report ? (
          <div>
            
            {/* Job Metadata Header */}
            <div style={{
              background: 'var(--bg-surface-elevated)',
              border: '1px solid var(--border-subtle)',
              borderRadius: 'var(--radius-md)',
              padding: '20px',
              marginBottom: '24px'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
                <div>
                  <div style={{ fontSize: '12px', textTransform: 'uppercase', color: 'var(--text-dim)', fontWeight: 700 }}>
                    Requisition Target
                  </div>
                  <h3 style={{ fontSize: '20px', fontWeight: 800, color: '#ffffff', margin: '4px 0' }}>
                    {report.job.title}
                  </h3>
                  <div style={{ fontSize: '13px', color: 'var(--text-muted)' }}>
                    Department: {report.job.department} | Minimum Experience: {report.job.min_experience_years}+ Years
                  </div>
                </div>

                <div style={{ display: 'flex', gap: '20px', textAlign: 'center' }}>
                  <div>
                    <div style={{ fontSize: '22px', fontWeight: 800, fontFamily: 'var(--font-mono)', color: 'var(--primary-light)' }}>
                      {report.metrics.total_screened}
                    </div>
                    <div style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Total Screened</div>
                  </div>
                  <div>
                    <div style={{ fontSize: '22px', fontWeight: 800, fontFamily: 'var(--font-mono)', color: 'var(--accent-emerald)' }}>
                      {report.metrics.shortlisted_count}
                    </div>
                    <div style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Shortlisted</div>
                  </div>
                  <div>
                    <div style={{ fontSize: '22px', fontWeight: 800, fontFamily: 'var(--font-mono)', color: 'var(--accent-amber)' }}>
                      {report.metrics.in_review_count}
                    </div>
                    <div style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase' }}>In Review</div>
                  </div>
                  <div>
                    <div style={{ fontSize: '22px', fontWeight: 800, fontFamily: 'var(--font-mono)', color: 'var(--accent-cyan)' }}>
                      {report.metrics.average_score}%
                    </div>
                    <div style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Avg Score</div>
                  </div>
                </div>
              </div>

              <div style={{ marginTop: '14px', paddingTop: '12px', borderTop: '1px solid var(--border-subtle)' }}>
                <span style={{ fontSize: '12px', fontWeight: 700, color: 'var(--text-dim)', textTransform: 'uppercase', marginRight: '8px' }}>
                  Required Skills:
                </span>
                {report.job.required_skills?.map((skill, i) => (
                  <span key={i} className="badge badge-skill" style={{ marginRight: '6px', fontSize: '10px' }}>
                    {skill}
                  </span>
                ))}
              </div>
            </div>

            {/* Candidate Summary Table */}
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px' }}>
                <thead>
                  <tr style={{ borderBottom: '2px solid var(--border-subtle)', textAlign: 'left', color: 'var(--text-dim)' }}>
                    <th style={{ padding: '10px 12px', width: '50px' }}>Rank</th>
                    <th style={{ padding: '10px 12px' }}>Candidate</th>
                    <th style={{ padding: '10px 12px' }}>Score</th>
                    <th style={{ padding: '10px 12px' }}>Recommendation</th>
                    <th style={{ padding: '10px 12px' }}>Matched Skills</th>
                    <th style={{ padding: '10px 12px' }}>AI Summary</th>
                  </tr>
                </thead>
                <tbody>
                  {report.ranked_candidates?.map((c) => {
                    const verdict = c.recruiter_feedback || c.recommendation;
                    return (
                      <tr key={c.rank} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                        <td style={{ padding: '12px', fontWeight: 800, fontFamily: 'var(--font-mono)' }}>
                          #{c.rank}
                        </td>
                        <td style={{ padding: '12px', color: '#ffffff', fontWeight: 700 }}>
                          {c.name}
                          <div style={{ fontSize: '11px', color: 'var(--text-muted)', fontWeight: 400 }}>
                            {c.experience_years} yrs exp
                          </div>
                        </td>
                        <td style={{ padding: '12px', fontWeight: 800, fontFamily: 'var(--font-mono)', color: c.overall_score >= 80 ? 'var(--accent-emerald)' : 'var(--accent-amber)' }}>
                          {c.overall_score}%
                        </td>
                        <td style={{ padding: '12px' }}>
                          <span className={`badge ${verdict === 'SHORTLIST' ? 'badge-shortlist' : verdict === 'REVIEW' ? 'badge-review' : 'badge-reject'}`}>
                            {verdict}
                          </span>
                        </td>
                        <td style={{ padding: '12px' }}>
                          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '3px', maxWidth: '200px' }}>
                            {c.matched_skills?.slice(0, 3).map((s, i) => (
                              <span key={i} className="badge badge-matched" style={{ fontSize: '9px' }}>
                                {s}
                              </span>
                            ))}
                          </div>
                        </td>
                        <td style={{ padding: '12px', color: '#cbd5e1', maxWidth: '260px', lineHeight: 1.4 }}>
                          {c.ai_summary}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            {/* Responsible AI Notice */}
            <div style={{
              marginTop: '28px',
              padding: '14px 18px',
              borderRadius: 'var(--radius-sm)',
              background: 'rgba(255, 255, 255, 0.03)',
              border: '1px solid var(--border-subtle)',
              fontSize: '11px',
              color: 'var(--text-dim)',
              lineHeight: 1.5
            }}>
              <strong>Responsible AI & Privacy Statement:</strong> This automated screening evaluation serves as a decision-support tool. It evaluates candidate background strictly against job-relevant requirements. Hiring decisions remain the responsibility of human recruiters.
            </div>

          </div>
        ) : null}

      </div>
    </div>
  );
}
