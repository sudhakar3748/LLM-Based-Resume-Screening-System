import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import JobHeaderCard from './components/JobHeaderCard';
import StatsBar from './components/StatsBar';
import ResumeUploader from './components/ResumeUploader';
import CandidateLeaderboard from './components/CandidateLeaderboard';
import CandidateDetailModal from './components/CandidateDetailModal';
import CandidateComparisonModal from './components/CandidateComparisonModal';
import NewJobModal from './components/NewJobModal';
import ReportModal from './components/ReportModal';
import { Scale, Sparkles } from 'lucide-react';
import {
  fetchJobs,
  fetchScreenings,
  runScreening,
  updateRecruiterFeedback,
  deleteCandidate,
  seedDemoData,
} from './services/api';

export default function App() {
  const [jobs, setJobs] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState(null);
  const [screenings, setScreenings] = useState([]);
  const [activeFilter, setActiveFilter] = useState('ALL');
  
  // Modals state
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [selectedForComparison, setSelectedForComparison] = useState([]);
  const [showComparisonModal, setShowComparisonModal] = useState(false);
  const [showNewJobModal, setShowNewJobModal] = useState(false);
  const [showReportModal, setShowReportModal] = useState(false);

  // Loading states
  const [loading, setLoading] = useState(true);
  const [isScreening, setIsScreening] = useState(false);
  const [isSeeding, setIsSeeding] = useState(false);

  // Configurable weights
  const [weights, setWeights] = useState({
    skills_weight: 0.40,
    experience_weight: 0.25,
    education_weight: 0.15,
    projects_weight: 0.10,
    semantic_weight: 0.10,
  });

  // Initial load
  useEffect(() => {
    async function init() {
      setLoading(true);
      try {
        const jobsList = await fetchJobs();
        setJobs(jobsList);
        if (jobsList.length > 0) {
          const firstJobId = jobsList[0].id;
          setSelectedJobId(firstJobId);
          await loadScreeningsForJob(firstJobId);
        }
      } catch (err) {
        console.error('Initialization error:', err);
      } finally {
        setLoading(false);
      }
    }
    init();
  }, []);

  const loadScreeningsForJob = async (jobId) => {
    try {
      let results = await fetchScreenings(jobId);
      if (results.length === 0) {
        // Auto-run screening if candidates exist
        try {
          results = await runScreening(jobId, weights);
        } catch (e) {
          console.log('No existing candidates to screen yet.');
        }
      }
      setScreenings(results);
    } catch (err) {
      console.error('Error fetching screenings:', err);
    }
  };

  const handleSelectJob = async (jobId) => {
    setSelectedJobId(jobId);
    setSelectedForComparison([]);
    await loadScreeningsForJob(jobId);
  };

  const handleRunScreening = async () => {
    if (!selectedJobId) return;
    setIsScreening(true);
    try {
      const results = await runScreening(selectedJobId, weights);
      setScreenings(results);
    } catch (err) {
      alert(err.message || 'Screening failed. Ensure resumes have been uploaded.');
    } finally {
      setIsScreening(false);
    }
  };

  const handleUpdateFeedback = async (screeningId, newVerdict, notes = '') => {
    try {
      const updated = await updateRecruiterFeedback(screeningId, newVerdict, notes);
      setScreenings(prev => prev.map(s => s.id === screeningId ? { ...s, ...updated } : s));
      if (selectedCandidate && selectedCandidate.id === screeningId) {
        setSelectedCandidate(prev => ({ ...prev, ...updated }));
      }
    } catch (err) {
      console.error('Feedback update error:', err);
    }
  };

  const handleDeleteCandidate = async (candidateId, candidateName) => {
    const label = candidateName ? `"${candidateName}"` : 'this candidate';
    if (!window.confirm(`Are you sure you want to remove ${label} from the screening system? This will delete their profile and screening scores.`)) {
      return;
    }
    try {
      await deleteCandidate(candidateId);
      setScreenings(prev => prev.filter(s => s.candidate_id !== candidateId));
      setSelectedForComparison(prev => prev.filter(id => id !== candidateId));
      if (selectedCandidate && selectedCandidate.candidate_id === candidateId) {
        setSelectedCandidate(null);
      }
    } catch (err) {
      alert(err.message || 'Failed to remove candidate');
    }
  };

  const handleToggleCompare = (candidateId) => {
    setSelectedForComparison(prev => {
      if (prev.includes(candidateId)) {
        return prev.filter(id => id !== candidateId);
      } else {
        if (prev.length >= 4) {
          alert('You can compare a maximum of 4 candidates at once.');
          return prev;
        }
        return [...prev, candidateId];
      }
    });
  };

  const handleSeedDemo = async () => {
    setIsSeeding(true);
    try {
      await seedDemoData();
      const jobsList = await fetchJobs();
      setJobs(jobsList);
      if (jobsList.length > 0) {
        const targetJobId = selectedJobId || jobsList[0].id;
        setSelectedJobId(targetJobId);
        const results = await runScreening(targetJobId, weights);
        setScreenings(results);
      }
    } catch (err) {
      console.error('Seed demo error:', err);
    } finally {
      setIsSeeding(false);
    }
  };

  const handleUploadComplete = async () => {
    if (selectedJobId) {
      await handleRunScreening();
    }
  };

  const activeJob = jobs.find(j => j.id === selectedJobId);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      
      {/* Top Navbar */}
      <Navbar
        jobs={jobs}
        selectedJobId={selectedJobId}
        onSelectJob={handleSelectJob}
        onOpenNewJobModal={() => setShowNewJobModal(true)}
        onOpenReportModal={() => setShowReportModal(true)}
        onSeedDemo={handleSeedDemo}
        isSeeding={isSeeding}
      />

      {/* Main Content Area */}
      <main className="container" style={{ flex: 1, padding: '32px 24px 60px' }}>
        
        {loading ? (
          <div style={{ textAlign: 'center', padding: '100px 20px', color: 'var(--text-muted)' }}>
            <div style={{ fontSize: '20px', fontWeight: 700, color: '#ffffff', marginBottom: '8px' }}>
              Initializing Recruitment Platform...
            </div>
            <div style={{ fontSize: '14px' }}>Loading semantic match models and database records.</div>
          </div>
        ) : (
          <>
            {/* Active Job Requisition Header */}
            <JobHeaderCard
              job={activeJob}
              onRunScreening={handleRunScreening}
              isScreening={isScreening}
              weights={weights}
              onUpdateWeights={setWeights}
            />

            {/* Quick Metrics Bar */}
            <StatsBar
              screenings={screenings}
              activeFilter={activeFilter}
              onSelectFilter={setActiveFilter}
            />

            {/* Batch Resume Uploader */}
            <ResumeUploader onUploadComplete={handleUploadComplete} />

            {/* Ranked Candidate Leaderboard */}
            <CandidateLeaderboard
              screenings={screenings}
              activeFilter={activeFilter}
              onSelectCandidate={setSelectedCandidate}
              selectedForComparison={selectedForComparison}
              onToggleCompare={handleToggleCompare}
              onUpdateFeedback={handleUpdateFeedback}
              onDeleteCandidate={handleDeleteCandidate}
            />
          </>
        )}

      </main>

      {/* Floating Comparison Drawer Button */}
      {selectedForComparison.length >= 2 && (
        <div style={{
          position: 'fixed',
          bottom: '24px',
          right: '24px',
          zIndex: 90,
          background: 'var(--primary-gradient)',
          borderRadius: 'var(--radius-full)',
          padding: '12px 24px',
          boxShadow: '0 8px 32px rgba(99, 102, 241, 0.6)',
          display: 'flex',
          alignItems: 'center',
          gap: '12px',
          color: '#ffffff',
          fontWeight: 700,
          cursor: 'pointer',
          animation: 'slideUp 0.3s ease'
        }}
        onClick={() => setShowComparisonModal(true)}
        >
          <Scale size={20} />
          <span>Compare {selectedForComparison.length} Candidates</span>
          <span style={{
            background: 'rgba(255, 255, 255, 0.25)',
            borderRadius: 'var(--radius-full)',
            padding: '2px 8px',
            fontSize: '12px'
          }}>
            Launch Matrix
          </span>
        </div>
      )}

      {/* Candidate Detail Modal */}
      {selectedCandidate && (
        <CandidateDetailModal
          screening={selectedCandidate}
          onClose={() => setSelectedCandidate(null)}
          onUpdateFeedback={handleUpdateFeedback}
          onDeleteCandidate={handleDeleteCandidate}
        />
      )}

      {/* Candidate Comparison Modal */}
      {showComparisonModal && (
        <CandidateComparisonModal
          jobId={selectedJobId}
          candidateIds={selectedForComparison}
          onClose={() => setShowComparisonModal(false)}
        />
      )}

      {/* New Job Modal */}
      {showNewJobModal && (
        <NewJobModal
          onClose={() => setShowNewJobModal(false)}
          onJobCreated={(newJob) => {
            setJobs(prev => [newJob, ...prev]);
            setSelectedJobId(newJob.id);
            loadScreeningsForJob(newJob.id);
          }}
        />
      )}

      {/* Report Modal */}
      {showReportModal && (
        <ReportModal
          jobId={selectedJobId}
          onClose={() => setShowReportModal(false)}
        />
      )}

      {/* Footer */}
      <footer style={{
        borderTop: '1px solid var(--border-subtle)',
        padding: '20px 0',
        textAlign: 'center',
        fontSize: '12px',
        color: 'var(--text-dim)',
        background: 'rgba(9, 12, 19, 0.95)'
      }}>
        <div className="container">
          LLM-Based Resume Screening System • Transparent Multi-Signal Scoring • Human-in-the-Loop AI Recruitment
        </div>
      </footer>

    </div>
  );
}
