# ToonNova AI Studio - Technical Decisions

**Purpose**: Document major architectural and technical decisions with rationale.  
**Last Updated**: 2026-12-22

---

## Decision: Python 3.12 + FastAPI for Backend

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Use Python 3.12 with FastAPI framework for the backend API service.

**Rationale**:
- Python 3.12 is the latest stable version with best performance
- FastAPI provides async/await support for I/O-bound tasks
- Fast to develop, easy to test
- Excellent OpenAPI/Swagger documentation generation
- Strong ecosystem for data science (NumPy, Pillow, OpenCV)
- Good performance for media processing tasks
- Pydantic integration for automatic validation

**Alternatives Considered**:
- Node.js/Express: Less suitable for media processing; would need additional FFmpeg wrapper
- Go: Faster but slower development cycle; overkill for this project size

**Trade-offs**:
- Multi-threading support less ideal (but not needed for async I/O)
- Dependency management requires pip/pyproject.toml

---

## Decision: Next.js 14 for Frontend Dashboard

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Use Next.js 14 with TypeScript for the admin dashboard.

**Rationale**:
- Server-side rendering for better SEO (not critical but nice)
- Excellent performance and developer experience
- Built-in routing and static optimization
- Tailwind CSS integration seamless
- TypeScript for type safety
- Large ecosystem for dashboards (Recharts, shadcn/ui)
- Vercel deployment simple (optional for future)

**Alternatives Considered**:
- React SPA: Would need separate Next.js or routing library
- Vue.js: Smaller ecosystem for dashboard components

**Trade-offs**:
- Slight complexity for simple dashboard (justifiable for scalability)
- Node.js dependency alongside Python

---

## Decision: SQLAlchemy + Alembic for Database ORM & Migrations

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Use SQLAlchemy as ORM and Alembic for database migrations.

**Rationale**:
- SQLAlchemy is the de-facto Python ORM standard
- Strong relationship support (many-to-many, foreign keys)
- Works with SQLite for dev, PostgreSQL for production
- Alembic integrates seamlessly
- Automatic schema versioning prevents data loss

**Alternatives Considered**:
- Django ORM: Overkill without full Django framework
- Raw SQL: Too error-prone for complex relationships

**Trade-offs**:
- Initial setup complexity worth long-term maintainability
- Some boilerplate for model definitions

---

## Decision: Celery + Redis for Task Queue

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Use Celery for async task processing with Redis as message broker.

**Rationale**:
- Celery is the standard for Python task queues
- Redis is fast, reliable, and works locally without additional setup
- Perfect for async video/image generation jobs
- Built-in retry logic, task tracking, and scheduling (Celery Beat)
- Scales horizontally (can add more workers)
- Integrates with FastAPI middleware

**Alternatives Considered**:
- APScheduler: Too simple for complex job management
- AWS Lambda: Would tie to specific cloud provider

**Trade-offs**:
- Additional Redis dependency
- Requires separate worker process

---

## Decision: Docker Compose for Local Development

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Use Docker Compose to orchestrate all services locally.

**Rationale**:
- Guarantees "works on my machine" → "works in production"
- Easy onboarding for new team members
- Clear service dependencies and networking
- Health checks prevent race conditions
- Volume mounts enable hot reload
- Single command to start everything: `docker compose up`

**Alternatives Considered**:
- Kubernetes: Overkill for local development (consider for production)
- Manual service startup: Error-prone; difficult to maintain

**Trade-offs**:
- Requires Docker installation
- Minor resource overhead vs. bare metal

---

## Decision: SQLite for Local Dev, PostgreSQL for Production

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Use SQLite for development (file-based, zero config), PostgreSQL for production.

**Rationale**:
- **SQLite**: Zero configuration, file-based, included with Python
- **PostgreSQL**: ACID-compliant, production-grade, supports concurrent writes
- SQLAlchemy makes switching seamless
- Each environment uses appropriate tool

**Alternatives Considered**:
- PostgreSQL everywhere: Overkill for local dev; requires running service
- MySQL: PostgreSQL is more feature-rich for future needs

**Trade-offs**:
- Must remember to test with PostgreSQL before production deploy
- Schema differences possible (unlikely with SQLAlchemy)

---

## Decision: Mock Providers for Safe Testing

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Build mock implementations of all external providers for testing.

**Rationale**:
- **Safety**: No accidental paid API calls during development
- **Speed**: Mock providers return instantly
- **Testability**: Deterministic behavior enables reliable tests
- **Cost**: Zero cost during development and testing
- **Education**: Teams understand provider interface before real integration

**Mock Implementations**:
- LLM mock: Returns fixed responses
- Image mock: Generates placeholder images (blank PNG)
- Video mock: Generates black MP4 clips
- TTS mock: Generates silent audio (blank WAV)

**Transition to Real Providers**:
1. Set `LLM_PROVIDER=openai` in `.env.local`
2. Set `MAX_DAILY_COST_USD=10.00` (or appropriate limit)
3. Add API credentials
4. Test with small batches first

---

## Decision: Budget Controls as First-Class Requirement

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Make budget enforcement a mandatory architectural component, not an afterthought.

**Rationale**:
- **Safety**: Prevents runaway costs from misconfiguration or bugs
- **Transparency**: Every provider request tracked with cost estimation
- **Control**: Owner explicitly enables paid generation via config
- **Auditability**: Complete ledger of all expenses
- **Insurance**: Fail closed if cost uncertainty exists

**Implementation**:
- Budget enforcement at API service layer
- Cost estimation BEFORE provider submission
- Transaction-level cost reservations
- Daily, monthly, and per-episode limits
- Default all limits to $0 (disabled)

**Budget Hierarchy**:
1. Per-task cost estimation
2. Episode-level accumulation
3. Daily total check
4. Monthly total check
5. Provider-specific limits

---

## Decision: Mandatory Human Approval Before Publication

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: No video publishes to YouTube without explicit human review and approval.

**Rationale**:
- **Quality**: Catch AI generation failures before public
- **Policy Compliance**: Review for YouTube policy violations
- **Brand Safety**: Ensure content aligns with ToonNova values
- **Legal**: Documentation of review for compliance audit

**Approval Workflow**:
1. Generated content marked as REVIEW_PENDING
2. Dashboard displays video preview, metadata, compliance reports
3. Reviewer can:
   - Approve (binds to specific artifacts and schedule)
   - Reject (with revision request)
   - Regenerate specific scenes
   - Modify metadata
   - Change schedule
4. Approval expires if content modified after review
5. Emergency kill switch available

---

## Decision: Private Upload First, Never Automatic Publishing

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: All YouTube videos upload as PRIVATE initially; publication requires explicit scheduling.

**Rationale**:
- **Safety**: Can't accidentally publish before review is complete
- **Control**: Owner has last chance to cancel before publication
- **Compliance**: Time to verify metadata and disclosures
- **API Limitation**: Respect YouTube's upload/publish flow

**Upload Flow**:
1. Video rendered locally
2. Quality checks pass
3. Reviewed and approved by human
4. Uploaded to YouTube as PRIVATE
5. Explicit publish time set (must be in future)
6. YouTube publishes at scheduled time
7. Status reconciled post-publication

---

## Decision: Originality Checking & Duplicate Prevention

**Status**: 🟡 DESIGN (Phase 2)

**Decision**: Implement originality checking to prevent duplicate storylines and ensure fresh content.

**Rationale**:
- **Brand Quality**: Each video feels new and exciting
- **Policy Compliance**: YouTube discourages bulk-generated near-duplicate content
- **Viewer Retention**: Avoid "template" feeling that viewers dislike
- **SEO**: Original content ranks better

**Approach**:
- Semantic similarity check against historical episodes
- Plot structure comparison
- Dialogue originality scoring
- Character usage analysis
- Flag for review if similarity >70%

---

## Decision: Original Characters Only (ToonNova Universe)

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Create only original ToonNova characters; never use copyrighted characters.

**Rationale**:
- **Legal**: Avoid copyright infringement
- **Brand**: Build recognizable ToonNova universe
- **Control**: Full creative freedom
- **Monetization**: Can monetize without rights complications

**Initial Characters**:
1. **Finn** - Curious orange fox with teal scarf
2. **Luna** - Lavender rabbit with yellow satchel
3. **Milo** - Playful panda with green backpack
4. **Ollie** - Wise owl with round glasses
5. **Coco** - Brave golden puppy with red bandana

**Character Bible**:
- Versioned designs
- Appearance specifications
- Personality traits
- Voice preferences
- Allowed variations and constraints

---

## Decision: Respect YouTube API Rate Limits & Terms

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Never bypass rate limits, never use undocumented endpoints, always follow API terms.

**Rationale**:
- **Compliance**: YouTube can suspend account for policy violations
- **Reliability**: Official APIs are stable
- **Support**: Official endpoints have documentation and support
- **Legal**: Terms compliance protects channel from strikes

**Implementation**:
- Official YouTube Data API v3 only
- OAuth 2.0 for authentication
- Respect quota allocations
- Implement exponential backoff for rate limit errors
- Monitor quota usage
- Alert if approaching limits

---

## Decision: Pydantic for Request/Response Validation

**Status**: ✅ APPROVED & IMPLEMENTED

**Decision**: Use Pydantic for automatic validation of all API requests and responses.

**Rationale**:
- **Type Safety**: Catch errors early with type hints
- **Validation**: Automatic checking of required fields, types, ranges
- **Documentation**: OpenAPI schema generated automatically
- **Performance**: Fast validation at API boundary
- **DX**: Excellent error messages for API consumers

**Usage**:
- Request schemas: `BaseModel` with field validators
- Response schemas: Separate read schemas with computed fields
- Nested validation: Support complex data structures

---

## Decision: FFmpeg as Primary Media Engine

**Status**: ✅ APPROVED & IMPLEMENTED (Architecture)

**Decision**: Use FFmpeg + FFprobe for all video/audio operations.

**Rationale**:
- **Standard**: Most widely used multimedia toolkit
- **Reliability**: Proven in production systems
- **Features**: Covers video rendering, encoding, audio mixing
- **Performance**: Highly optimized C implementation
- **Cost**: Free and open source

**Operations**:
- Scene composition (layering, transitions)
- Audio mixing (dialogue, music, effects)
- Encoding (H.264, AAC)
- Subtitle burning (optional)
- Format conversion

**Safety**:
- Use subprocess arrays (not shell strings)
- Validate input file paths
- Sanitize parameters
- Set timeouts for long operations

---

## Decision: Avoid Copyrighted Music; License Everything

**Status**: ✅ APPROVED & ARCHITECTURE (Phase 3)

**Decision**: Use only properly licensed music and sound effects.

**Rationale**:
- **Legal**: Copyright claims destroy monetization
- **Compliance**: YouTube Content ID system tracks music
- **Professionalism**: Licensed music improves production quality
- **Transparency**: Clear attribution where required

**Approach**:
- Maintain asset license registry
- Track provider, license type, commercial rights
- Verify before publication
- Block publication if license missing

**Music Sources** (examples, not exhaustive):
- Epidemic Sound
- Artlist
- YouTube Audio Library
- AudioJungle

---

## Decision: AI Disclosure When Required

**Status**: 🟡 DESIGN (Phase 4)

**Decision**: Follow YouTube policies and applicable laws regarding AI-generated content disclosure.

**Rationale**:
- **Transparency**: Viewers deserve to know content is AI-generated
- **Legal**: Emerging regulations require disclosure
- **Trust**: Honest approach builds better community
- **Platform**: YouTube provides AI disclosure field in metadata

**Implementation**:
- Dashboard toggle for AI disclosure
- Automatic disclosure for 100% AI content
- Manual override for mixed content
- Audit trail of disclosure decisions

---

## Decision: Made-for-Kids Classification is Owner's Choice

**Status**: ✅ APPROVED & ARCHITECTURE

**Decision**: Owner must explicitly set made-for-kids classification; never assumed.

**Rationale**:
- **Legal**: COPPA compliance requires accurate classification
- **Monetization**: Classification affects advertiser eligibility
- **Data**: YouTube restricts data collection for children's content
- **Responsibility**: Owner must decide based on actual audience

**Classification Factors**:
- Target audience age
- Content themes (violence, language, etc.)
- Animated characters (can suggest kids content but not determinative)
- Educational value
- Presentation style

---

## Decision: Semantic Versioning for Schema Changes

**Status**: 🟡 BACKLOG (Future)

**Decision**: Use semantic versioning (MAJOR.MINOR.PATCH) for API and schema versions.

**Rationale**:
- **Stability**: Clients know what to expect from version numbers
- **Compatibility**: MAJOR versions may break; MINOR adds features; PATCH fixes bugs
- **Communication**: Clear indication of change severity

**Current**: v0.1.0 (pre-release, rapid changes expected)

---

## Decision: Comprehensive Logging & Observability

**Status**: 🟡 DESIGN (Phase 6)

**Decision**: Implement structured logging with log aggregation readiness.

**Rationale**:
- **Debugging**: Easier to troubleshoot production issues
- **Monitoring**: Can set up alerts on error patterns
- **Audit**: Complete record of all actions for compliance
- **Performance**: Can identify bottlenecks

**Implementation**:
- Structured JSON logging (not human-only format)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Correlation IDs for tracing requests across services
- Redact sensitive data (API keys, tokens, emails)
- Rotation and retention policies

---

## Decision: No Real-Time Collaboration Features (Phase 1)

**Status**: ✅ APPROVED & DEFERRED

**Decision**: Skip real-time collaborative editing in Phase 1; focus on solo workflows.

**Rationale**:
- **Scope**: Phase 1 is foundation; can add collaboration later
- **Simplicity**: Easier to build, test, and deploy
- **MVP**: Single-user admin dashboard sufficient for launch

**Future** (Phase 5+):
- Real-time dashboard collaboration
- Comment threads on pending approvals
- Webhook notifications for team

---

## Decision: Alembic Migrations for Database Schema Versions

**Status**: ✅ APPROVED & PARTIAL (needs implementation)

**Decision**: Use Alembic for database schema versioning and migrations.

**Rationale**:
- **Traceability**: Each schema change is tracked
- **Rollback**: Can revert to previous schema if needed
- **Automation**: Can run migrations in CI/CD
- **Documentation**: Migration files serve as schema change history

**Implementation**:
- One migration per logical change
- Clear migration descriptions
- Test migrations up and down
- Never auto-generate in production

---

## Decision: No Automatic Provider Fallover

**Status**: ✅ APPROVED & IMPLEMENTED (Budget Layer)

**Decision**: If primary provider fails or hits budget limits, fail explicitly; don't silently retry with different provider.

**Rationale**:
- **Transparency**: Owner knows exactly why tasks failed
- **Cost Control**: No unexpected spending on fallover provider
- **Quality Variance**: Different providers have different quality; don't silently switch
- **Debugging**: Clear failure messages enable faster fixes

**Behavior**:
- Estimation fails: Block job and report to owner
- Job execution fails: Retry with same provider (exponential backoff)
- Budget exceeded: Block new jobs; alert owner
- Never retry with different provider automatically

---

## Deferred Decisions (Future Phases)

The following decisions are intentionally deferred to later phases:

| Decision | Phase | Reason |
|----------|-------|--------|
| Kubernetes for production | 6 | Local Docker sufficient for MVP |
| Machine learning for quality scoring | 5+ | Heuristics sufficient initially |
| Advanced analytics dashboard | 5+ | Basic metrics OK for now |
| Multi-language support | 5+ | English only for MVP |
| Community user uploads | Backlog | Focus on AI generation first |
| Revenue sharing models | Backlog | Monetization not primary goal |

---

## Review & Amendment

**Last Review**: 2026-12-22 (Initial)  
**Next Review**: After Phase 1 completion

**To Amend**: Create a new decision record or update existing one with rationale for changes.

---

**Document Owner**: Rishav Kumar  
**Status**: ACTIVE & EVOLVING  
**Confidence Level**: HIGH (all Phase 1 decisions stable)
