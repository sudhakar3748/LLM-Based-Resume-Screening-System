import React, { useState } from 'react';
import { Search, Filter, CheckCircle, AlertTriangle, XCircle, Sparkles, Scale, Mail, Briefcase, GraduationCap, Trash2 } from 'lucide-react';
import confetti from 'canvas-confetti';

export default function CandidateLeaderboard({
  screenings,
  activeFilter,
  onSelectCandidate,
  selectedForComparison,
  onToggleCompare,
  onUpdateFeedback,
  onDeleteCandidate,
}) {
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState('score'); // 'score' | 'experience'

  // Filter candidates based on search & active filter
  const filtered = screenings.filter((s) => {
    const verdict = (s.recruiter_feedback || s.recommendation).toUpperCase();
    if (activeFilter !== 'ALL' && activeFilter !== 'AVG' && activeFilter !== 'TOP') {
      if (verdict !== activeFilter) return false;
    }
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      const name = s.candidate?.name?.toLowerCase() || '';
      const skills = s.matched_skills?.join(' ').toLowerCase() || '';
      return name.includes(q) || skills.includes(q);
    }
    return true;
  });

  // Sort
  filtered.sort((a, b) => {
    if (sortBy === 'experience') {
      return (b.candidate?.experience_years || 0) - (a.candidate?.experience_years || 0);
    }
    return b.overall_score - a.overall_score;
  });

  const triggerConfetti = () => {
    try {
      confetti({
        particleCount: 50,
        spread: 60,
        origin: { y: 0.8 },
      });
    } catch (e) {}
  };

  const handleFeedbackChange = (screeningId, newVerdict) => {
    onUpdateFeedback(screeningId, newVerdict);
    if (newVerdict === 'SHORTLIST') {
      triggerConfetti();
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '24px' }}>
      
      {/* Header & Controls Bar */}
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        flexWrap: 'wrap',
        gap: '16px',
        marginBottom: '20px',
        borderBottom: '1px solid var(--border-subtle)',
        paddingBottom: '16px'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <h2 style={{ fontSize: '20px', fontWeight: 800, color: '#ffffff' }}>
            Screened Candidate Leaderboard
          </h2>
          <span style={{
            background: 'var(--bg-surface-elevated)',
            color: 'var(--primary-light)',
            padding: '2px 8px',
            borderRadius: 'var(--radius-full)',
            fontSize: '12px',
            fontFamily: 'var(--font-mono)',
            fontWeight: 700
          }}>
            {filtered.length} Ranked
          </span>
        </div>

        {/* Search & Sort Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
          
          {/* Search Box */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: 'var(--bg-surface-elevated)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '6px 12px',
            width: '240px'
          }}>
            <Search size={15} color="var(--text-dim)" />
            <input
              type="text"
              placeholder="Search name or skills..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              style={{
                background: 'transparent',
                border: 'none',
                outline: 'none',
                color: 'var(--text-main)',
                fontSize: '13px',
                width: '100%'
              }}
            />
          </div>

          {/* Sort Selector */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            background: 'var(--bg-surface-elevated)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '6px 12px',
            fontSize: '13px',
            color: 'var(--text-muted)'
          }}>
            <span>Sort:</span>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              style={{
                background: 'transparent',
                border: 'none',
                outline: 'none',
                color: 'var(--text-main)',
                fontSize: '13px',
                fontWeight: 600,
                cursor: 'pointer'
              }}
            >
              <option value="score" style={{ background: '#101522' }}>Overall Match Score</option>
              <option value="experience" style={{ background: '#101522' }}>Years of Experience</option>
            </select>
          </div>

        </div>
      </div>

      {/* Candidate List Cards */}
      {filtered.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '48px 20px', color: 'var(--text-muted)' }}>
          <div style={{ fontSize: '16px', fontWeight: 600, marginBottom: '6px' }}>No candidates found</div>
          <div style={{ fontSize: '13px' }}>Click "Run AI Screening" or adjust your search filter.</div>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          {filtered.map((s, index) => {
            const currentVerdict = s.recruiter_feedback || s.recommendation;
            const isShortlist = currentVerdict === 'SHORTLIST';
            const isReview = currentVerdict === 'REVIEW';
            const isReject = currentVerdict === 'REJECT';
            const isCompared = selectedForComparison.includes(s.candidate_id);

            // Rank visual treatment for top 3
            const rank = index + 1;
            const rankBg = rank === 1
              ? 'linear-gradient(135deg, #f59e0b, #d97706)'
              : rank === 2
              ? 'linear-gradient(135deg, #94a3b8, #64748b)'
              : rank === 3
              ? 'linear-gradient(135deg, #b45309, #78350f)'
              : 'rgba(255, 255, 255, 0.08)';

            return (
              <div
                key={s.id}
                style={{
                  background: 'var(--bg-surface)',
                  border: `1px solid ${isShortlist ? 'rgba(16, 185, 129, 0.25)' : 'var(--border-subtle)'}`,
                  borderRadius: 'var(--radius-md)',
                  padding: '18px 20px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: '20px',
                  flexWrap: 'wrap',
                  transition: 'all var(--transition-normal)',
                  boxShadow: isShortlist ? '0 4px 20px rgba(16, 185, 129, 0.08)' : 'none'
                }}
              >
                {/* Left: Rank + Info */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '16px', minWidth: '280px', flex: '1 1 320px' }}>
                  
                  {/* Rank Badge */}
                  <div style={{
                    width: '36px',
                    height: '36px',
                    borderRadius: '10px',
                    background: rankBg,
                    color: '#ffffff',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 800,
                    fontSize: '14px',
                    fontFamily: 'var(--font-mono)',
                    flexShrink: 0
                  }}>
                    #{rank}
                  </div>

                  {/* Candidate Details */}
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
                      <span
                        onClick={() => onSelectCandidate(s)}
                        style={{
                          fontSize: '17px',
                          fontWeight: 800,
                          color: '#ffffff',
                          cursor: 'pointer',
                          letterSpacing: '-0.01em'
                        }}
                        onMouseOver={(e) => e.currentTarget.style.color = 'var(--primary-light)'}
                        onMouseOut={(e) => e.currentTarget.style.color = '#ffffff'}
                      >
                        {s.candidate?.name}
                      </span>

                      {/* Status Tag */}
                      <span className={`badge ${isShortlist ? 'badge-shortlist' : isReview ? 'badge-review' : 'badge-reject'}`}>
                        {currentVerdict}
                      </span>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '14px', fontSize: '12px', color: 'var(--text-muted)' }}>
                      <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                        <Briefcase size={12} color="var(--primary-light)" /> {s.candidate?.experience_years} yrs exp
                      </span>
                      <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                        <GraduationCap size={12} color="var(--accent-cyan)" /> {s.candidate?.education_level}
                      </span>
                      {s.candidate?.email && (
                        <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                          <Mail size={12} /> {s.candidate?.email}
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                {/* Middle: Matched vs Missing Skills */}
                <div style={{ flex: '2 1 360px' }}>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '5px', marginBottom: '6px' }}>
                    {s.matched_skills?.slice(0, 4).map((m, i) => (
                      <span key={i} className="badge badge-matched" title="Verified Skill">
                        ✓ {m}
                      </span>
                    ))}
                    {s.matched_skills?.length > 4 && (
                      <span style={{ fontSize: '11px', color: 'var(--text-dim)', alignSelf: 'center' }}>
                        +{s.matched_skills.length - 4} more
                      </span>
                    )}
                  </div>
                  {s.missing_skills?.length > 0 && (
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '5px' }}>
                      {s.missing_skills.slice(0, 2).map((m, i) => (
                        <span key={i} className="badge badge-missing" title="Skill Gap">
                          ⚠ {m}
                        </span>
                      ))}
                      {s.missing_skills.length > 2 && (
                        <span style={{ fontSize: '11px', color: 'var(--accent-amber)', alignSelf: 'center' }}>
                          +{s.missing_skills.length - 2} gap(s)
                        </span>
                      )}
                    </div>
                  )}
                </div>

                {/* Right: Score Gauge & Actions */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '18px', flexShrink: 0 }}>
                  
                  {/* Overall Score Circle */}
                  <div style={{ textAlign: 'right' }}>
                    <div style={{
                      fontSize: '26px',
                      fontWeight: 800,
                      fontFamily: 'var(--font-mono)',
                      color: isShortlist ? 'var(--accent-emerald)' : isReview ? 'var(--accent-amber)' : 'var(--accent-rose)'
                    }}>
                      {s.overall_score}%
                    </div>
                    <div style={{ fontSize: '10px', fontWeight: 700, color: 'var(--text-dim)', textTransform: 'uppercase' }}>
                      Match Score
                    </div>
                  </div>

                  {/* Recruiter Decision Dropdown */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    <select
                      value={currentVerdict}
                      onChange={(e) => handleFeedbackChange(s.id, e.target.value)}
                      style={{
                        background: 'var(--bg-surface-elevated)',
                        color: 'var(--text-main)',
                        border: '1px solid var(--border-subtle)',
                        borderRadius: 'var(--radius-sm)',
                        padding: '5px 8px',
                        fontSize: '12px',
                        fontWeight: 600,
                        cursor: 'pointer',
                        outline: 'none'
                      }}
                    >
                      <option value="SHORTLIST">SHORTLIST</option>
                      <option value="REVIEW">REVIEW</option>
                      <option value="REJECT">REJECT</option>
                    </select>

                    <button
                      className="btn btn-primary btn-sm"
                      onClick={() => onSelectCandidate(s)}
                      style={{ fontSize: '11px', padding: '5px 10px' }}
                    >
                      <Sparkles size={12} /> AI Insights
                    </button>
                  </div>

                  {/* Compare Toggle */}
                  <div
                    onClick={() => onToggleCompare(s.candidate_id)}
                    title="Compare candidates side-by-side"
                    style={{
                      cursor: 'pointer',
                      padding: '8px',
                      borderRadius: 'var(--radius-sm)',
                      background: isCompared ? 'rgba(99, 102, 241, 0.2)' : 'transparent',
                      border: `1px solid ${isCompared ? 'var(--primary)' : 'var(--border-subtle)'}`,
                      color: isCompared ? 'var(--primary-light)' : 'var(--text-dim)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}
                  >
                    <Scale size={16} />
                  </div>

                  {/* Remove / Delete Candidate Button */}
                  {onDeleteCandidate && (
                    <div
                      onClick={(e) => {
                        e.stopPropagation();
                        onDeleteCandidate(s.candidate_id, s.candidate?.name);
                      }}
                      title="Remove candidate from system"
                      style={{
                        cursor: 'pointer',
                        padding: '8px',
                        borderRadius: 'var(--radius-sm)',
                        background: 'rgba(239, 68, 68, 0.08)',
                        border: '1px solid rgba(239, 68, 68, 0.25)',
                        color: 'var(--accent-rose, #f87171)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        transition: 'all 0.2s ease'
                      }}
                      onMouseOver={(e) => {
                        e.currentTarget.style.background = 'rgba(239, 68, 68, 0.22)';
                        e.currentTarget.style.borderColor = 'rgba(239, 68, 68, 0.6)';
                      }}
                      onMouseOut={(e) => {
                        e.currentTarget.style.background = 'rgba(239, 68, 68, 0.08)';
                        e.currentTarget.style.borderColor = 'rgba(239, 68, 68, 0.25)';
                      }}
                    >
                      <Trash2 size={16} />
                    </div>
                  )}

                </div>

              </div>
            );
          })}
        </div>
      )}

    </div>
  );
}
