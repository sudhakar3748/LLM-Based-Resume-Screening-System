import React, { useState } from 'react';
import { Layers, Award, Clock, Sliders, Play, CheckCircle2 } from 'lucide-react';

export default function JobHeaderCard({
  job,
  onRunScreening,
  isScreening,
  weights,
  onUpdateWeights,
}) {
  const [showWeights, setShowWeights] = useState(false);

  if (!job) return null;

  return (
    <div className="glass-panel" style={{ padding: '24px', marginBottom: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '20px' }}>
        
        {/* Job Info */}
        <div style={{ flex: '1 1 500px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
            <span style={{
              background: 'rgba(99, 102, 241, 0.15)',
              color: 'var(--primary-light)',
              padding: '4px 10px',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: 600,
              textTransform: 'uppercase'
            }}>
              {job.department}
            </span>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px', color: 'var(--text-muted)' }}>
              <Clock size={14} /> {job.min_experience_years}+ Years Experience Required
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px', color: 'var(--text-muted)' }}>
              <Award size={14} /> {job.education_requirement}
            </div>
          </div>

          <h1 style={{ fontSize: '26px', fontWeight: 800, marginBottom: '14px', color: '#ffffff' }}>
            {job.title}
          </h1>

          {/* Required Skills Badges */}
          <div style={{ marginBottom: '12px' }}>
            <div style={{ fontSize: '12px', fontWeight: 700, color: 'var(--text-dim)', textTransform: 'uppercase', marginBottom: '6px' }}>
              Required Core Skills ({job.required_skills?.length || 0})
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
              {job.required_skills?.map((skill, i) => (
                <span key={i} className="badge badge-skill" style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                  <CheckCircle2 size={11} color="var(--primary-light)" /> {skill}
                </span>
              ))}
            </div>
          </div>

          {/* Preferred Skills */}
          {job.preferred_skills?.length > 0 && (
            <div>
              <div style={{ fontSize: '12px', fontWeight: 700, color: 'var(--text-dim)', textTransform: 'uppercase', marginBottom: '6px' }}>
                Preferred / Nice to Have ({job.preferred_skills.length})
              </div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                {job.preferred_skills.map((skill, i) => (
                  <span key={i} style={{
                    background: 'rgba(255, 255, 255, 0.05)',
                    color: 'var(--text-muted)',
                    border: '1px solid var(--border-subtle)',
                    fontSize: '11px',
                    padding: '2px 8px',
                    borderRadius: '6px'
                  }}>
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Screening Execution & Weights Controls */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', alignItems: 'flex-end' }}>
          <div style={{ display: 'flex', gap: '10px' }}>
            <button
              id="weights-toggle-btn"
              className="btn btn-secondary btn-sm"
              onClick={() => setShowWeights(!showWeights)}
              title="Customize evaluation scoring weights"
            >
              <Sliders size={14} /> Weights {showWeights ? '▲' : '▼'}
            </button>

            <button
              id="run-screening-btn"
              className="btn btn-primary"
              onClick={onRunScreening}
              disabled={isScreening}
            >
              <Play size={16} fill="currentColor" />
              {isScreening ? 'Screening Resumes...' : 'Run AI Screening'}
            </button>
          </div>

          {/* Weights Configuration Drawer */}
          {showWeights && (
            <div style={{
              background: 'var(--bg-surface)',
              border: '1px solid var(--border-subtle)',
              borderRadius: 'var(--radius-md)',
              padding: '16px',
              width: '320px',
              boxShadow: 'var(--shadow-md)',
              fontSize: '12px'
            }}>
              <div style={{ fontWeight: 700, marginBottom: '10px', display: 'flex', justifyContent: 'space-between' }}>
                <span>Scoring Weights Allocation</span>
                <span style={{ color: 'var(--primary-light)' }}>Total: 100%</span>
              </div>
              
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span>Skills Match ({Math.round(weights.skills_weight * 100)}%)</span>
                  <input
                    type="range" min="0" max="1" step="0.05"
                    value={weights.skills_weight}
                    onChange={(e) => onUpdateWeights({ ...weights, skills_weight: parseFloat(e.target.value) })}
                    style={{ width: '120px' }}
                  />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span>Experience ({Math.round(weights.experience_weight * 100)}%)</span>
                  <input
                    type="range" min="0" max="1" step="0.05"
                    value={weights.experience_weight}
                    onChange={(e) => onUpdateWeights({ ...weights, experience_weight: parseFloat(e.target.value) })}
                    style={{ width: '120px' }}
                  />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span>Education ({Math.round(weights.education_weight * 100)}%)</span>
                  <input
                    type="range" min="0" max="1" step="0.05"
                    value={weights.education_weight}
                    onChange={(e) => onUpdateWeights({ ...weights, education_weight: parseFloat(e.target.value) })}
                    style={{ width: '120px' }}
                  />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span>Projects ({Math.round(weights.projects_weight * 100)}%)</span>
                  <input
                    type="range" min="0" max="1" step="0.05"
                    value={weights.projects_weight}
                    onChange={(e) => onUpdateWeights({ ...weights, projects_weight: parseFloat(e.target.value) })}
                    style={{ width: '120px' }}
                  />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span>Semantic Cosine ({Math.round(weights.semantic_weight * 100)}%)</span>
                  <input
                    type="range" min="0" max="1" step="0.05"
                    value={weights.semantic_weight}
                    onChange={(e) => onUpdateWeights({ ...weights, semantic_weight: parseFloat(e.target.value) })}
                    style={{ width: '120px' }}
                  />
                </div>
              </div>
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
