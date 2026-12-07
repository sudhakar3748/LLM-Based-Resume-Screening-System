import React, { useState, useRef } from 'react';
import { UploadCloud, File, Check, X, AlertCircle } from 'lucide-react';
import { uploadResumes } from '../services/api';

export default function ResumeUploader({ onUploadComplete }) {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);
  const [uploadSuccess, setUploadSuccess] = useState(false);
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFiles(Array.from(e.dataTransfer.files));
    }
  };

  const handleFileInput = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFiles(Array.from(e.target.files));
    }
  };

  const handleFiles = (files) => {
    const valid = files.filter(f => {
      const ext = f.name.substring(f.name.lastIndexOf('.')).toLowerCase();
      return ['.pdf', '.docx', '.doc', '.txt'].includes(ext);
    });
    setSelectedFiles(prev => [...prev, ...valid]);
    setUploadError(null);
    setUploadSuccess(false);
  };

  const removeFile = (index) => {
    setSelectedFiles(prev => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async () => {
    if (selectedFiles.length === 0) return;
    setUploading(true);
    setUploadError(null);
    try {
      const uploadedCandidates = await uploadResumes(selectedFiles);
      setUploadSuccess(true);
      setSelectedFiles([]);
      if (onUploadComplete) onUploadComplete(uploadedCandidates);
    } catch (err) {
      setUploadError(err.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '24px', marginBottom: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <div>
          <h2 style={{ fontSize: '18px', fontWeight: 700, color: '#ffffff' }}>
            Batch Resume Ingestion
          </h2>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>
            Upload PDF, DOCX, or TXT resumes for NLP parsing and semantic feature extraction.
          </p>
        </div>
        {selectedFiles.length > 0 && (
          <button
            className="btn btn-primary btn-sm"
            onClick={handleSubmit}
            disabled={uploading}
          >
            {uploading ? 'Processing Resumes...' : `Parse & Ingest ${selectedFiles.length} File(s)`}
          </button>
        )}
      </div>

      {/* Drag & Drop Area */}
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        style={{
          border: `2px dashed ${dragActive ? 'var(--primary)' : 'rgba(255, 255, 255, 0.12)'}`,
          background: dragActive ? 'rgba(99, 102, 241, 0.08)' : 'rgba(16, 21, 34, 0.5)',
          borderRadius: 'var(--radius-md)',
          padding: '32px 20px',
          textAlign: 'center',
          cursor: 'pointer',
          transition: 'all var(--transition-fast)'
        }}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.docx,.doc,.txt"
          onChange={handleFileInput}
          style={{ display: 'none' }}
        />
        <div style={{
          width: '48px',
          height: '48px',
          borderRadius: '50%',
          background: 'rgba(99, 102, 241, 0.15)',
          display: 'inline-flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'var(--primary-light)',
          marginBottom: '12px'
        }}>
          <UploadCloud size={26} />
        </div>
        <div style={{ fontSize: '15px', fontWeight: 600, color: 'var(--text-main)', marginBottom: '4px' }}>
          Click to browse or drop resumes here
        </div>
        <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>
          Supports batch PDF, DOCX, and TXT files (up to 10MB per file)
        </div>
      </div>

      {/* Upload Status Alerts */}
      {uploadError && (
        <div style={{
          marginTop: '14px',
          padding: '10px 14px',
          borderRadius: 'var(--radius-sm)',
          background: 'var(--accent-rose-bg)',
          border: '1px solid var(--accent-rose-border)',
          color: 'var(--accent-rose)',
          fontSize: '13px',
          display: 'flex',
          alignItems: 'center',
          gap: '8px'
        }}>
          <AlertCircle size={16} /> {uploadError}
        </div>
      )}

      {uploadSuccess && (
        <div style={{
          marginTop: '14px',
          padding: '10px 14px',
          borderRadius: 'var(--radius-sm)',
          background: 'var(--accent-emerald-bg)',
          border: '1px solid var(--accent-emerald-border)',
          color: 'var(--accent-emerald)',
          fontSize: '13px',
          display: 'flex',
          alignItems: 'center',
          gap: '8px'
        }}>
          <Check size={16} /> Resumes successfully parsed and added to pool!
        </div>
      )}

      {/* Selected File Chips */}
      {selectedFiles.length > 0 && (
        <div style={{ marginTop: '16px', display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
          {selectedFiles.map((file, idx) => (
            <div
              key={idx}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '8px',
                background: 'var(--bg-surface-elevated)',
                border: '1px solid var(--border-subtle)',
                padding: '4px 10px',
                borderRadius: 'var(--radius-sm)',
                fontSize: '12px',
                color: 'var(--text-muted)'
              }}
            >
              <File size={13} color="var(--primary-light)" />
              <span style={{ maxWidth: '180px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {file.name}
              </span>
              <span style={{ fontSize: '10px', color: 'var(--text-dim)' }}>
                ({(file.size / 1024).toFixed(0)} KB)
              </span>
              <button
                type="button"
                onClick={(e) => { e.stopPropagation(); removeFile(idx); }}
                style={{ background: 'none', border: 'none', color: 'var(--text-dim)', cursor: 'pointer', display: 'flex' }}
              >
                <X size={13} />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
