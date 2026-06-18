# LiftLine Platform Architecture

## Overview

LiftLine is an agentic advertising platform that quantifies incremental lift using Bayesian causal impact analysis. Built on top of the IAB Tech Lab's Agentic RTB Framework (ARTF), it provides real-time incrementality projections, proactive optimization recommendations, and strategic context through MMM baselines and NLP-powered sentiment analysis.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        LiftLine Platform                                │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                     Frontend Layer (Go Templates)                │   │
│  │                                                                  │   │
│  │  ┌─────────────────────┐    ┌─────────────────────────────────┐ │   │
│  │  │  Brand/Advertiser   │    │     Platform Internal View        │ │   │
│  │  │  Dashboard          │    │     (Agent Ops & Monitoring)     │ │   │
│  │  │  - Lift Curves      │    │     - ARTF Agent Status         │ │   │
│  │  │  - Spend Sliders    │    │     - Campaign Aggregates       │ │   │
│  │  │  - MMM Baselines    │    │     - Checkpoint Management     │ │   │
│  │  │  - Chat Interface   │    │     - Cross-Channel Learning    │ │   │
│  │  └─────────────────────┘    └─────────────────────────────────┘ │   │
│  │                                                                  │   │
│  │  ┌──────────────────────────────────────────────────────────┐   │   │
│  │  │              Conversational AI Interface                  │   │   │
│  │  │  - Natural language queries about lift & spend            │   │   │
│  │  │  - Proactive nudges & recommendations                    │   │   │
│  │  │  - Scenario simulation ("what if" planning)              │   │   │
│  │  └──────────────────────────────────────────────────────────┘   │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                     API & Security Layer (Go)                    │   │
│  │                                                                  │   │
│  │  ┌───────────────┐ ┌──────────────┐ ┌────────────────────────┐  │   │
│  │  │ LLM Gateway   │ │ Auth & RBAC  │ │ Input Sanitization     │  │   │
│  │  │ - Rate limit  │ │ - JWT tokens │ │ - Prompt injection     │  │   │
│  │  │ - Token mgmt  │ │ - Role-based │ │   detection            │  │   │
│  │  │ - Retry logic │ │   access     │ │ - XSS/SQL prevention   │  │   │
│  │  └───────────────┘ └──────────────┘ │ - Output validation    │  │   │
│  │                                      └────────────────────────┘  │   │
│  │  ┌───────────────────────────────────────────────────────────┐   │   │
│  │  │               Eval & Observability                        │   │   │
│  │  │  - Response quality scoring                               │   │   │
│  │  │  - Hallucination detection                                │   │   │
│  │  │  - Audit logging (all LLM interactions)                   │   │   │
│  │  │  - Latency & cost tracking                                │   │   │
│  │  └───────────────────────────────────────────────────────────┘   │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                   Analytics Engine Layer                         │   │
│  │                                                                  │   │
│  │  ┌──────────────────┐  ┌───────────────┐  ┌──────────────────┐  │   │
│  │  │ Causal Impact    │  │ MMM Baseline  │  │ NLP/Sentiment    │  │   │
│  │  │ Engine           │  │ Service       │  │ Engine           │  │   │
│  │  │ (tfcausalimpact) │  │ - Macro trend │  │ - Review mining  │  │   │
│  │  │ - Lift quant.    │  │   context     │  │ - Social listen  │  │   │
│  │  │ - Counterfactual │  │ - Channel mix │  │ - Sentiment      │  │   │
│  │  │   prediction     │  │   baselines   │  │   scoring        │  │   │
│  │  │ - Statistical    │  │ - Spend       │  │ - Trend detect.  │  │   │
│  │  │   significance   │  │   attribution │  │ - Predictive     │  │   │
│  │  └──────────────────┘  └───────────────┘  │   signals        │  │   │
│  │                                            └──────────────────┘  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                   ARTF Integration Layer (Go + gRPC)             │   │
│  │                                                                  │   │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐  │   │
│  │  │ RTBExtensionPoint│  │ MCP Agent        │  │ Health Check  │  │   │
│  │  │ (gRPC Service)   │  │ (LLM Interface)  │  │ Service       │  │   │
│  │  │ - GetMutations   │  │ - extend_rtb     │  │ - /health/*   │  │   │
│  │  │ - Bid Shading    │  │ - Tool calls     │  │ - Readiness   │  │   │
│  │  │ - Segment Activ. │  │                  │  │               │  │   │
│  │  │ - Deal Mgmt      │  │                  │  │               │  │   │
│  │  └──────────────────┘  └──────────────────┘  └───────────────┘  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend Layer

**Technology**: Go HTML templates + embedded static assets (CSS/JS)
**Brand**: Platform-aligned (`#FE5000` orange, dark theme, Proxima Nova typography)

#### Brand/Advertiser Dashboard
- **Lift Curve Visualization**: Interactive time-series chart showing observed vs. counterfactual (predicted) outcomes. Highlights the causal effect zone with confidence intervals.
- **Spend Optimization Sliders**: Drag-to-adjust budget allocation across channels. Real-time lift projection updates using scenario simulation.
- **MMM Baseline Overlay**: Media Mix Model macro trends as background context layer. Shows what portion of performance is baseline vs. ad-driven.
- **Campaign Cards**: Per-campaign summary tiles showing lift %, p-value, spend, and LiftLine's recommendation (increase/decrease/hold).
- **Human Checkpoints**: Approve/reject buttons for budget shifts, experiment proposals, and objective changes per ARTF's human-in-the-loop design.

#### Platform Internal View
- **ARTF Agent Monitor**: Real-time status of LiftLine as an ARTF agent — mutations proposed, accepted, rejected. gRPC connection health.
- **Campaign Aggregates**: Cross-advertiser view of lift performance, spend efficiency, and agent accuracy.
- **Checkpoint Management**: Queue of pending human approvals with context (why LiftLine is recommending this action).
- **Cross-Channel Learning**: Historical pattern display showing how the system's recommendations have improved over time.

#### Conversational Interface
- **Chat Panel**: Persistent side panel for natural language queries
- **Query Types**:
  - Diagnostic: "Why did lift drop on Campaign X?"
  - Predictive: "What happens if I shift 20% to Channel B?"
  - Exploratory: "Show me top-performing segments last quarter"
- **Proactive Nudges**: System-initiated recommendations ("Based on recent lift trends, consider reallocating budget from Channel A to B")

### 2. API & Security Layer

#### LLM Gateway (`internal/llm/gateway.go`)
- Centralized LLM API proxy
- **Rate Limiting**: Per-user and global request limits (token bucket algorithm)
- **Token Management**: Track token consumption, enforce budget caps
- **Retry Logic**: Exponential backoff with jitter for API failures
- **Model Selection**: Route queries to appropriate model based on complexity

#### Input Sanitization (`internal/llm/sanitize.go`)
- **Prompt Injection Detection**:
  - Pattern matching for known injection vectors (role hijacking, instruction override, delimiter attacks)
  - Semantic similarity scoring against known attack templates
  - Multi-layer defense: input validation → system prompt hardening → output filtering
- **Content Filtering**:
  - Block requests containing code execution attempts
  - Reject queries attempting to access system prompts or internal configuration
  - Sanitize all user inputs before LLM context inclusion
- **XSS/SQL Prevention**:
  - HTML entity encoding for all rendered outputs
  - Parameterized queries only (no string interpolation in data queries)
  - CSP headers on all web responses

#### Output Validation (`internal/llm/validate.go`)
- **Hallucination Guard**: Cross-reference LLM claims against actual data in the system
- **Numeric Verification**: Validate any numbers/percentages cited match source data
- **Response Structure Enforcement**: Ensure outputs conform to expected schema
- **PII Detection**: Scan responses for personally identifiable information before display

#### Auth & RBAC (`internal/auth/`)
- **Role Definitions**:
  - `brand_viewer`: Read-only access to own campaign data
  - `brand_manager`: Can approve/reject recommendations, adjust budgets
  - `platform_analyst`: Read access to cross-brand aggregates
  - `platform_admin`: Full platform access including agent configuration
- **Session Management**: JWT tokens with short expiry, refresh token rotation
- **Audit Trail**: Every action logged with user, timestamp, and context

### 3. Analytics Engine Layer

#### Causal Impact Engine
- **Library**: tfcausalimpact (Python, via HTTP microservice or embedded)
- **Flow**:
  1. Receive campaign time-series data (impressions, conversions, spend)
  2. Define pre-period (before campaign change) and post-period (after)
  3. Build Bayesian structural time-series model (Local Level + Linear Regression)
  4. Fit on pre-period data using Variational Inference
  5. Generate counterfactual prediction for post-period
  6. Calculate point effect, cumulative effect, and p-value
  7. Return lift quantification with confidence intervals
- **MVP**: Runs analysis on sample/demo data; production connects to real campaign data
- **Output**: Lift %, absolute lift, cumulative impact, statistical significance

#### MMM Baseline Service
- Provides macro-level media mix context
- Shows channel-level spend attribution baselines
- Enables "what portion is organic vs. ad-driven" insights
- MVP: Static model outputs; production integrates with MMM platforms

#### NLP/Sentiment Engine
- **Sources**: Product reviews, social media mentions, brand sentiment feeds
- **Capabilities**:
  - Sentiment scoring (positive/negative/neutral with confidence)
  - Trend detection (sentiment shifts correlated with campaign timing)
  - Topic extraction (what aspects of the brand are people talking about)
  - Predictive signals (sentiment leading indicators for lift changes)
- **MVP**: Simulated sentiment data with real NLP pipeline structure
- **Production**: API integrations with review platforms, social listening tools

### 4. ARTF Integration Layer

LiftLine operates as an ARTF-compliant agent that:
- Proposes bid mutations based on lift analysis (via `GetMutations` gRPC)
- Exposes recommendations through MCP for LLM-based orchestrators
- Maintains human-in-the-loop checkpoints per ARTF specification
- Reports health status via standard `/health/*` endpoints

**LiftLine as ARTF Agent Intents**:
- `ACTIVATE_SEGMENTS`: Recommend audience segments showing high incremental lift
- `ACTIVATE_DEALS`: Propose deals on inventory demonstrating strong causal impact
- `ADJUST_DEAL_FLOOR`: Optimize pricing based on lift-to-spend efficiency
- `BID_SHADE`: Adjust bid prices using lift-informed value estimation

## LLM Security & Guardrails

### Threat Model
| Threat | Mitigation |
|---|---|
| Prompt injection (direct) | Multi-pattern detection, system prompt isolation, input length limits |
| Prompt injection (indirect) | Sanitize all data before LLM context inclusion, no raw data in prompts |
| Jailbreaking | Strict system prompt, output validation, response filtering |
| Data exfiltration | RBAC enforcement, no raw data in LLM responses, PII scanning |
| Denial of service | Rate limiting, token budgets, request queuing |
| Malicious code injection | No code execution from LLM outputs, all outputs rendered as text |
| Hallucinated metrics | Cross-reference against source data, numeric validation |

### Eval Framework
- **Response Quality Metrics**:
  - Relevance score: Does the answer address the user's question?
  - Accuracy score: Do cited numbers match actual data?
  - Actionability score: Does the response include clear next steps?
- **Safety Metrics**:
  - Injection resistance: Automated red-team testing battery
  - PII leakage rate: Automated scanning of all responses
  - Compliance adherence: Responses stay within advertising guidelines
- **Operational Metrics**:
  - Latency p50/p95/p99
  - Token consumption per query type
  - Error rate and retry frequency

### Guardrail Implementation
```
User Input
    │
    ▼
┌──────────────┐
│ Input Filter  │ ← Length limits, encoding validation, injection patterns
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Context Build │ ← Sanitized data only, no raw DB content
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ LLM Call      │ ← Hardened system prompt, temperature control
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Output Filter │ ← PII scan, hallucination check, format validation
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Audit Log     │ ← Full request/response logged with metadata
└──────┬───────┘
       │
       ▼
   User Response
```

## Data Flow

### Campaign Lift Analysis Flow
1. Campaign data ingested (time-series: daily impressions, conversions, spend)
2. Causal Impact Engine runs counterfactual analysis
3. Results enriched with MMM baseline context
4. NLP engine adds sentiment overlay
5. LiftLine generates recommendation
6. Displayed in dashboard with chat-ready context
7. Human reviews at checkpoint → approve/reject/modify
8. If approved, ARTF agent applies mutations to bid stream

### Conversational Query Flow
1. User types question in chat panel
2. Input sanitized and injection-checked
3. Query classified (diagnostic/predictive/exploratory)
4. Relevant data fetched from analytics engines
5. LLM generates response with data context
6. Output validated against source data
7. Response rendered with supporting visualizations
8. Interaction logged for cross-campaign learning

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Go HTML templates, Chart.js, vanilla JS |
| API Server | Go (net/http), existing ARTF web server |
| Causal Engine | Python (tfcausalimpact), served via HTTP |
| NLP/Sentiment | Python (transformers/spaCy), served via HTTP |
| ARTF Agent | Go (gRPC), existing implementation |
| LLM Integration | OpenAI/Anthropic API via Go gateway |
| Data Storage | SQLite (MVP), PostgreSQL (production) |
| Auth | JWT (Go), RBAC middleware |

## MVP Scope (Current Build)

For the MVP, LiftLine is added as a tab within the existing ARTF web UI:

### Implemented
1. **Brand Dashboard Tab**: Lift curves with sample data, spend sliders, MMM overlay, campaign cards
2. **Platform Internal Tab**: Agent monitoring, checkpoint queue, aggregate view
3. **Chat Interface**: Conversational panel with placeholder responses (UI structure in place)
4. **XSS-Safe Rendering**: All chat inputs and outputs use safe DOM methods (textContent/createElement), no innerHTML for user or LLM content
5. **Security Headers**: X-Content-Type-Options, X-Frame-Options, Referrer-Policy on LiftLine handler
6. **Sample Data**: Pre-computed causal impact results for demo campaigns
7. **Platform Brand Styling**: Full visual alignment with platform.com (#FE5000, dark theme, Inter font)
8. **Navigation**: LiftLine link added to ARTF main page, cross-navigation between views

### Planned (Future Work)
1. **LLM Gateway** (`internal/llm/gateway.go`): Rate limiting, token management, model routing — not yet implemented
2. **Input Sanitization** (`internal/llm/sanitize.go`): Prompt injection detection, content filtering — not yet implemented
3. **Output Validation** (`internal/llm/validate.go`): Hallucination guard, numeric verification, PII scanning — not yet implemented
4. **Auth & RBAC** (`internal/auth/`): JWT sessions, role-based access, audit trail — not yet implemented
5. **Causal Impact Engine**: Python microservice integration with tfcausalimpact — reference library cloned, integration pending
6. **NLP/Sentiment Engine**: Real sentiment analysis pipeline — UI mockup in place, backend pending
7. **Scenario Simulation**: Parallel "what if" modeling — UI placeholder in place, engine pending
8. **CSP Headers**: Full Content-Security-Policy — pending due to inline scripts in current MVP
