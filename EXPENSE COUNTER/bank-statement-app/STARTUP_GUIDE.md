# Bank Statement Financial Analyzer - Startup Guide

This document explains how to start the backend and frontend servers for the Bank Statement Financial Analyzer.

## Backend (FastAPI)

The backend handles PDF parsing, transaction categorization, and financial model generation.

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Start the server:
   ```bash
   python main.py
   ```
   _The backend will be available at: [http://localhost:8000](http://localhost:8000)_

## Frontend (React + Vite)

The frontend provides the interactive dashboard and file upload interface.

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies (first time only):
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
   _The web application will be available at: [http://localhost:5173](http://localhost:5173)_

## URL Quick Links

- **Web App**: [http://localhost:5173](http://localhost:5173)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
