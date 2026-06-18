# Agentic RTB Framework (ARTF) + LiftLine

A Go-based reference implementation of the IAB Tech Lab Agentic Real-Time Bidding (RTB) Framework, extended with **LiftLine** — an agentic advertising tool that quantifies incremental lift using causal impact analysis.

## Architecture

- **Language**: Go 1.23
- **Build system**: Go modules (`go.mod`)
- **Binary**: `artf-agent` (built from `./cmd/agent`)
- **Brand**: Platform-aligned design (#FE5000 orange, dark theme, Inter typography, McKinsey-grade minimal aesthetic)
- **Design**: No emojis, no gradients, typography-driven hierarchy, consistent "LiftLine" brand mark, restrained color palette

### Internal packages

| Package | Description |
|---|---|
| `internal/agent` | Core ARTF agent logic, gRPC service registration |
| `internal/handlers` | Mutation handlers for bid request/response processing |
| `internal/health` | Liveness/readiness health check handlers |
| `internal/mcp` | MCP (Model Context Protocol) interface wrapping the agent |
| `internal/web` | Web UI with embedded static files and HTML templates |
| `pkg/pb` | Protobuf-generated Go bindings |

### LiftLine components

| Component | Status | Description |
|---|---|---|
| Brand Dashboard | Implemented | Data-driven: 6 real campaigns with causal impact, revenue time series, pointwise/cumulative charts, external enrichment (weather/CCI/trends) |
| Platform Internal View | Implemented | Agent ops center: campaign lift summary table, horizontal bar chart, agent status, dynamic checkpoints |
| Chat Interface | Implemented (UI) | Conversational panel with XSS-safe DOM rendering, data-aware responses from real campaign metrics |
| Advertiser Confirmation | Implemented | ARTF orchestrator panel: campaign setup, covariates, recommendation card, approve/modify/reject |
| Causal Impact Data | Integrated | 6 synthetic campaigns (Asda, Carrefour, Rewe, Sephora, FNAC, Inditex) with 150-day time series, pre-computed counterfactuals, 95% CI |
| External Enrichment | Integrated | Temperature, precipitation, CCI, Google Trends, retail sales YoY, holidays — all visualized per campaign |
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
| `/liftline` | LiftLine dashboard (Brand + Platform Internal views) |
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
- `internal/web/static/liftline.html` — LiftLine dashboard (Brand + Platform Internal views), data-driven from JSON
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
