# ConX — Predictive Community Digital Twin

**Connecting members. Understanding communities. Designing better decisions.**

> **Project status:** Active development · Hackathon MVP. The database, digital twin engine, simulation and AI event advisory workflows have been implemented and exercised in backend tests. Native iOS UI development and frontend integration/testing are in progress. The administration portal and full deployment are not yet complete.

## Overview

ConX is a community intelligence platform designed for professional associations, with customer experience (CX) communities as its initial use case. It combines a personalized member application with a predictive community digital twin and an administrative decision-support engine.

Rather than relying solely on historical reports or intuition, association teams can explore emerging interests, identify unmet knowledge needs, evaluate proposed initiatives and compare alternative configurations before committing resources.

## Problem

Professional associations need to understand what their members want to learn, connect members with relevant expertise, and decide which initiatives to prioritize. Static member profiles and retrospective dashboards provide limited support for these decisions. Planning events without understanding demand may also lead to unused capacity or unmet registration demand.

## Our Solution

ConX connects member experiences and community-level decision support through a continuously updateable representation of member interests, skills, goals, preferences and permitted behavioral signals.

- **Member experience:** Personalized services, relevant professional connections, event discovery, book saving and visibility into the member's own digital twin.
- **Community intelligence:** Aggregate interest trends, knowledge gaps, expertise relationships and emerging opportunities.
- **Decision support:** AI-assisted event proposals, probabilistic demand simulation, scenario comparison, capacity optimization and explicit administrative approval.
- **Feedback loop:** Compare modeled responses with observed registrations or saves after publication, supporting future evaluation and model improvement.

## Core Capabilities

| Capability | Description | Status |
| --- | --- | --- |
| Authentication and access control | Supabase Auth, role-based access and PostgreSQL RLS | Backend implemented |
| Dynamic member digital twin | Declared interests, skills, goals and permitted interaction signals | Backend implemented |
| Community knowledge graph | Member, topic and relationship network | Backend implemented |
| Knowledge Circle | Explainable member recommendations based on similarity, complementary skills and goals | Backend implemented |
| Personalized services | Relevant event, book and service recommendations | Backend implemented |
| Predictive community intelligence | Aggregate interest history, trend forecasts and opportunity ranking | Backend tested |
| AI Strategic Advisor | Evidence-grounded event proposals using OpenAI | Live backend test passed |
| Monte Carlo simulation | Demand distributions, uncertainty intervals and sensitivity analysis | Backend tested |
| Scenario comparison | Compare alternative proposals using a common snapshot and random seed | Backend tested |
| Capacity planning | Adjustable risk tolerance, recommended capacity, occupancy and unmet demand | Backend tested |
| Decision lifecycle | Save, review, approve and publish scenarios; inspect feedback | Backend workflow tested |
| iOS member application | Native SwiftUI application designed in Figma | In development |
| Administration portal | React-based interface for community intelligence and decisions | Planned / pending integration |
| AI book discovery and verification | Recommend externally verified books | Deferred; catalog connectivity unresolved |
| End-to-end testing and deployment | UI integration, security verification and production readiness | Pending |

Existing book browsing and saving are part of the member application scope; only AI-generated discovery and external verification of new books are deferred.

## System Architecture

```mermaid
flowchart TD
    M[Member App - SwiftUI] -->|Auth and RPC| DB[Supabase - PostgreSQL]
    A[Admin Portal - React planned] -->|Auth| DB
    A -->|Admin JWT and HTTPS| API[FastAPI Digital Twin Engine]
    API -->|Server-side authorized access| DB
    DB --> T[Member Twin and Community Graph]
    T --> P[Predictive Community Intelligence]
    P --> O[OpenAI Strategic Advisor]
    T --> S[Monte Carlo Simulation]
    O --> S
    S --> C[Capacity and Decision Optimization]
    C --> L[Scenario Review and Publication]
    L --> DB
    DB --> F[Observed Feedback]
```

The diagram describes the target integrated architecture; frontend connections are still being implemented. The Python service uses authorized server-side credentials. Mobile and web clients must never contain service-role or OpenAI secrets.

## Digital Twin and Intelligence Engine

### 1. Dynamic Member Twin

Each eligible member has a digital representation containing declared interests, skills and goals, engagement indicators and permitted preference/interaction data. Supported interactions can update inferred topic weights, while explicit user overrides are protected. Consent and membership eligibility constrain participation in personalization, analytics and simulation.

### 2. Community Knowledge Graph

The engine builds a graph from eligible member twins, topics and relationships. Knowledge Circle recommendations combine similarity, complementary expertise and goal alignment. Simulation requests reconstruct the eligible population from a fresh database snapshot; continuous realtime synchronization is a future integration task.

### 3. Predictive Community Intelligence

Historical aggregate interest snapshots are used to estimate topic trends over a configurable horizon. The MVP uses an anchored linear trend, bounded to the valid interest range, and compares forecasts with a persistence baseline where sufficient history exists. Strategic topic ranking considers forecast interest, a goal-versus-skill gap proxy, positive interest growth and existing service supply.

### 4. AI Strategic Advisor

OpenAI receives aggregate topic evidence and proposes relevant event concepts with qualitative explanations. Proposed topic identifiers are validated against available evidence, and the numerical engine evaluates the scenarios. Strategic ranking and current-response simulation ranking are reported separately: the most popular event is not necessarily the best strategic opportunity. No initiative is automatically published.

### 5. Monte Carlo Simulation and Capacity Planning

The response model estimates each eligible member's response probability using a heuristic logistic model based on topic affinity, engagement, goal alignment, format and timing preferences. Repeated Bernoulli trials estimate the response distribution.

For events, accepted registrations are limited by capacity. The engine reports expected demand, expected registrations, a central 90% simulation interval, capacity-exceedance risk and expected unmet demand. The planner recommends a capacity satisfying the selected risk tolerance when feasible within the configured maximum.

### 6. Decision Lifecycle

```mermaid
flowchart LR
    A[Discover opportunity] --> B[Generate proposal]
    B --> C[Simulate and compare]
    C --> D[Optimize capacity]
    D --> E[Save scenario]
    E --> F[Admin approval]
    F --> G[Publish initiative]
    G --> H[Measure actual responses]
    H --> A
```

The feedback loop is a decision-support workflow, not an assertion that the model automatically retrains itself.

## Technology Stack

| Layer | Technology |
| --- | --- |
| iOS application | Swift, SwiftUI, Xcode; Supabase Swift SDK integration |
| Administration portal | React / TypeScript (planned) |
| Design and handoff | Figma, Figma MCP, VS Code |
| Database and identity | Supabase, PostgreSQL, Supabase Auth, Row-Level Security |
| Backend API | Python, FastAPI, Uvicorn, Pydantic |
| Modeling and simulation | NumPy, SciPy, NetworkX, pandas |
| Generative AI | OpenAI Responses API |
| Testing and API inspection | pytest, SQL assertions, Swagger UI, iOS Simulator |
| Version control | Git and GitHub |

## Repository Structure

```text
ConXproject/
├── ConXapp/                 # Xcode project and SwiftUI member application
│   ├── ConXapp.xcodeproj/
│   └── ConXapp/             # Swift source and application assets
├── digital-twin-engine/     # Python backend
│   ├── engines/             # Graph, forecasting, simulation and optimization
│   ├── models/              # Request, response and domain models
│   ├── services/            # Data loading, orchestration and AI integration
│   ├── routers/             # FastAPI endpoints
│   ├── tests/               # Backend tests
│   ├── config.py
│   ├── main.py
│   └── requirements.txt
├── .vscode/                 # Local development configuration, where present
└── README.md
```

SQL installation scripts are distributed with the backend development phases; retain them in a versioned migration directory. The React admin portal will be added as a separate application. The tree is a guide to the known project structure, not an exhaustive listing of the current branch.

## Getting Started

### Prerequisites

- Python 3.12 (development environment)
- A configured Supabase project with ConX schema, RLS, triggers and RPC functions
- OpenAI API key with API access for AI event recommendations
- macOS, Xcode and an installed iOS Simulator runtime for the mobile application

### 1. Backend Setup

From the cloned repository root:

```bash
cd digital-twin-engine
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Create a local `.env` from `.env.example` if available, or configure the following values:

```dotenv
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your_server_side_key
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=your_enabled_model_id
```

Use an OpenAI model compatible with the advisor's structured output implementation and enabled for your API project. Keep `.env` outside version control. Never use real credentials in the README.

The backend expects the earlier ConX SQL phases to be installed in dependency order (schema, security, onboarding, intelligence, simulation population, decision lifecycle and interest history). Demo seeding is optional and should be restricted to a test environment. A clean one-command database bootstrap is not yet documented or verified.

### 2. Run the API

```bash
python -m uvicorn main:app --reload --port 8001
```

- API: http://127.0.0.1:8001
- Swagger UI: http://127.0.0.1:8001/docs
- Health check: http://127.0.0.1:8001/health

Administrative endpoints require a valid Supabase access token belonging to an administrator. For an existing configured development environment, the local helper `local_admin_login.py` can generate a fresh token; enter it into Swagger's Authorize dialog without adding a second `Bearer` prefix. Do not commit or share access tokens or passwords.

### 3. Run the iOS Application

From the repository root on macOS:

```bash
open ConXapp/ConXapp.xcodeproj
```

Select the application scheme and an available iPhone Simulator, then press **Cmd + R**. Install the official Supabase Swift package through Xcode if not already resolved. Use only the project's publishable client key and URL in the app configuration. UI-to-backend integration is in progress; a successful build alone does not establish working authentication or all member workflows.

## API Reference

Interactive request and response schemas are available in Swagger UI. Selected implemented endpoints:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Backend connectivity check |
| POST | `/simulations/run` | Simulate one proposal |
| POST | `/simulations/compare` | Compare proposals |
| POST | `/predictive/capture` | Capture aggregate topic interests |
| POST | `/predictive/analyze` | Analyze trends and forecast interests |
| POST | `/advisor/recommend` | Generate and evaluate strategic proposals |
| POST | `/decision/simulate-and-save` | Simulate and persist a scenario |
| POST | `/decision/compare-and-save` | Compare and persist scenarios |
| GET | `/decision/scenarios` | List saved scenarios |
| GET | `/decision/scenarios/{scenario_id}` | Retrieve a scenario |
| POST | `/decision/scenarios/{scenario_id}/capacity` | Evaluate a capacity configuration |
| POST | `/decision/scenarios/{scenario_id}/apply-capacity` | Apply a proposed capacity to a new scenario |
| POST | `/decision/scenarios/{scenario_id}/approve` | Approve a scenario |
| POST | `/decision/scenarios/{scenario_id}/publish` | Publish an approved initiative |
| GET | `/decision/scenarios/{scenario_id}/feedback` | Compare modeled and observed responses |

Member functionality is exposed through Supabase RPCs including `complete_onboarding`, `get_my_digital_twin`, `get_knowledge_circle`, `get_personalized_services`, `follow_member`, `register_for_event`, `save_book`, and `track_interaction`. Consult installed SQL definitions for exact signatures and permissions.

## Example: AI Event Recommendation

In Swagger UI, authorize as an administrator and send `POST /advisor/recommend`:

```json
{
  "data_source": "synthetic",
  "horizon_weeks": 4,
  "kind": "event",
  "candidates_per_kind": 3,
  "format": "hybrid",
  "preferred_time": "evening",
  "capacity": 100,
  "max_capacity": 150,
  "risk_tolerance": 0.05,
  "runs": 10000,
  "seed": 42
}
```

Use event-only mode for the current MVP to avoid the deferred external book verification workflow. A fresh request may generate different event proposals. To approve and publish a recommendation, first persist its scenario through the decision lifecycle; recommendations themselves do not publish services.

## Demonstration Results

An archived backend demonstration used **500 synthetic member twins**, a **four-week interest forecast**, and **10,000 Monte Carlo trials per event**.

| AI-generated event topic | Strategic rank | Simulation rank | Expected registrations* | Recommended capacity | Capacity risk* |
| --- | ---: | ---: | ---: | ---: | ---: |
| Practical Data Analytics for Customer Experience Teams | 1 | 2 | 86.04 | 99 | 4.44% |
| Leading Customer Experience Improvement Across Teams | 2 | 3 | 84.58 | 98 | 4.66% |
| Turning Customer Feedback into Better Customer Experiences | 3 | 1 | 99.93 | 114 | 4.01% |

\* At the recommended capacity, conditional on the demo model and snapshot. These are simulated expectations, not real registrations or validated future outcomes.

The result illustrates how a knowledge gap and limited existing supply can elevate Data Analytics above a topic with higher modeled registration demand. For the third proposal, increasing capacity from 100 to 114 reduced modeled exceedance risk from 47.60% to 4.01%.

An observed-data request with insufficient history returned `insufficient_history` and no event or book recommendations, demonstrating that the tested path did not silently substitute synthetic data. The earlier combined event/book request returned `partial` because the external book catalog was unavailable, while AI event generation and evaluation succeeded.

## Testing and Validation

Run backend tests from `digital-twin-engine`:

```bash
python -m pytest tests/ -v
```

The development workflow includes SQL assertions, unit/API tests, live Swagger checks and frontend simulator tests. Previously exercised workflows include graph construction, recommendations, simulations, capacity planning, scenario approval/publication, AI event generation and insufficient-history handling. Re-run tests after integration; no current full-repository passing test count or CI status is asserted here.

Remaining validation includes complete mobile and admin journeys, negative authorization tests, consent and deletion behavior, realtime updates, concurrent operations and deployment checks.

## Privacy, Security and Responsible AI

- Use Supabase Auth, role checks and RLS; administrative actions require authorization.
- Respect member privacy preferences and eligible population filters. Keep synthetic and observed data separate.
- Use aggregate topic evidence for AI recommendations rather than raw personal profiles.
- Keep privileged credentials on the server and exclude secrets from Git.
- Require explicit administrator approval before publication.
- Present predictions as model-based estimates with assumptions and uncertainty, not guarantees.
- Treat the MVP as a prototype pending comprehensive security and privacy review.

## Known Limitations

- Synthetic history is illustrative; the response model and forecasts have not been calibrated against real association outcomes.
- Forecasts estimate aggregate interest trends; simulations use current individual member weights rather than projected future members.
- Response trials assume independent member decisions and exposure to the proposed initiative. Social influence, pricing and other contextual factors are not fully modeled.
- The goal-skill gap and strategic priority scores are heuristic indicators, not validated measures of demand or competence.
- Forecast and simulation reads may reflect different cohort states; feedback uses the currently eligible population rather than a guaranteed fixed historical cohort.
- AI book discovery is deferred because external catalog access failed during testing. Catalog verification would establish bibliographic matching, not licensing or availability.
- Frontend integration, automated history capture, realtime synchronization, deployment and full end-to-end testing remain in development.

## Development Roadmap

- [x] Database foundation, authentication and RLS
- [x] Member twin and interaction processing
- [x] Community graph and member/service recommendations
- [x] Monte Carlo simulation and scenario comparison
- [x] Capacity optimization and decision lifecycle
- [x] Predictive community intelligence
- [x] AI strategic event advisor and insufficient-history test
- [ ] Complete SwiftUI design system and member screens
- [ ] Integrate Supabase Swift SDK and verify member workflows
- [ ] Build and integrate the React administration portal
- [ ] Complete realtime synchronization and scheduled snapshots
- [ ] End-to-end testing, security review and deployment
- [ ] Future: restore AI book discovery and catalog verification
- [ ] Future: calibrate models using consented real-world outcomes

## Vision

ConX aims to move professional associations from reactive reporting toward evidence-informed community development. By combining personalized member experiences with transparent simulation and human-controlled decisions, it supports more relevant initiatives and better use of community resources.

---

**ConX** · Community Intelligence · Digital Twins · Decision Support
