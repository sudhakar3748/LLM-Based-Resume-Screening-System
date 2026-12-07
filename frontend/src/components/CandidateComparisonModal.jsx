import React, { useEffect, useState } from 'react';
import { X, Scale, CheckCircle2, AlertTriangle, Sparkles } from 'lucide-react';
import { compareCandidates } from '../services/api';

export default function CandidateComparisonModal({
  jobId,
  candidateIds,
  onClose
}) {
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function loadComparison() {
      if (!candidateIds || candidateIds.length < 2) return;
      setLoading(true);
      try {
        const data = await compareCandidates(jobId, candidateIds);
        setComparison(data);
      } catch (err) {
        setError(err.message || 'Comparison failed');
      } finally {
        setLoading(false);
      }
    }
    loadComparison();
  }, [jobId, candidateIds]);

  if (!candidateIds || candidateIds.length < 2) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '960px', padding: '32px' }}>
        
        {/* Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{
              width: '36px',
              height: '36px',
              borderRadius: '10px',
              background: 'rgba(99, 102, 241, 0.15)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--primary-light)'
            }}>
              <Scale size={20} />
            </div>
            <div>
              <h2 style={{ fontSize: '20px', fontWeight: 800, color: '#ffffff' }}>
                Candidate Side-by-Side Comparison
              </h2>
              <div style={{ fontSize: '13px', color: 'var(--text-muted)' }}>
                Comparing {candidateIds.length} candidates for: <strong>{comparison?.job_title}</strong>
              </div>
            </div>
          </div>

          <button
            onClick={onClose}
            style={{
              background: 'rgba(255, 255, 255, 0.06)',
              border: 'none',
              borderRadius: '50%',
              width: '34px',
              height: '34px',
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

        {loading ? (
          <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
            Loading comparative analysis...
          </div>
        ) : error ? (
          <div style={{ color: 'var(--accent-rose)', padding: '20px', textAlign: 'center' }}>
            {error}
          </div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid var(--border-subtle)' }}>
                  <th style={{ textAlign: 'left', padding: '12px 16px', color: 'var(--text-dim)', width: '200px' }}>
                    Criteria / Signal
                  </th>
                  {comparison?.candidates?.map((c) => (
                    <th key={c.id} style={{ textAlign: 'center', padding: '12px 16px', color: '#ffffff', fontSize: '15px' }}>
                      {c.name}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {/* Overall Score */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 700, color: 'var(--text-main)' }}>
                    Overall Match Score
                  </td>
                  {comparison?.candidates?.map((c) => (
                    <td key={c.id} style={{ textAlign: 'center', padding: '12px 16px' }}>
                      <span style={{
                        fontSize: '20px',
                        fontWeight: 900,
                        fontFamily: 'var(--font-mono)',
                        color: c.overall_score >= 80 ? 'var(--accent-emerald)' : c.overall_score >= 65 ? 'var(--accent-amber)' : 'var(--accent-rose)'
                      }}>
                        {c.overall_score}%
                      </span>
                    </td>
                  ))}
                </tr>

                {/* Recommendation */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 600, color: 'var(--text-muted)' }}>
                    Recruiter Verdict
                  </td>
                  {comparison?.candidates?.map((c) => {
                    const verdict = c.recruiter_feedback || c.recommendation;
                    return (
                      <td key={c.id} style={{ textAlign: 'center', padding: '12px 16px' }}>
                        <span className={`badge ${verdict === 'SHORTLIST' ? 'badge-shortlist' : verdict === 'REVIEW' ? 'badge-review' : 'badge-reject'}`}>
                          {verdict}
                        </span>
                      </td>
                    );
                  })}
                </tr>

                {/* Experience */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 600, color: 'var(--text-muted)' }}>
                    Years Experience
                  </td>
                  {comparison?.candidates?.map((c) => (
                    <td key={c.id} style={{ textAlign: 'center', padding: '12px 16px', color: '#ffffff', fontWeight: 700 }}>
                      {c.experience_years} Years
                    </td>
                  ))}
                </tr>

                {/* Education */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 600, color: 'var(--text-muted)' }}>
                    Education Level
                  </td>
                  {comparison?.candidates?.map((c) => (
                    <td key={c.id} style={{ textAlign: 'center', padding: '12px 16px', color: 'var(--text-main)' }}>
                      {c.education_level}
                    </td>
                  ))}
                </tr>

                {/* Skills Score */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 600, color: 'var(--text-muted)' }}>
                    Skills Score (40%)
                  </td>
                  {comparison?.candidates?.map((c) => (
                    <td key={c.id} style={{ textAlign: 'center', padding: '12px 16px', fontFamily: 'var(--font-mono)' }}>
                      {c.skills_score}%
                    </td>
                  ))}
                </tr>

                {/* Experience Score */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 600, color: 'var(--text-muted)' }}>
                    Experience Score (25%)
                  </td>
                  {comparison?.candidates?.map((c) => (
                    <td key={c.id} style={{ textAlign: 'center', padding: '12px 16px', fontFamily: 'var(--font-mono)' }}>
                      {c.experience_score}%
                    </td>
                  ))}
                </tr>

                {/* Semantic Cosine */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 600, color: 'var(--text-muted)' }}>
                    Semantic Cosine (10%)
                  </td>
                  {comparison?.candidates?.map((c) => (
                    <td key={c.id} style={{ textAlign: 'center', padding: '12px 16px', fontFamily: 'var(--font-mono)' }}>
                      {c.semantic_score}%
                    </td>
                  ))}
                </tr>

                {/* Matched Skills */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 600, color: 'var(--accent-emerald)' }}>
                    Matched Core Skills
                  </td>
                  {comparison?.candidates?.map((c) => (
                    <td key={c.id} style={{ padding: '12px 16px' }}>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', justifyContent: 'center' }}>
                        {c.matched_skills?.map((s, i) => (
                          <span key={i} className="badge badge-matched" style={{ fontSize: '10px' }}>
                            ✓ {s}
                          </span>
                        ))}
                      </div>
                    </td>
                  ))}
                </tr>

                {/* Missing Skills */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 600, color: 'var(--accent-amber)' }}>
                    Missing Skill Gaps
                  </td>
                  {comparison?.candidates?.map((c) => (
                    <td key={c.id} style={{ padding: '12px 16px' }}>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', justifyContent: 'center' }}>
                        {c.missing_skills?.length > 0 ? (
                          c.missing_skills.map((s, i) => (
                            <span key={i} className="badge badge-missing" style={{ fontSize: '10px' }}>
                              ⚠ {s}
                            </span>
                          ))
                        ) : (
                          <span style={{ color: 'var(--accent-emerald)', fontSize: '12px' }}>None</span>
                        )}
                      </div>
                    </td>
                  ))}
                </tr>

                {/* AI Summary */}
                <tr>
                  <td style={{ padding: '12px 16px', fontWeight: 600, color: 'var(--primary-light)' }}>
                    AI Summary
                  </td>
                  {comparison?.candidates?.map((c) => (
                    <td key={c.id} style={{ padding: '12px 16px', fontSize: '12px', lineHeight: 1.5, color: '#cbd5e1' }}>
                      {c.ai_summary}
                    </td>
                  ))}
                </tr>

              </tbody>
            </table>
          </div>
        )}

      </div>
    </div>
  );
}
