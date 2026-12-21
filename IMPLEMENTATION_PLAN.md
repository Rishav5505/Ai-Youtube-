# ToonNova AI Studio - Implementation Plan

**Project**: Automated AI-powered animation production system for YouTube
**Owner**: Rishav Kumar  
**Channel**: ToonNova - "Little Stories. Big Adventures."  
**Status**: Planning & Foundation Phase  
**Last Updated**: 2026-12-22

---

## Executive Summary

Build a production-ready, modular monorepo that automates daily generation of:
- 1 original animated story (5–7 minutes, long-form)
- 2 unique vertical Shorts (30–60 seconds each)
- 1 custom thumbnail
- English narration, subtitles, music, sound effects
- Scheduled private upload to YouTube with metadata

Quality prioritized over speed. Human approval mandatory before publication.
Budget controls enforced. Compliance integrated throughout.

---

## Phase 1: Foundation (This week)

### Objectives
- Repository structure and configuration
- Database schema and migrations
- Core API service (FastAPI)
- Worker service skeleton (Celery)
- Docker Compose development environment
- Dashboard skeleton (Next.js)
- Mock providers for end-to-end testing

### Tasks

1. **Repository & Build Setup**
   - Create monorepo structure
   - pyproject.toml (Python dependencies)
   - package.json (Node.js dependencies)
   - Docker and Docker Compose
   - Makefile
   - .gitignore

2. **Backend - Core API (FastAPI)**
   - Application initialization
   - Configuration system (environment-based)
   - Database connection
   - Logging setup
   - Health check endpoint
   - Error handling middleware
   - Pydantic schemas

3. **Database Schema**
   - SQLAlchemy models
   - Alembic migrations
   - Core tables: users, channels, characters, episodes, scenes, jobs, etc.
   - Timestamps and audit fields
   - Status enums

4. **Backend - Worker Service (Celery)**
   - Celery configuration
   - Redis integration
   - Task registry skeleton
   - Error handling
   - Retry logic

5. **Frontend - Dashboard (Next.js)**
   - Project setup
   - Tailwind CSS + shadcn/ui
   - Dark theme (black/navy/purple/cyan)
   - Layout skeleton
   - Navigation
   - Basic pages (empty, placeholder content)

6. **Mock Providers**
   - LLM mock (returns fixed responses)
   - Image mock (generates placeholder images)
   - Video mock (generates black MP4 clips)
   - TTS mock (generates silent audio)
   - Storage mock (local filesystem)

7. **Docker & Local Development**
   - Dockerfile for API service
   - Dockerfile for worker service
   - docker-compose.yml with:
     - PostgreSQL (optional, default SQLite)
     - Redis
     - API container
     - Worker container
     - Dashboard (Next.js dev server)
   - Environment file (.env.local)

8. **Testing Infrastructure**
   - pytest setup
   - Factories for test data
   - Mock fixtures
   - CI/CD placeholder (GitHub Actions workflow)

### Deliverables
- Working development environment (docker-compose up)
- Dashboard accessible at http://localhost:3000
- API accessible at http://localhost:8000
- `/api/health` returns 200
- Database initialized
- All Phase 1 tests passing
- .env.example documented
- Phase 1 README section complete

### Success Criteria
- `make dev` starts all services
- `make test` runs all tests (green)
- Dashboard loads
- Database migrations work
- No hardcoded secrets

---

## Phase 2: Creative Engine (Weeks 2–3)

### Objectives
- Story generation system
- Character library management
- Storyboard planning
- Originality checking
- Research integration

### Key Components
- Story generation with LLM
- Character reference management
- Storyboard JSON schema
- Duplicate-story detection
- Topic research system
- Episode database

### Success Criteria
- Generate 10 unique story candidates
- Select best original story
- Generate full script with dialogue
- Create storyboard with 15–30 scenes
- Originality report generated
- Mock full pipeline runs end-to-end

---

## Phase 3: Media Pipeline (Weeks 4–6)

### Objectives
- Image generation
- Video generation (Economy, Hybrid, Premium modes)
- Text-to-speech
- Audio mixing and normalization
- FFmpeg video editing
- Subtitle generation
- Thumbnail generation
- Shorts creation

### Key Components
- Provider adapters (image, video, TTS)
- Job tracking and resumption
- Clip-level caching
- Continuity validation
- FFmpeg wrapper
- Audio normalization
- Subtitle SRT/VTT generation
- Video composition and export

### Success Criteria
- Full mock pipeline produces valid 5–7 minute MP4
- Two valid vertical Shorts produced
- Audio levels normalized
- Subtitles generated and synchronized
- Thumbnail candidates generated
- All artifacts validated with FFprobe

---

## Phase 4: Safety & Publishing (Weeks 7–8)

### Objectives
- Budget enforcement
- Quality assurance
- Compliance checking
- Human approval workflow
- YouTube API integration
- Private upload and scheduling

### Key Components
- Budget ledger and enforcement
- Quality report generation
- Policy compliance checklist
- Approval state machine
- YouTube OAuth 2.0
- Private video upload
- Scheduled publication
- Error reconciliation

### Success Criteria
- Budget exceeded = no paid requests
- Approval required before upload
- Private uploads work
- Scheduled times accepted/rejected correctly
- Made-for-kids designation enforced
- Duplicate uploads prevented
- Failed uploads recover safely

---

## Phase 5: Automation & Notifications (Weeks 9–10)

### Objectives
- Daily scheduler
- Notifications
- Analytics integration
- Monitoring and observability

### Key Components
- Celery Beat scheduler
- Distributed locks (prevent duplicates)
- Email notifications
- Telegram Bot integration
- YouTube Analytics API
- Audit logs

### Success Criteria
- Daily production triggers at 6:00 AM IST
- Notifications sent for approvals
- Analytics collected
- Scheduler survives worker restarts
- One-day content buffer maintained

---

## Phase 6: Production Readiness (Week 11+)

### Objectives
- Security hardening
- End-to-end testing
- Deployment documentation
- Performance optimization

### Key Components
- Security audit
- Secrets management
- Load testing
- Disaster recovery
- Deployment playbooks
- VPS/EC2 setup
- Monitoring setup

### Success Criteria
- Security checklist passed
- End-to-end tests (10 scenarios) green
- Deployment to staging environment works
- Documentation complete
- Ready for first real episode

---

## Technical Decisions

### Database
- **Local Dev**: SQLite (C:\Users\risha\Desktop\Youtube\data\toonnova.db)
- **Production**: PostgreSQL
- **ORM**: SQLAlchemy
- **Migrations**: Alembic

### Message Queue
- **Local Dev**: Redis
- **Task Runner**: Celery

### Web Framework
- **Backend**: FastAPI
- **Frontend**: Next.js with TypeScript

### Media Processing
- **Primary**: FFmpeg + FFprobe
- **Image Processing**: Pillow
- **Optional**: OpenCV, Blender headless

### Storage
- **Local Dev**: Filesystem (./output)
- **Production**: S3-compatible

### Deployment
- **Local**: Docker Compose
- **Production**: Linux VPS or AWS EC2

---

## Budget & Cost Estimation

### Default State
- `MAX_DAILY_COST_USD=0` (disabled by default)
- `MAX_MONTHLY_COST_USD=0` (disabled by default)
- `MAX_EPISODE_COST_USD=0` (disabled by default)

### Mock Provider Costs
- Zero cost for all mock providers

### Estimated Production Costs (Per Episode)
- Story generation: $0.10–$0.50 (LLM)
- Character reference: $0.05–$0.20 (image)
- Storyboard visuals: $0.50–$2.00 (images)
- Video generation: $5–$50+ (depending on mode)
- TTS narration: $1–$5
- **Economy Mode Total**: ~$10–$15/episode
- **Hybrid Mode**: ~$30–$50/episode
- **Premium Mode**: $100+/episode

---

## API Credentials Required for Production

| Service | Purpose | Scope |
|---------|---------|-------|
| OpenAI | LLM, images, TTS | gpt-4, dall-e-3, tts-1 |
| Anthropic | LLM (alternative) | claude-opus, claude-sonnet |
| Google Gemini | LLM, images, video | Gemini API, Video Generation |
| ElevenLabs | TTS (optional) | Natural speech synthesis |
| Runway | Video generation (optional) | Motion synthesis |
| YouTube Data API | OAuth 2.0 upload | Private upload, scheduling |
| Google Cloud | GCS, TTS, Video APIs | Project credentials |

---

## First Demo Episode

**Title**: "The Little Fox and the Lost Moon Lantern"

**Summary**: Finn discovers a mysterious lantern that has lost its glow. With Luna and Milo, he travels through an unfamiliar forest to understand why the lantern has gone dark. Along the journey, Finn must choose between keeping its magic for himself and using it to guide a lost friend home.

**Themes**: Friendship, Courage, Generosity, Curiosity

**Execution Plan**:
1. Generate script with mock LLM
2. Create storyboard (15–20 scenes)
3. Generate character reference sheets
4. Produce full pipeline with mock providers
5. Output valid test video (labeled as mock)
6. Estimate real production cost
7. Await approval for paid generation
8. Generate 30–60 second pilot clip
9. Full episode generation upon approval

---

## Directory Structure

```
toonnova-ai-studio/
├── apps/
│   ├── api/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   └── services/
│   ├── dashboard/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── styles/
│   │   └── lib/
│   └── worker/
│       ├── main.py
│       ├── tasks/
│       └── providers/
├── packages/
│   ├── story_engine/
│   ├── character_engine/
│   ├── storyboard_engine/
│   ├── image_engine/
│   ├── video_engine/
│   ├── audio_engine/
│   ├── editing_engine/
│   ├── subtitle_engine/
│   ├── thumbnail_engine/
│   ├── shorts_engine/
│   ├── seo_engine/
│   ├── youtube_engine/
│   ├── policy_engine/
│   ├── analytics_engine/
│   └── budget_engine/
├── providers/
│   ├── llm/
│   ├── image/
│   ├── video/
│   ├── tts/
│   ├── music/
│   └── storage/
├── assets/
│   ├── characters/
│   ├── environments/
│   ├── music/
│   ├── sound_effects/
│   ├── fonts/
│   └── branding/
├── config/
├── migrations/
├── scripts/
├── tests/
├── docs/
├── output/
├── data/
├── Dockerfile.api
├── Dockerfile.worker
├── docker-compose.yml
├── .env.example
├── .gitignore
├── Makefile
├── pyproject.toml
├── package.json
├── README.md
├── PROGRESS.md
├── DECISIONS.md
└── IMPLEMENTATION_PLAN.md
```

---

## Success Metrics

| Metric | Target | Phase |
|--------|--------|-------|
| Development environment starts | 1 command | 1 |
| Dashboard loads | <2s | 1 |
| Mock end-to-end pipeline | <5 min | 2 |
| Valid test video generated | 1920x1080 MP4 | 3 |
| Budget controls enforced | Yes | 4 |
| Human approval required | Yes | 4 |
| Private YouTube upload | Works | 4 |
| Daily scheduler | Works | 5 |
| Security audit passed | ✓ | 6 |
| All tests passing | ✓ | 6 |
| Production-ready deployment | Yes | 6 |

---

## Known Constraints

- Quality over speed always
- No paid generation without explicit approval and budget
- Human approval mandatory before publication
- Original characters and stories only
- Respect YouTube policies
- Respect API rate limits
- Never bypass security controls
- Mock providers for safe testing
- Fail closed on cost uncertainty
- No automatic provider fallover that exceeds budget

---

## Next Steps

1. Create repository structure
2. Set up Python dependencies
3. Set up Next.js dashboard
4. Configure Docker Compose
5. Implement Phase 1 checklist
6. Run all tests
7. Document setup in README
8. Proceed to Phase 2: Creative Engine

---

**Updated**: 2026-12-22  
**Next Review**: After Phase 1 completion
