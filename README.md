# TravelMate AI — Intelligent Travel & Tourist Guide

A full-stack, responsive AI-powered travel planning and tourist guide web application focused initially on **Karnataka tourism**, architected for pan-India and international expansion.

## Architecture & Tech Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Lucide Icons, Recharts, Leaflet / OpenStreetMap
- **Backend**: Python, FastAPI, SQLAlchemy, Pydantic, JWT Authentication (`PyJWT` + `bcrypt`)
- **Database**: PostgreSQL (`docker-compose.yml` + `backend/schema.sql`) with automatic local SQLite fallback for zero-config development
- **AI & Multi-Agent Orchestration**:
  - **LangGraph** 6-agent pipeline (`Destination Recommendation`, `Tourist Information`, `Weather`, `Route`, `Budget`, `Travel Planning`)
  - **FAISS** vector index + TF-IDF embeddings for Retrieval-Augmented Generation (RAG)
  - **Gemini API** (`langchain-google-genai`) when `GEMINI_API_KEY` is configured, with transparent grounded RAG synthesis fallback when unconfigured
- **External APIs**:
  - **Open-Meteo Weather API** (live current weather & 7-day forecast, no key required)
  - **Google Maps Routes API** (optional key) with **OSRM** road routing & Haversine fallback

## Quick Start

### 1. Environment Setup (Optional API Keys)

```bash
cp .env.example .env
# Optionally set GEMINI_API_KEY, GOOGLE_MAPS_API_KEY, and PostgreSQL DATABASE_URL
```

To run PostgreSQL via Docker:
```bash
docker compose up -d
```
*(If PostgreSQL is not running locally, the backend automatically falls back to `backend/travelmate.db` SQLite.)*

### 2. Start the Backend (FastAPI)

```bash
cd backend
./.venv/bin/uvicorn app.main:app --reload --port 8000
```

### 3. Start the Frontend (React + Vite)

```bash
cd frontend
npm run dev
```

Open `http://localhost:5173`.
Seeded demo account: `demo@travelmate.ai` / `TravelMate@2026` (or click **Quick Sign-In with Seeded Demo Account**).

## Running Tests

```bash
cd backend
./.venv/bin/python -m pytest -v
```
