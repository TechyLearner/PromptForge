# AI Agent Guidance — PromptForge

This file constrains AI agents working on this codebase. All generated code MUST comply with these rules.

## Architecture Rules

### Layered Architecture (STRICT)
1. **API routes** (`app/api/`) must NEVER contain business logic. They:
   - Validate input via Marshmallow schemas
   - Delegate to service functions
   - Serialize and return the response
2. **Services** (`app/services/`) contain ALL business logic:
   - Auto-versioning happens ONLY in `prompt_service.py`
   - Variable extraction happens ONLY in `template_engine.py`
   - Services call models; models never call services
3. **Models** (`app/models/`) are data representations only. No business logic in models.
4. **Schemas** (`app/schemas/`) handle ALL input validation. Never validate in routes manually.

### Forbidden Patterns
- ❌ Raw SQL queries — always use SQLAlchemy ORM
- ❌ Business logic in route handlers
- ❌ Global mutable state outside Flask app context
- ❌ `from app.models import *` — always import specific models
- ❌ Catching generic `Exception` without re-raising or logging
- ❌ Hardcoded configuration values — use `config.py`

## Coding Standards

### Python (Backend)
- PEP 8 compliance
- Type hints on all function signatures
- Docstrings on all public functions (Google style)
- Module-level docstrings explaining purpose
- Use `logging.getLogger(__name__)` — never `print()`
- Use domain exceptions (`NotFoundError`, `ValidationError`) — never `abort()`

### JavaScript (Frontend)
- Functional components only — no class components
- Named exports for components, default export for pages
- Prop types documented via JSDoc or inline comments
- API calls only through `services/api.js` — never direct `fetch`
- State updates must be immutable (`{ ...obj }`, not mutation)

## Testing Requirements
- Every service function must have at least one test
- Every API endpoint must have a happy-path and error-case test
- Template engine edge cases must be covered (empty string, no vars, mismatched braces)
- Tests must use the `testing` config (in-memory SQLite)
- No test should depend on execution order

## Error Handling
- All API errors return structured JSON: `{ "error": "Type", "message": "...", "errors": {...} }`
- Use `app/errors/exceptions.py` for domain errors
- Log warnings for client errors, errors for server failures
- Never expose stack traces to the client

## Change Safety
- Adding a new entity requires: model → schema → service → route → tests
- Adding a field to an existing model requires a migration
- Modifying a service function requires updating its tests
- Never delete a public API endpoint without deprecation

## Template Engine Rules
- Variable syntax: `{{variable_name}}`
- Variable names: `[a-zA-Z_][a-zA-Z0-9_]*`
- Rendering MUST fail if required variables are missing (never silently skip)
- Template validation checks for mismatched braces
