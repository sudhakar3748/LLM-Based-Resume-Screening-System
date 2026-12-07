import React from 'react';
import { Users, CheckCircle, Clock, Percent, Award } from 'lucide-react';

export default function StatsBar({
  screenings,
  activeFilter,
  onSelectFilter
}) {
  const total = screenings.length;
  const shortlisted = screenings.filter(s => (s.recruiter_feedback || s.recommendation) === 'SHORTLIST').length;
  const review = screenings.filter(s => (s.recruiter_feedback || s.recommendation) === 'REVIEW').length;
  const rejected = screenings.filter(s => (s.recruiter_feedback || s.recommendation) === 'REJECT').length;
  
  const avgScore = total > 0
    ? Math.round(screenings.reduce((sum, s) => sum + s.overall_score, 0) / total)
    : 0;

  const topMatch = total > 0
    ? Math.max(...screenings.map(s => s.overall_score))
    : 0;

  const cards = [
    { id: 'ALL', label: 'Total Candidates', value: total, icon: Users, color: 'var(--primary-light)', bg: 'rgba(99, 102, 241, 0.1)' },
    { id: 'SHORTLIST', label: 'Shortlisted', value: shortlisted, icon: CheckCircle, color: 'var(--accent-emerald)', bg: 'var(--accent-emerald-bg)' },
    { id: 'REVIEW', label: 'Under Review', value: review, icon: Clock, color: 'var(--accent-amber)', bg: 'var(--accent-amber-bg)' },
    { id: 'AVG', label: 'Average Score', value: `${avgScore}%`, icon: Percent, color: 'var(--accent-cyan)', bg: 'var(--accent-cyan-bg)' },
    { id: 'TOP', label: 'Top Candidate Fit', value: `${topMatch}%`, icon: Award, color: '#ec4899', bg: 'rgba(236, 72, 153, 0.1)' },
  ];

  return (
    <div style={{
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
      gap: '16px',
      marginBottom: '24px'
    }}>
      {cards.map((c) => {
        const Icon = c.icon;
        const isSelected = activeFilter === c.id;
        const isClickable = ['ALL', 'SHORTLIST', 'REVIEW'].includes(c.id);

        return (
          <div
            key={c.id}
            onClick={() => isClickable && onSelectFilter(c.id)}
            style={{
              background: isSelected ? 'var(--bg-card-hover)' : 'var(--bg-card)',
              border: `1px solid ${isSelected ? c.color : 'var(--border-subtle)'}`,
              borderRadius: 'var(--radius-md)',
              padding: '16px',
              display: 'flex',
              alignItems: 'center',
              gap: '14px',
              cursor: isClickable ? 'pointer' : 'default',
              transition: 'all var(--transition-fast)',
              boxShadow: isSelected ? `0 0 16px ${c.bg}` : 'var(--shadow-sm)',
            }}
          >
            <div style={{
              width: '42px',
              height: '42px',
              borderRadius: '10px',
              background: c.bg,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: c.color
            }}>
              <Icon size={20} />
            </div>
            <div>
              <div style={{ fontSize: '12px', color: 'var(--text-muted)', fontWeight: 600 }}>
                {c.label}
              </div>
              <div style={{ fontSize: '22px', fontWeight: 800, fontFamily: 'var(--font-mono)', color: '#ffffff' }}>
                {c.value}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
