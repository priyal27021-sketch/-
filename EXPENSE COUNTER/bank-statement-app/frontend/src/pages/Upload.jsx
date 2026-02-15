import React from 'react';
import FileUpload from '../components/FileUpload';

function Upload() {
  return (
    <>
      <div className="page-header">
        <h1>Upload Statement</h1>
        <p>Upload bank statement PDFs to extract and analyze transactions</p>
      </div>
      <div className="page-body">
        <FileUpload />
      </div>
    </>
  );
}

export default Upload;
