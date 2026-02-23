# PromptForge — Prompt Template Manager & Version Control System

A focused product for managing, versioning, and organizing AI prompt templates. Built as a demonstration of clean architecture, domain-driven design, and engineering best practices.

## 🎯 What It Does 

PromptForge lets you:
- **Create prompt templates** with `{{variable}}` placeholders  
- **Auto-version** — every template edit creates an immutable version snapshot  
- **Intelligent Auto-Tagging** — prompts are automatically classified into categories based on their content  
- **Organize** prompts into collections and tag them  
- **Test render** — fill in variables and preview the output  
- **Search & filter** by title, tags, or collection  
- **Dashboard** with aggregate statistics and recent activity

## 📐 Architecture

```
┌─────────────────────┐     ┌───────────────────────┐
│   React Frontend    │────▶│   Flask REST API       │
│   (Vite + React 19) │     │   (Blueprints)         │
│                     │     │                        │
│  • Dashboard        │     │  ┌──────────────────┐  │
│  • Prompt CRUD      │     │  │  API Routes       │  │
│  • Collections      │     │  │  (thin, no logic) │  │
│  • Template Render  │     │  └────────┬─────────┘  │
│  • Version History  │     │           │             │
└─────────────────────┘     │  ┌────────▼─────────┐  │
                            │  │  Service Layer    │  │
                            │  │  (business logic) │  │
                            │  └────────┬─────────┘  │
                            │           │             │
                            │  ┌────────▼─────────┐  │
                            │  │  SQLAlchemy ORM   │  │
                            │  │  (SQLite)         │  │
                            │  └──────────────────┘  │
                            └───────────────────────┘
```

### Layer Responsibilities

| Layer | Role | Rule |
|-------|------|------|
| **API Routes** | HTTP ↔ JSON translation | No business logic — delegates to services |
| **Schemas** | Validation & serialization | Marshmallow schemas enforce all input constraints |
| **Services** | Domain logic | Versioning, variable extraction, tag resolution |
| **Models** | Data representation | SQLAlchemy models with relationships and constraints |
| **Errors** | Exception hierarchy | Domain exceptions map to HTTP status codes |

## 🔑 Key Technical Decisions

### 1. Immutable Version History (Append-Only)
Every template edit creates a new `PromptVersion` record. Versions are never modified or deleted — this provides a complete audit trail. The `Prompt.current_version` integer tracks the latest version number, and a `UniqueConstraint` on `(prompt_id, version_number)` prevents corruption.

**Trade-off:** More storage usage, but guarantees data integrity and enables rollback features later.

### 2. Service Layer Pattern
Business logic lives in `app/services/`, not in route handlers. Routes are thin "controllers" that:
1. Validate input (via Marshmallow)
2. Call the service
3. Serialize the response

**Why:** Testable in isolation, change-resilient (swapping Flask for another framework only requires rewriting routes), and prevents logic duplication.

### 3. Template Engine with Regex
The `{{variable}}` syntax uses a simple regex (`\{\{\s*([a-zA-Z_]\w*)\s*\}\}`) rather than a templating library like Jinja2.

**Why:** Jinja2 is overkill (we don't need control flow), and a custom parser gives us precise control over validation and error messages. The regex is tested with 15 edge-case tests.

### 4. SQLite (Not PostgreSQL)
SQLite was chosen for zero-config deployment. The SQLAlchemy ORM abstracts the database — switching to PostgreSQL requires only changing `DATABASE_URL`.

**Trade-off:** No concurrent write support, but acceptable for a demo/single-user scenario.

### 5. Application Factory Pattern
The `create_app(config_name)` factory enables:
- Test isolation (each test gets a fresh app with in-memory SQLite)  
- Multi-config support (dev, test, production)  
- Avoidance of circular imports

### 6. CSS Design System (No Framework)
Vanilla CSS with custom properties instead of Tailwind/Bootstrap. This demonstrates control over the design system without framework lock-in.

### 7. Heuristic Auto-Classification
A custom tagging engine analyzes prompt content against a keyword map to automatically categorize prompts. This demonstrates a "smart" feature built with simple, predictable logic before jumping to expensive AI APIs.

### 8. Vite Proxy (No CORS in Dev)
The Vite dev server proxies `/api` requests to Flask, eliminating CORS complexity in development while Flask-CORS handles it for production.

## 🧪 Testing

```bash
# Run all 59 backend tests
cd backend
pip install -r requirements.txt
python -m pytest tests/ -v

# Verify frontend builds
cd frontend
npm install
npm run build
```

### Test Coverage

| Area | Tests | Focus |
|------|-------|-------|
| Template Engine | 15 | Variable extraction, rendering, validation, edge cases |
| Models | 8 | Creation, relationships, constraints, defaults |
| Services | 12 | CRUD, auto-versioning, tag resolution, search |
| API Integration | 24 | All endpoints, validation, 404s, rendering, stats |

## 🌐 Deployment

For instructions on how to deploy this application to **Vercel** with a cloud PostgreSQL database, see [DEPLOYMENT.md](./DEPLOYMENT.md).

## 🚀 Running Locally

### Backend
```bash
cd backend
pip install -r requirements.txt

# Initialize database
python -c "from app import create_app; from app.extensions import db; app = create_app(); app.app_context().push(); db.create_all()"

# Seed sample data
python seed.py

# Start server
python run.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** — the Vite proxy forwards API calls to Flask on port 5000.

## ⚠️ Known Limitations & Trade-offs

1. **No authentication** — appropriate scope for a demo; auth would be the first addition for production
2. **No pagination** — fine for demo scale; would add cursor pagination for >1000 prompts
3. **No WebSocket** — version updates require page refresh; would add real-time in a team version
4. **SQLite** — single-writer limitation; PostgreSQL for production
5. **No undo/rollback** — versions are tracked but no "revert to version N" feature yet

## 🤖 AI Usage Disclosure

This project was built with AI assistance (Antigravity/Claude). Specifically:
- **Architecture design** — AI proposed the layered service architecture  
- **Code generation** — Initial implementations generated with AI guidance  
- **Test writing** — Test cases suggested by AI, then reviewed and adjusted  
- **CSS design system** — Color palette and component styles AI-generated  

All generated code was:
1. **Critically reviewed** for correctness, consistency, and domain fit  
2. **Tested** — 59 automated tests verify behavior  
3. **Constrained** by AI guidance files (see `.agent/agents.md`)

## 📁 Project Structure

```
├── backend/
│   ├── app/
│   │   ├── __init__.py          # App factory
│   │   ├── extensions.py        # Flask extensions
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Marshmallow validation
│   │   ├── services/            # Business logic
│   │   ├── api/                 # REST endpoints
│   │   └── errors/              # Exception hierarchy
│   ├── tests/                   # 59 automated tests
│   ├── config.py                # Multi-env config
│   ├── run.py                   # Dev server entry
│   ├── seed.py                  # Sample data
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/          # Reusable UI components
│   │   ├── pages/               # Route-level pages
│   │   ├── services/            # API client
│   │   ├── hooks/               # Custom React hooks
│   │   ├── App.jsx              # Router
│   │   └── index.css            # Design system
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── .agent/
│   └── agents.md                # AI guidance constraints
└── README.md
```