# Agentic RTB Framework (ARTF) + LiftLine

A Go-based reference implementation of the IAB Tech Lab Agentic Real-Time Bidding (RTB) Framework, extended with **LiftLine** — an agentic advertising tool that quantifies incremental lift using causal impact analysis.

## Architecture

- **Language**: Go 1.23
- **Build system**: Go modules (`go.mod`)
- **Binary**: `artf-agent` (built from `./cmd/agent`)
- **Brand**: Platform-aligned design with platform-blue (#00AEEF) accent, light theme (bg-slate-50), Inter typography
- **Design**: Light theme with white cards (rounded-[40px]), white sidebar, dark navy insight cards, glassmorphism chat, Agent Orb with gradient

### Internal packages

| Package | Description |
|---|---|
| `internal/agent` | Core ARTF agent logic, gRPC service registration |
| `internal/handlers` | Mutation handlers for bid request/response processing |
| `internal/health` | Liveness/readiness health check handlers |
| `internal/mcp` | MCP (Model Context Protocol) interface wrapping the agent |
| `internal/web` | Web UI with embedded static files and HTML templates |
| `pkg/pb` | Protobuf-generated Go bindings |

### LiftLine versions

| Version | Route | Description |
|---|---|---|
| v2 (Current) | `/liftline-v2` | Hackathon_UI reference-matched redesign: LIGHT theme (bg-slate-50), white sidebar, white cards (rounded-40px), dark navy insight cards, glassmorphism chat, Agent Orb. Sidebar: Dashboard, Narrative, Incrementality, ARTF Agents, Platform Internal, Experiments, Settings. Single advertiser (Mars Inc.) with 6 product campaigns at Asda in GBP. |
| v1 (Legacy) | `/liftline` | Original tabbed layout with 5 views + guide, welcome modal, scenario builder, ARTF container view. Multi-brand (6 CPG companies). Orange (#FE5000) accent. |

### LiftLine v2 capabilities

| Feature | Description |
|---|---|
| Sidebar Navigation | White sidebar with Platform blue active states, Analytics (Dashboard, Narrative, Incrementality), Operations (ARTF Agents, Platform Internal), and Tools (Experiments, Settings) |
| Single Advertiser Model | Mars Inc. with 6 product campaigns: M&M's, Mars Bars, Snickers, Twix, Maltesers, Milky Way |
| Causal Impact Chart | Actual vs. Counterfactual with 95% CI band, pre/post split |
| Campaign Cards | Clickable cards for all 6 Mars products, loads campaign data into main chart |
| Agentic Insights | Recommendation and Alert cards with confidence scores and actionable buttons |
| Scenario Simulation | Spend shift slider (-50% to +100%) |
| Narrative Mode | 4-step scrollytelling: Baseline Reality, Intervention, Incremental Truth, Decision |
| Incrementality Lab | Per-product mini bar charts showing pointwise effect |
| ARTF Agents | Orchestrator pipeline (4 agents), decision log, agent status, pending approvals |
| Platform Internal | Portfolio KPIs, lift comparison bar chart, product performance table, revenue share doughnut, ops alerts |
| Agent Orb | Floating action button with pulse animation, opens chat panel |
| Chat Panel | Slide-in conversational panel with suggestion chips and data-aware responses |
| Approval Modal | Human-in-the-loop budget reallocation approval with projected impact |
| ARTF Compliance | Framework badges and zero-bias protocol indicators |

### LiftLine v1 components

| Component | Status | Description |
|---|---|---|
| Brand Dashboard | Implemented | Mars Chocolate single-campaign view: causal impact at Asda, revenue time series, pointwise/cumulative charts, external enrichment (weather/CCI/trends) |
| Retailers View | Implemented | Asda retail media monetization: 6 brand campaigns (Mars, Nestlé, P&G, Unilever, Kellogg's, Danone), brand revenue share doughnut, category revenue chart, network health, automated insights |
| MMM / Dual Model | Implemented | Media Mix Model with dual methodology comparison (Causal vs MMM), channel contribution doughnut, cross-method validation table, saturation curves |
| ARTF Container | Implemented | Container architecture diagram (4-layer), agent lifecycle pipeline, ARTF compliance matrix, measurement config, mutation log, resource utilization |
| Platform Internal View | Implemented | Agent ops center: campaign lift summary table, horizontal bar chart, agent status, dynamic checkpoints |
| Platform Guide | Implemented | Interactive walkthrough ("i" tab): 7-section guide covering platform overview, each tab's purpose, KPI explanations, chart interpretations, and a full glossary of key concepts |
| Chat Interface | Implemented (UI) | Conversational panel with XSS-safe DOM rendering, data-aware responses from real campaign metrics |
| Advertiser Confirmation | Implemented | ARTF orchestrator panel: campaign setup, covariates, recommendation card, approve/modify/reject |
| Causal Impact Data | Integrated | 6 CPG brand campaigns at Asda (Mars Chocolate, Nestlé, Unilever, P&G, Kellogg's, Danone) with 150-day time series, pre-computed counterfactuals, 95% CI, all GBP |
| External Enrichment | Integrated | Temperature, precipitation, CCI, Google Trends, retail sales YoY, holidays — all visualized per campaign |
| Role Selector | Implemented | Welcome overlay on first visit: 3-card role picker (Brand/Retailer/Platform Internal), sessionStorage persistence, auto-dismissed on return visits |
| Scenario Builder | Implemented | Cross-campaign budget reallocation sliders (-50% to +50%), weighted projected metrics (revenue, lift, best performer, efficiency), comparison bar chart, total budget tracker with imbalance warning, Apply to Decision Panel flow with full scenario propagation to ARTF approval workflow |
| UX Enhancements | Implemented | Tab subtitles, dismissible compliance strip, chat suggestion chips, campaign list hint, guide hint banner for returning visitors, labeled FAB ("Decide"), slideUp submit animation |
| URL Deep-Linking | Implemented | `?view=brand\|retailer\|mmm\|container\|platform\|guide` URL parameter routing; `history.replaceState` updates URL on tab switch for shareable links |
| Causal Impact Engine | Reference | tfcausalimpact library in `reference/tfcausalimpact/` |
| LLM Gateway | Planned | Rate limiting, token management, guardrails |
| Auth & RBAC | Planned | JWT sessions, role-based access control |

### Data pipeline (attached_assets/)

| File | Purpose |
|---|---|
| `causal_impact_data_*.json` | 6-campaign synthetic dataset with 150 rows each (90 pre + 60 post), causal impact estimates, external enrichment |
| `generate_synthetic_data_*.py` | Generates realistic Retail Media A/B test data with seasonality, weather, macro signals |
| `build_liftline_ui_*.py` | Full causal impact UI builder (HTML/JS/CSS) |
| `ab_test_causal_extract_*.py` | Platform Hive/Presto data extraction (v2 with pre-period, dedup fix) |
| `validate_causal_data_*.py` | 7-check data quality validation (structure, periods, outcomes, continuity, scale, A/B logic) |
| `query_*.sql` | Presto CTAS query for `analytics_db.ab_test_causal_impact_daily` |
| `bundle_standalone_*.py` | Bundles standalone HTML with inlined data |

## Running

The workflow command runs the agent with Web + MCP on port 5000 (required for Replit preview):

```
go run ./cmd/agent --enable-mcp --enable-web --web-port=5000 --health-port=8080 --listen=0.0.0.0
```

### Service ports (development)

| Service | Port |
|---|---|
| Web UI + MCP | 5000 (bound to 0.0.0.0) |
| gRPC | 50051 |
| Health checks | 8080 |

### Web routes

| Route | Description |
|---|---|
| `/` | ARTF Extend RTB Tool (original) |
| `/liftline` | LiftLine dashboard (Brand, Retailers, MMM/Dual, ARTF Container, Platform Internal views) |
| `/story` | LiftLine scrollytelling story (Shorthand-style) |
| `/presentation` | LiftLine animated presentation (Visme-style) |
| `/immersive` | LiftLine 3D spatial data experience (Flow Immersive-style) |
| `/spec` | ARTF specification reference |
| `/container` | Container deployment guide |
| `/api/samples` | Sample ORTB payloads API |
| `/mcp` | MCP endpoint (when enabled) |

## Deployment

Configured for autoscale deployment:
- **Build**: `go build -o artf-agent ./cmd/agent`
- **Run**: `./artf-agent --enable-mcp --enable-web --web-port=5000 --health-port=8080 --listen=0.0.0.0`

## Key files

- `cmd/agent/main.go` — Entry point; parses flags, starts all enabled services
- `internal/web/handler.go` — Web UI routes (including LiftLine) and sample ORTB payloads
- `internal/web/static/liftline.html` — LiftLine dashboard (5-tab: Brand, Retailers, MMM/Dual, ARTF Container, Platform Internal), data-driven from JSON
- `internal/web/static/causal_impact_data.json` — 6-campaign causal impact dataset (1.4MB, 900 rows)
- `internal/web/templates/index.html` — ARTF tester main page
- `internal/web/static/story.html` — Scrollytelling narrative page (Shorthand-style)
- `internal/web/static/presentation.html` — Animated slide presentation (Visme-style)
- `internal/web/static/immersive.html` — Three.js 3D spatial data experience (Flow Immersive-style)
- `internal/web/static/` — Static assets (spec.html, container.html)
- `docs/architecture.md` — Full LiftLine platform architecture document
- `reference/tfcausalimpact/` — TensorFlow CausalImpact library (reference)
- `proto/` — Protobuf schema files
- `samples/` — Example ORTB payload JSON files

## Security (MVP)

- XSS-safe chat rendering using DOM APIs (textContent/createElement)
- Security headers: X-Content-Type-Options, X-Frame-Options, Referrer-Policy
- HTML entity escaping on all user inputs
- Architecture doc clearly separates implemented vs. planned security features
