import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { uploadStatement } from '../api/client';

function FileUpload() {
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const onDrop = useCallback(async (acceptedFiles) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setUploading(true);
    setProgress(20);
    setStatus('Reading PDF file...');
    setResult(null);
    setError(null);

    try {
      setProgress(40);
      setStatus('Extracting transactions...');

      const data = await uploadStatement(file);

      setProgress(100);
      setStatus('Complete!');
      setResult(data);
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Upload failed';
      setError(msg);
      setStatus('');
    } finally {
      setUploading(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    disabled: uploading,
  });

  return (
    <div>
      <div
        {...getRootProps()}
        className={`upload-zone ${isDragActive ? 'drag-active' : ''}`}
      >
        <input {...getInputProps()} />
        <span className="upload-icon">📁</span>
        <div className="upload-title">
          {isDragActive ? 'Drop your PDF here!' : 'Drag & Drop Bank Statement'}
        </div>
        <div className="upload-subtitle">
          or click to browse your files
        </div>
        <div className="upload-formats">
          Supported: PDF bank statements (TD, RBC, BMO, Scotiabank, CIBC, and other formats)
        </div>
      </div>

      {uploading && (
        <div className="upload-progress animate-in">
          <div className="upload-status">{status}</div>
          <div className="progress-bar-bg">
            <div className="progress-bar-fill" style={{ width: `${progress}%` }} />
          </div>
        </div>
      )}

      {result && (
        <div className="upload-result success animate-in">
          <div className="result-title success">✅ Upload Successful</div>
          <div className="result-details">
            <div><strong>File:</strong> {result.filename}</div>
            <div><strong>Transactions found:</strong> {result.total_transactions}</div>
            <div><strong>Months processed:</strong> {result.months_processed?.join(', ')}</div>
            <div><strong>Financial models generated:</strong> {result.models_generated?.join(', ')}</div>
            <div style={{ marginTop: '8px', color: 'var(--accent-emerald)' }}>{result.message}</div>
          </div>
        </div>
      )}

      {error && (
        <div className="upload-result error animate-in">
          <div className="result-title error">❌ Upload Failed</div>
          <div className="result-details">{error}</div>
        </div>
      )}
    </div>
  );
}

export default FileUpload;
