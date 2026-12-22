## Local 3D review and story generation

Open the [studio](http://127.0.0.1:3000) for the new 3D motion study and latest local screenplay. See [local production](LOCAL_PRODUCTION.md) for the measured hardware, offline workflow and rendering limits. Keep the dashboard on loopback.

## Native animated pilot

In Windows PowerShell from this repository, with FFmpeg and FFprobe on PATH, run the following before starting the Next production server.

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[production]"
New-Item -ItemType Directory -Force data/voices
.\.venv\Scripts\python.exe -m piper.download_voices --download-dir data/voices en_US-ljspeech-medium
.\.venv\Scripts\python.exe -m packages.pilot
```

The first two downloads require internet. Rendering is local. Output is in output/lantern-flight. The pilot registration step copies only the MP4, poster and reference sheets into the dashboard public folder. Keep the dashboard on loopback. Files in these generated folders are excluded from Git.

### Audio provenance

The local score and effects come from the oscillator and noise synthesis in packages/pilot_audio.py. There are no stock samples, third-party music tracks or purchased sound packs. Keep the separate score.wav and effects.wav stems with the project. The narration uses [Piper LJSpeech medium](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/medium/MODEL_CARD). Its dataset is listed as public domain. Keep distribution of the Piper software separate from distribution of the rendered video.

### Optional adapters

The Ollama client uses a fixed local endpoint and requires a running local service with the named model installed. Remote adapters and YouTube access fail closed, including when credentials exist. The offline tests substitute the transport and never contact the providers. Rate references are [Runway pricing](https://docs.dev.runwayml.com/guides/pricing/) and [Google Cloud speech pricing](https://cloud.google.com/text-to-speech/pricing). Review rates and terms before enabling a service.

## Windows PowerShell quick start

With Docker Desktop running, use the repository root and Python 3.12.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\verify.ps1 -Install -Build
```

This installs the Python and npm workspaces, starts Compose, runs the checks and launches Next on loopback. Stop an existing Next server before rebuilding. Use http://127.0.0.1:3000 and http://127.0.0.1:8000/docs. Only mock generation is available. The Beat heartbeat runs independently of daily production.

# ToonNova AI Studio

**Automated AI-powered animation production system for YouTube**

- **Channel**: ToonNova - "Little Stories. Big Adventures."
- **Owner**: Rishav Kumar
- **Status**: Phase 1: Foundation (In Development)
- **Target**: 1 original long-form video + 2 vertical Shorts daily

---

## 📋 Project Overview

ToonNova AI Studio is a production-ready system that automates the generation, editing, and scheduling of original animated stories for YouTube. Each day, the system produces:

- **1 Long-Form Video** (5–7 minutes, 1920×1080)
- **2 Vertical Shorts** (30–60 seconds, 1080×1920)
- **1 Custom Thumbnail** (1280×720)
- **English Narration & Dialogue**
- **Subtitles (SRT/VTT)**
- **Licensed Music & Sound Effects**
- **Complete Metadata & SEO**

Quality is prioritized over speed. Human approval is mandatory before publication. Budget controls are enforced. All content is original and compliant with YouTube policies.

---

## 🏗️ Architecture

### Technology Stack

**Backend:**
- Python 3.12+
- FastAPI + Uvicorn
- PostgreSQL / SQLite
- SQLAlchemy + Alembic
- Celery + Redis
- FFmpeg

**Frontend:**
- Next.js 14
- TypeScript
- Tailwind CSS
- Recharts

**DevOps:**
- Docker & Docker Compose
- GitHub Actions (CI/CD)
- Local filesystem or S3 storage

### Project Structure

```
toonnova-ai-studio/
├── apps/
│   ├── api/              # FastAPI backend service
│   ├── dashboard/        # Next.js admin dashboard
│   └── worker/           # Celery background tasks
├── packages/             # Reusable business logic modules (Phase 2+)
├── providers/            # LLM, image, video, TTS providers
├── assets/               # Character designs, music, fonts
├── config/               # Configuration files
├── migrations/           # Database migrations
├── scripts/              # Utility scripts
├── tests/                # Test suite
├── docker-compose.yml    # Local development setup
├── Dockerfile.api        # API service container
├── Dockerfile.worker     # Worker service container
├── pyproject.toml        # Python dependencies
├── package.json          # Node.js root config
├── Makefile              # Development commands
└── README.md             # This file
```

---

## 🚀 Quick Start (Development)

### Prerequisites

- **Python 3.12+**
- **Node.js 18+**
- **Docker & Docker Compose** (recommended)
- **Git**
- **FFmpeg** (for local development)

### 1. Clone & Setup

```bash
# Clone the repository
git clone <repo-url>
cd toonnova-ai-studio

# Run setup
make setup

# Run health check
make doctor
```

### 2. Start Development Environment

```bash
# Start all services
make dev

# View logs
make logs

# Check service status
docker compose ps
```

**Services:**
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Dashboard**: http://localhost:3000
- **Redis**: redis://localhost:6379
- **PostgreSQL** (optional): localhost:5432

### 3. Run Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Watch mode
pytest-watch
```

### 4. Stop Services

```bash
make stop
```

---

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env.local` and configure:

```bash
cp .env.example .env.local
```

**Critical Settings:**

```env
# Safety defaults
REQUIRE_HUMAN_APPROVAL=true
PUBLISHING_ENABLED=false
DRY_RUN=true

# Budget controls (must be explicitly enabled)
MAX_DAILY_COST_USD=0
MAX_MONTHLY_COST_USD=0

# Provider selection
LLM_PROVIDER=mock          # openai, anthropic, gemini, mock
IMAGE_PROVIDER=mock        # openai, gemini, mock
VIDEO_PROVIDER=mock        # gemini, runway, mock
TTS_PROVIDER=mock          # elevenlabs, openai, google, mock
```

### API Credentials (Production)

Required for paid provider access:

| Provider | Service | Credential |
|----------|---------|-----------|
| OpenAI | LLM, Images, TTS | `OPENAI_API_KEY` |
| Anthropic | LLM | `ANTHROPIC_API_KEY` |
| Google | Gemini, Video, TTS | `GEMINI_API_KEY`, `GOOGLE_APPLICATION_CREDENTIALS` |
| ElevenLabs | TTS | `ELEVENLABS_API_KEY` |
| Runway ML | Video | `RUNWAYML_API_SECRET` |
| YouTube | OAuth | Configure via `config/youtube_secrets.json` |

**Store all credentials securely. Never commit them.**

---

## 📊 Development Phases

### Phase 1: Foundation ✅ (Current)
- Project structure
- Database schema
- FastAPI backend
- Next.js dashboard skeleton
- Docker Compose
- Mock providers

### Phase 2: Creative Engine 🔄
- Story generation
- Character library
- Storyboard planning
- Originality checking

### Phase 3: Media Pipeline
- Image generation
- Video generation (Economy, Hybrid, Premium)
- Text-to-speech
- Audio mixing
- FFmpeg editing
- Subtitle generation

### Phase 4: Safety & Publishing
- Budget enforcement
- Quality assurance
- Compliance checking
- Human approval workflow
- YouTube private upload
- Scheduled publishing

### Phase 5: Automation & Notifications
- Daily scheduler
- Email/Telegram notifications
- Analytics integration
- Monitoring

### Phase 6: Production Readiness
- Security hardening
- End-to-end testing
- Deployment documentation
- Performance optimization

---

## 🧪 Testing

```bash
# Run all tests
make test

# Run specific test
pytest tests/test_api.py::TestHealthCheck

# Run by marker
pytest -m unit
pytest -m integration

# Generate coverage report
make test-cov
```

**Test Coverage Targets:**
- Unit tests for all business logic
- Integration tests for provider adapters
- E2E tests for full pipeline
- API tests for all endpoints

---

## 🎬 Demo Episode

**Title**: "The Little Fox and the Lost Moon Lantern"

**Story**: Finn discovers a mysterious lantern that has lost its glow. With Luna and Milo, he travels through an unfamiliar forest to understand why the lantern has gone dark. Along the journey, Finn must choose between keeping its magic for himself and using it to guide a lost friend home.

**To Generate Demo** (Phase 2+):
```bash
make demo
```

---

## 🔐 Security

### Environment Secrets
- Never hardcode API keys
- Never commit `.env` or `.env.local`
- Use `config/youtube_secrets.json` for OAuth (not versioned)
- Rotate credentials regularly

### Database
- SQLite for local development (file-based)
- PostgreSQL for production (with strong passwords)
- Use parameterized queries (SQLAlchemy handles this)
- Encrypt sensitive fields where needed

### API Security
- CORS limited to localhost (development) or whitelisted domains (production)
- All publishing endpoints require authentication
- Budget enforcement prevents runaway costs
- Rate limiting on sensitive endpoints

### Media & Storage
- Sanitize file paths to prevent directory traversal
- Validate file types before processing
- Use subprocess argument arrays (not shell strings) for FFmpeg

---

## 💰 Cost Management

### Budget Controls

**Default State**: All spending disabled (`MAX_DAILY_COST_USD=0`)

**To Enable Spending:**

1. Set budget limits in `.env.local`:
   ```env
   MAX_DAILY_COST_USD=10.00
   MAX_MONTHLY_COST_USD=200.00
   MAX_EPISODE_COST_USD=15.00
   ```

2. Each task will:
   - Estimate total cost BEFORE submission
   - Check daily/monthly/episode limits
   - Reject if limit exceeded
   - Track actual costs after completion

### Estimated Production Costs (Per Episode)

| Component | Economy | Hybrid | Premium |
|-----------|---------|--------|---------|
| Story Generation | $0.10–$0.50 | $0.10–$0.50 | $0.10–$0.50 |
| Images | $1–$3 | $3–$8 | $5–$15 |
| Video | $2–$5 | $10–$30 | $50–$200 |
| Audio | $1–$2 | $1–$2 | $1–$2 |
| **Total** | **$4–$11** | **$14–$41** | **$56–$218** |

---

## 📺 YouTube Integration

### OAuth Setup (Phase 4)

1. Create a Google Cloud project
2. Enable YouTube Data API v3
3. Create OAuth 2.0 credentials (Desktop app)
4. Save credentials to `config/youtube_secrets.json`
5. First run will prompt for authorization

### Publishing Flow

1. **Private Upload**: Video uploaded as PRIVATE (never unlisted/public)
2. **Review & Approval**: Dashboard review before scheduling
3. **Scheduling**: Explicit publish time must be set
4. **Metadata**: Title, description, tags, made-for-kids, AI disclosure
5. **Publication**: Scheduled publish or manual override

### Made-for-Kids Classification

Required before publishing. Classification based on:
- Target audience age
- Content themes
- Presentation style
- Animated characters

---

## 📋 Operational Commands

### Development

```bash
make dev              # Start all services
make logs             # View service logs
make stop             # Stop all services
make clean            # Clean generated files
make clean-all        # Reset everything
```

### Testing & Quality

```bash
make test             # Run all tests
make test-cov         # Test with coverage
make lint             # Run linters
make format           # Format code
```

### CLI Tools (Phase 5+)

```bash
toonnova doctor       # System health check
toonnova providers list  # Available providers
toonnova characters init  # Initialize character library
toonnova episode generate --dry-run  # Test episode generation
toonnova youtube authorize  # OAuth login
```

---

## 🐛 Troubleshooting

### Services won't start

```bash
# Check Docker Compose logs
docker compose logs -f

# Restart services
make stop
make clean-all
make dev
```

### Database errors

```bash
# Reinitialize database
docker compose down -v
make dev
```

### Port conflicts

If ports 8000, 3000, or 6379 are in use:
1. Find and stop conflicting services
2. Or modify port mappings in `docker-compose.yml`

### Mock providers always return dummy data

This is intentional during Phase 1. To test with real providers:
1. Configure API credentials in `.env.local`
2. Set `LLM_PROVIDER=openai`, etc.
3. Set appropriate budget limits
4. Test with small batches first

---

## 📚 Documentation

- **[Implementation Plan](./IMPLEMENTATION_PLAN.md)** - Detailed project phases
- **[Progress](./PROGRESS.md)** - Current status & completed work
- **[Decisions](./DECISIONS.md)** - Architecture & design decisions
- **[API Docs](http://localhost:8000/docs)** - Live API documentation (when running)

---

## 🤝 Contributing

This project is maintained by Rishav Kumar. For questions or suggestions:

- Email: rishavkumar33372@gmail.com
- GitHub Issues: (project repository)

---

## ✅ Acceptance Criteria (Phase 1 Complete)

- [x] Repository structure created
- [x] Python dependencies configured
- [x] FastAPI backend initialized
- [x] Database models defined
- [x] Docker Compose working
- [x] Next.js dashboard skeleton
- [x] Mock providers implemented
- [x] Tests infrastructure ready
- [ ] Dashboard accessible at localhost:3000
- [ ] API accessible at localhost:8000 with `/health` endpoint
- [ ] All Phase 1 tests passing
- [ ] Documentation complete

---

## 📄 License

MIT

---

## 🎯 Next Steps

1. **Install dependencies**: `make setup`
2. **Start dev environment**: `make dev`
3. **Run tests**: `make test`
4. **Review dashboard**: http://localhost:3000
5. **Read API docs**: http://localhost:8000/docs
6. **Begin Phase 2**: Story generation engine

---

**Last Updated**: 2026-12-22  
**Current Phase**: 1 - Foundation  
**Next Phase**: 2 - Creative Engine

## Running and checking the mock demo

From Windows PowerShell at the repository root, after verification, run the following.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\demo.ps1
.\.venv\Scripts\python.exe scripts\smoke.py
```

The demo queues the moon-lantern job through Redis. Completed jobs return their stored result. The smoke test expects the unapproved demo and verifies the downloaded videos against the recorded hashes. Open the review queue at http://127.0.0.1:3000. Local notifications and render counts are at http://127.0.0.1:8000/api/operations.

For a separate native render, run `.\.venv\Scripts\python.exe -m packages.studio`. The native database and media are in data and output. Run `.\.venv\Scripts\python.exe scripts\backup.py` while native rendering is idle to create a snapshot and verify a temporary restore. Docker uses separate named volumes. Preserve those volumes when stopping the services with `docker compose stop`.

The local stack has unauthenticated endpoints and a development database password. Keep it on loopback. Before external staging, provision isolated secrets and authentication, review dependencies, configure storage backups, run migrations against a fresh database, and repeat the smoke checks with mock-only settings. Do not expose the local Compose stack publicly.
