const BASE_URL = '/api';

export async function fetchJobs() {
  const res = await fetch(`${BASE_URL}/jobs`);
  if (!res.ok) throw new Error('Failed to fetch jobs');
  return res.json();
}

export async function createJob(jobData) {
  const res = await fetch(`${BASE_URL}/jobs`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(jobData),
  });
  if (!res.ok) throw new Error('Failed to create job');
  return res.json();
}

export async function deleteJob(jobId) {
  const res = await fetch(`${BASE_URL}/jobs/${jobId}`, {
    method: 'DELETE',
  });
  if (!res.ok) throw new Error('Failed to delete job');
  return true;
}

export async function uploadResumes(files) {
  const formData = new FormData();
  for (let i = 0; i < files.length; i++) {
    formData.append('files', files[i]);
  }
  const res = await fetch(`${BASE_URL}/resumes/upload`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to upload resumes');
  }
  return res.json();
}

export async function fetchCandidates() {
  const res = await fetch(`${BASE_URL}/resumes`);
  if (!res.ok) throw new Error('Failed to fetch candidates');
  return res.json();
}

export async function deleteCandidate(candidateId) {
  const res = await fetch(`${BASE_URL}/resumes/${candidateId}`, {
    method: 'DELETE',
  });
  if (!res.ok) throw new Error('Failed to delete candidate');
  return true;
}

export async function deleteScreening(screeningId) {
  const res = await fetch(`${BASE_URL}/screening/${screeningId}`, {
    method: 'DELETE',
  });
  if (!res.ok) throw new Error('Failed to delete screening result');
  return true;
}

export async function runScreening(jobId, weights = null) {
  const res = await fetch(`${BASE_URL}/screening/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ job_id: jobId, weights }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to run screening');
  }
  return res.json();
}

export async function fetchScreenings(jobId) {
  const res = await fetch(`${BASE_URL}/screening/job/${jobId}`);
  if (!res.ok) throw new Error('Failed to fetch screening results');
  return res.json();
}

export async function updateRecruiterFeedback(screeningId, feedback, notes = '') {
  const res = await fetch(`${BASE_URL}/screening/${screeningId}/feedback`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ recruiter_feedback: feedback, recruiter_notes: notes }),
  });
  if (!res.ok) throw new Error('Failed to update recruiter feedback');
  return res.json();
}

export async function compareCandidates(jobId, candidateIds) {
  const res = await fetch(`${BASE_URL}/screening/compare`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ job_id: jobId, candidate_ids: candidateIds }),
  });
  if (!res.ok) throw new Error('Failed to fetch candidate comparison');
  return res.json();
}

export async function fetchReport(jobId) {
  const res = await fetch(`${BASE_URL}/reports/summary/${jobId}`);
  if (!res.ok) throw new Error('Failed to fetch report summary');
  return res.json();
}

export async function seedDemoData() {
  const res = await fetch(`${BASE_URL}/seed/run-seed`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to seed demo data');
  return res.json();
}
