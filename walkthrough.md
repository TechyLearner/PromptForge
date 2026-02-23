# PromptForge technical walkthrough: Engineering excellence in Prompt Management

## 🎙️ Introduction (1 Minute)
"Hello! I'm [Your Name], and today I'm presenting **PromptForge** — a focused tool for managing, versioning, and organizing AI prompt templates. In the next 10-15 minutes, we'll dive into the architecture, technical decisions, and engineering principles that make this project robust and extensible."

---

## 🏗️ 1. High-Level Architecture (2 Minutes)
"PromptForge follows a **Layered Clean Architecture**. We’ve separated concerns into three distinct layers on the backend to ensure change resilience and testability."

- **The API Layer (Routes):** These are thin controllers. Their only job is to handle HTTP requests, validate incoming JSON using Marshmallow schemas, and return JSON responses. No business logic lives here.
- **The Service Layer:** This is the heart of the application. It contains all business rules — like how a new version is created automatically when a template changes, or how variables are extracted from a string.
- **The Data Layer (Models):** We use SQLAlchemy ORM with SQLite. This provides a clean abstraction, making it easy to swap SQLite for PostgreSQL by changing a single environment variable.

---

## 📂 2. Project Structure (2 Minutes)

### Backend (`/backend/app/`)
- `api/`: Categorized blueprints (prompts, collections, tags, health).
- `services/`: Pure Python logic, decoupled from Flask.
- `models/`: Domain entities and relationships.
- `schemas/`: Input/output validation and serialization logic.
- `errors/`: A centralized exception hierarchy that maps domain errors to HTTP status codes.

### Frontend (`/frontend/src/`)
- `components/`: Pure UI components like `Toast`, `Layout`, and `Navbar`.
- `pages/`: Route-level containers that manage state and call APIs.
- `services/api.js`: A centralized client using the Fetch API, which handles global error catching and base URL management.

---

## 💡 3. Key Technical Decisions (4 Minutes)

### A. Immutable Version History
"Every time a user edits a prompt template, we don't overwrite the existing data. Instead, the Service Layer automatically creates a new `PromptVersion` record. This provides a perfect audit trail and ensures that researchers can always refer back to exactly what prompt was used for a specific experiment."

### B. Custom Regex Template Engine
"Instead of using a heavy library like Jinja2, I implemented a laser-focused regex parser (`backend/app/services/template_engine.py`). 
- **Reasoning:** We only need `{{variable}}` substitution, not complex loops or logic. 
- **Benefit:** It's incredibly fast, and we can provide precise validation errors for malformed tags."

### C. Application Factory Pattern
"The backend uses the `create_app()` factory. This allows us to spin up fresh, isolated app instances for every single test, ensuring no side effects and making the system highly reliable."

### D. Intelligent Auto-Tagging
"One of the standout features is the **Automatic Classification** system. When a user saves or updates a prompt without manually selecting tags, the `PromptService` automatically analyzes the content (title, description, and template) using a heuristic-based classifier and assigns relevant tags like `marketing`, `engineering`, or `code-gen` in a 1-word answer format. This improves discoverability without adding friction to the user's workflow."

---

## 🤖 4. AI Usage & Collaboration (2 Minutes)
"This project was developed in partnership with AI (Antigravity). I used AI for:
1. **Initial scaffolding:** Prototyping the layered structure.
2. **Boilerplate generation:** Schemas and models.
3. **Comprehensive Testing:** AI helped generate edge-case test data for the 59 automated tests.

**Crucially:** Every line of AI-generated code was critically reviewed. For example, AI originally didn't account for unique constraints on version numbers, which I manually added to the model layer to prevent data corruption."

---

## ⚠️ 5. Risks & Trade-offs (2 Minutes)

| Risk | Context | Mitigation Strategy |
| :--- | :--- | :--- |
| **No Authentication** | Deliberate scope for demo. | Flask-Login or JWT can be easily injected into the `api` decorators. |
| **SQLite Concurrency** | SQLite has a single-writer lock. | Acceptable for a demo; production would migrate to PostgreSQL (1-line config change). |
| **Pagination** | All data loaded at once. | Added a `limit` to the dashboard stats; for the main list, cursor pagination is next on the roadmap. |

---

## 🚀 6. Extension & Future Roadmap (2 Minutes)
"The system is designed to grow. Here is how we would add **'Rollback to Version N'**:
1. **Service Layer:** Add a `revert_to_version(prompt_id, version_id)` method.
2. **API Layer:** Expose a new `POST` endpoint on `/prompts/<id>/revert`.
3. **Frontend:** Add a 'Restore' button to the Version History table.

Because the logic is decoupled, this change would take less than an hour to implement and test."

---

## 🏁 Conclusion (1 Minute)
"PromptForge isn't just a CRUD app; it's a demonstration of how a simple product can be built with production-grade engineering principles. It's safe, change-resilient, and fully verified by over 50 automated tests. Thank you!"

Now moving to show the overview of code..