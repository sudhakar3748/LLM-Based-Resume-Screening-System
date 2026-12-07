import React, { useState } from 'react';
import { X, Sparkles, CheckCircle2, AlertTriangle, HelpCircle, Save, Briefcase, GraduationCap, Mail, Phone, FileText, Trash2 } from 'lucide-react';
import confetti from 'canvas-confetti';

export default function CandidateDetailModal({
  screening,
  onClose,
  onUpdateFeedback,
  onDeleteCandidate,
}) {
  if (!screening) return null;

  const [verdict, setVerdict] = useState(screening.recruiter_feedback || screening.recommendation);
  const [notes, setNotes] = useState(screening.recruiter_notes || '');
  const [saving, setSaving] = useState(false);
  const [savedSuccess, setSavedSuccess] = useState(false);

  const candidate = screening.candidate || {};

  const handleSave = async () => {
    setSaving(true);
    await onUpdateFeedback(screening.id, verdict, notes);
    setSaving(false);
    setSavedSuccess(true);
    if (verdict === 'SHORTLIST') {
      try {
        confetti({ particleCount: 60, spread: 70, origin: { y: 0.6 } });
      } catch (e) {}
    }
    setTimeout(() => setSavedSuccess(false), 3000);
  };

  const dimensions = [
    { label: 'Core Skills Match', score: screening.skills_score, weight: '40%', color: 'var(--primary-light)' },
    { label: 'Experience Depth', score: screening.experience_score, weight: '25%', color: 'var(--accent-emerald)' },
    { label: 'Education Level', score: screening.education_score, weight: '15%', color: 'var(--accent-cyan)' },
    { label: 'Projects & Practicality', score: screening.projects_score, weight: '10%', color: '#ec4899' },
    { label: 'Semantic Cosine Match', score: screening.semantic_score, weight: '10%', color: 'var(--accent-amber)' },
  ];

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ padding: '32px', maxWidth: '820px' }}>
        
        {/* Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '24px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
              <h2 style={{ fontSize: '24px', fontWeight: 800, color: '#ffffff' }}>
                {candidate.name}
              </h2>
              <span className={`badge ${verdict === 'SHORTLIST' ? 'badge-shortlist' : verdict === 'REVIEW' ? 'badge-review' : 'badge-reject'}`}>
                {verdict}
              </span>
            </div>
            <div style={{ display: 'flex', gap: '16px', fontSize: '13px', color: 'var(--text-muted)', flexWrap: 'wrap' }}>
              <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                <Briefcase size={13} color="var(--primary-light)" /> {candidate.experience_years} Years Experience
              </span>
              <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                <GraduationCap size={13} color="var(--accent-cyan)" /> {candidate.education_level}
              </span>
              {candidate.email && (
                <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <Mail size={13} /> {candidate.email}
                </span>
              )}
              {candidate.phone && (
                <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <Phone size={13} /> {candidate.phone}
                </span>
              )}
            </div>
          </div>

          <button
            onClick={onClose}
            style={{
              background: 'rgba(255, 255, 255, 0.06)',
              border: 'none',
              borderRadius: '50%',
              width: '36px',
              height: '36px',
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

        {/* Overall Score & Multi-signal Breakdown */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
          gap: '20px',
          background: 'var(--bg-surface-elevated)',
          border: '1px solid var(--border-subtle)',
          borderRadius: 'var(--radius-md)',
          padding: '20px',
          marginBottom: '24px'
        }}>
          {/* Big Score Box */}
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', borderRight: '1px solid var(--border-subtle)', paddingRight: '20px' }}>
            <div style={{
              fontSize: '48px',
              fontWeight: 900,
              fontFamily: 'var(--font-mono)',
              lineHeight: 1,
              color: verdict === 'SHORTLIST' ? 'var(--accent-emerald)' : verdict === 'REVIEW' ? 'var(--accent-amber)' : 'var(--accent-rose)'
            }}>
              {screening.overall_score}%
            </div>
            <div style={{ fontSize: '12px', fontWeight: 700, color: 'var(--text-dim)', textTransform: 'uppercase', marginTop: '6px' }}>
              Composite Match Score
            </div>
          </div>

          {/* Dimension Progress Bars */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {dimensions.map((d, i) => (
              <div key={i}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '3px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>{d.label} <small>({d.weight})</small></span>
                  <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: '#ffffff' }}>{d.score}%</span>
                </div>
                <div style={{ width: '100%', height: '6px', background: 'rgba(255, 255, 255, 0.08)', borderRadius: '999px', overflow: 'hidden' }}>
                  <div style={{ width: `${d.score}%`, height: '100%', background: d.color, borderRadius: '999px', transition: 'width 0.4s ease' }}></div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* AI Executive Summary Card */}
        <div style={{
          background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.05) 100%)',
          border: '1px solid rgba(99, 102, 241, 0.3)',
          borderRadius: 'var(--radius-md)',
          padding: '20px',
          marginBottom: '24px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--primary-light)', fontWeight: 700, fontSize: '14px', marginBottom: '8px' }}>
            <Sparkles size={16} /> AI Executive Screening Summary
          </div>
          <p style={{ fontSize: '14px', lineHeight: 1.6, color: '#f1f5f9' }}>
            {screening.ai_summary || "The candidate shows balanced alignment across required technologies and experience."}
          </p>
        </div>

        {/* Strengths & Gaps Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '20px', marginBottom: '24px' }}>
          
          {/* Strengths */}
          <div style={{ background: 'var(--bg-surface-elevated)', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', padding: '16px' }}>
            <div style={{ fontSize: '13px', fontWeight: 700, color: 'var(--accent-emerald)', marginBottom: '10px', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <CheckCircle2 size={16} /> Key Strengths
            </div>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {screening.strengths?.map((str, i) => (
                <li key={i} style={{ fontSize: '13px', color: 'var(--text-main)', display: 'flex', gap: '8px', alignItems: 'flex-start' }}>
                  <span style={{ color: 'var(--accent-emerald)', flexShrink: 0 }}>✓</span>
                  <span>{str}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Gaps */}
          <div style={{ background: 'var(--bg-surface-elevated)', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', padding: '16px' }}>
            <div style={{ fontSize: '13px', fontWeight: 700, color: 'var(--accent-amber)', marginBottom: '10px', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <AlertTriangle size={16} /> Potential Gaps & Verification Areas
            </div>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {screening.gaps?.map((gap, i) => (
                <li key={i} style={{ fontSize: '13px', color: 'var(--text-main)', display: 'flex', gap: '8px', alignItems: 'flex-start' }}>
                  <span style={{ color: 'var(--accent-amber)', flexShrink: 0 }}>⚠</span>
                  <span>{gap}</span>
                </li>
              ))}
            </ul>
          </div>

        </div>

        {/* Suggested Recruiter Interview Questions */}
        <div style={{ background: 'var(--bg-surface-elevated)', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', padding: '16px', marginBottom: '24px' }}>
          <div style={{ fontSize: '13px', fontWeight: 700, color: 'var(--accent-cyan)', marginBottom: '10px', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <HelpCircle size={16} /> Recommended Interview Probing Questions
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {screening.interview_questions && screening.interview_questions.length > 0 ? (
              screening.interview_questions.map((q, i) => (
                <div key={i} style={{ fontSize: '13px', color: '#cbd5e1', background: 'rgba(0,0,0,0.2)', padding: '8px 12px', borderRadius: '6px' }}>
                  <strong>Q{i+1}:</strong> {q}
                </div>
              ))
            ) : (
              <div style={{ fontSize: '13px', color: '#cbd5e1', background: 'rgba(0,0,0,0.2)', padding: '8px 12px', borderRadius: '6px' }}>
                <strong>Q1:</strong> Can you describe the architectural decisions and trade-offs you made when building your recent production systems?
              </div>
            )}
          </div>
        </div>

        {/* Recruiter Review Decision Section */}
        <div style={{
          borderTop: '1px solid var(--border-subtle)',
          paddingTop: '20px',
          display: 'flex',
          flexDirection: 'column',
          gap: '14px'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
            <div style={{ fontSize: '14px', fontWeight: 700, color: '#ffffff' }}>
              Human Recruiter Decision (Human-in-the-Loop)
            </div>
            <div style={{ display: 'flex', gap: '8px' }}>
              {['SHORTLIST', 'REVIEW', 'REJECT'].map((opt) => (
                <button
                  key={opt}
                  type="button"
                  onClick={() => setVerdict(opt)}
                  style={{
                    padding: '6px 14px',
                    borderRadius: 'var(--radius-sm)',
                    fontSize: '12px',
                    fontWeight: 700,
                    cursor: 'pointer',
                    transition: 'all 0.15s ease',
                    background: verdict === opt
                      ? opt === 'SHORTLIST' ? 'var(--accent-emerald)' : opt === 'REVIEW' ? 'var(--accent-amber)' : 'var(--accent-rose)'
                      : 'var(--bg-surface-elevated)',
                    color: verdict === opt ? '#ffffff' : 'var(--text-muted)',
                    border: `1px solid ${verdict === opt ? 'transparent' : 'var(--border-subtle)'}`
                  }}
                >
                  {opt}
                </button>
              ))}
            </div>
          </div>

          <textarea
            placeholder="Add recruiter notes, interview feedback, or specific observations here..."
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            rows={3}
            style={{
              width: '100%',
              background: 'var(--bg-surface-elevated)',
              border: '1px solid var(--border-subtle)',
              borderRadius: 'var(--radius-md)',
              padding: '12px',
              color: 'var(--text-main)',
              fontSize: '13px',
              outline: 'none',
              resize: 'vertical'
            }}
          />

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px' }}>
            {onDeleteCandidate ? (
              <button
                type="button"
                className="btn btn-outline btn-sm"
                onClick={() => {
                  onClose();
                  onDeleteCandidate(candidate.id, candidate.name);
                }}
                style={{
                  color: 'var(--accent-rose, #f87171)',
                  borderColor: 'rgba(239, 68, 68, 0.3)',
                  background: 'rgba(239, 68, 68, 0.08)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px'
                }}
              >
                <Trash2 size={14} /> Remove Candidate
              </button>
            ) : <div />}

            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              {savedSuccess && (
                <span style={{ fontSize: '13px', color: 'var(--accent-emerald)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <CheckCircle2 size={15} /> Feedback Saved!
                </span>
              )}
              <button
                className="btn btn-primary btn-sm"
                onClick={handleSave}
                disabled={saving}
              >
                <Save size={14} /> {saving ? 'Saving...' : 'Save Recruiter Verdict'}
              </button>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
