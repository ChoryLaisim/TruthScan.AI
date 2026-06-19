# TruthScan AI

Advanced document authenticity scanner — detect AI-generated images, videos, documents, and audio with enterprise-grade AI analysis.

## Features

- **AI Content Scanner** — Upload images, videos, documents, and audio with drag-and-drop
- **Multi-Model Detection** — Computer vision, NLP, deepfake, and metadata analysis
- **Detailed Reports** — Confidence scores, risk levels, heatmaps, and timelines
- **User Dashboard** — Scan history, analytics charts, and report downloads
- **Admin Dashboard** — User management, model performance, system monitoring

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 16, React, TypeScript, Tailwind CSS, Framer Motion, Recharts |
| Backend | Python FastAPI, SQLAlchemy |
| Database | PostgreSQL |
| AI | Mock analysis pipeline (ready for model integration) |

## Quick Start

### Frontend only (demo mode)

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

### Full stack with Docker

```bash
docker compose up --build
```

- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend API: [http://localhost:8000](http://localhost:8000)
- API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Manual backend setup

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Pages

| Route | Description |
|-------|-------------|
| `/` | Landing page with hero, features, pricing |
| `/scanner` | File upload and AI analysis |
| `/dashboard` | User profile, history, analytics |
| `/report/[id]` | Full analysis report with PDF export |
| `/analysis/image` | Image heatmap and pixel analysis |
| `/analysis/video` | Deepfake detection and timeline |
| `/analysis/document` | AI writing detection with highlights |
| `/admin` | Admin dashboard and system monitoring |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/scans/analyze` | Upload and analyze a file |
| GET | `/api/scans/history` | Get scan history |
| GET | `/api/scans/{id}` | Get scan report |
| GET | `/api/admin/stats` | Admin statistics |
| GET | `/api/admin/users` | User management |
| GET | `/api/health` | Health check |

## Security

- Secure file upload validation
- File type and size restrictions
- CORS configuration
- Ready for JWT authentication integration

## License

Proprietary — TruthScan AI
