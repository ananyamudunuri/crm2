# CRM App

## Overview

This repository contains a customer relationship management (CRM) application composed of:

- `backend/`: FastAPI-based REST API and PostgreSQL persistence layer
- `frontend/`: React single-page application (SPA) for customer, contact, note, and affiliation management
- `docker-compose.yml`: local orchestration for backend, frontend, and PostgreSQL

The system supports customer lifecycle management, contact management, affiliation mapping, and historical notes.

---

## Key Features

- Customer CRUD with search, filtering, soft delete, and reactivation
- Contact management linked to customers, including primary contact handling
- Affiliation management between customer records
- Customer notes capture activity, follow-ups, and comments
- Health check, request logging, and database initialization on startup
- React frontend with service layer, hooks, and context state management

---

## Technology Stack

### Backend

- Python 3.11
- FastAPI
- SQLAlchemy ORM
- PostgreSQL
- Pydantic / `pydantic-settings`
- Uvicorn
- Docker

### Frontend

- React 19
- Axios
- React Router DOM
- React Scripts
- CSS modules and component-based styling

### DevOps

- Docker Compose for local multi-service orchestration
- PostgreSQL container
- Backend and frontend containers share a Docker network

---

## Architecture

The CRM App is organized into three main layers:

- **Frontend UI**: React application communicates with the backend via REST API.
- **Backend API**: FastAPI exposes `/api/v1` endpoints and manages request lifecycles.
- **Persistence Layer**: PostgreSQL stores customers, contacts, notes, affiliations, and audit logs.

### Architecture Diagram

```mermaid
flowchart LR
  A[User Browser] -->|UI actions| B[React Frontend]
  B -->|Axios HTTP requests| C[FastAPI Backend]
  C -->|SQLAlchemy ORM| D[PostgreSQL Database]
  C -->|Health check / metrics| E[Logs & Monitoring]
  subgraph Frontend
    B
  end
  subgraph Backend
    C
  end
  subgraph Database
    D
  end
  style A fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#bbf,stroke:#333,stroke-width:1px
  style C fill:#8f8,stroke:#333,stroke-width:1px
  style D fill:#ffd700,stroke:#333,stroke-width:1px
```

---

## System Design

### Domain Model

#### Customer

- `customer_id` (UUID)
- `customer_name`
- `industry`
- `phone`, `email`, `location`, `website`, `linkedin_url`
- `no_of_employees`, `established_year`
- `status` (ACTIVE / INACTIVE / SUSPENDED)
- `created_by`, `created_at`, `updated_at`, `version`

#### Contact

- `contact_id` (UUID)
- `customer_id` (FK -> customers)
- personal details: first name, last name, title, department
- email, phone, mobile, fax
- address fields
- `is_primary` flag
- `status`, `created_by`, `created_at`, `updated_at`

#### Affiliation

- `affiliation_id` (UUID)
- `parent_customer_id` and `affiliate_customer_id` relationships
- `relationship_type` (AFFILIATE / SUBSIDIARY / PARTNER / VENDOR)
- `notes`, `status`, metadata fields

#### CustomerNote

- `note_id` (UUID)
- `customer_id` (FK -> customers)
- `note_text`, `note_type`
- `created_by`, `created_at`, `is_edited`, `edited_at`, `edited_by`

#### AuditLog

- `log_id` (auto increment)
- `table_name`, `record_id`, `action`, `old_data`, `new_data`
- `changed_by`, `changed_at`, `ip_address`, `user_agent`

---

## Backend Technical Design

### Request Lifecycle

1. FastAPI receives an HTTP request.
2. Request enters `app.main` middleware for logging.
3. Dependency injection uses `app.database.get_db()` to create a SQLAlchemy session.
4. Request is routed to the matching router under `/api/v1`.
5. CRUD logic executes using ORM models.
6. Response is returned as JSON.
7. DB session is committed or rolled back, then closed.

### Startup / Shutdown

- Backend uses `asynccontextmanager` lifespan in `backend/app/main.py`.
- On startup, `init_db()` creates missing tables via SQLAlchemy metadata.
- On shutdown, the app logs a clean termination.

### Routing and API Modules

- `backend/app/api/v1/customers.py`
- `backend/app/api/v1/contacts.py`
- `backend/app/api/v1/affiliations.py`
- `backend/app/api/v1/notes.py`
- `backend/app/api/v1/health.py`

### Database Configuration

- Connection string is built from environment variables in `backend/app/config.py`
- SQLAlchemy engine uses pool settings from configuration
- `Base.metadata.create_all(bind=engine)` creates tables automatically
- `postgresql://user:password@host:port/dbname`

---

## Frontend Technical Design

### Service Layer

The frontend uses Axios to call backend endpoints through `src/services/api.js`.

Service modules:

- `src/services/customerService.js`
- `src/services/contactService.js`
- `src/services/noteService.js`
- `src/services/affiliationService.js`

These modules abstract network requests and response handling.

### Pages and Components

- `src/pages/Customers.jsx`
- `src/pages/CustomerDetail.jsx`
- `src/pages/Notes.jsx`
- `src/pages/Affiliations.jsx`
- `src/pages/Dashboard.jsx`

Key reusable components:

- `src/components/Customers/CustomerTable.jsx`
- `src/components/Customers/CustomerForm.jsx`
- `src/components/Contacts/ContactManager.jsx`
- `src/components/Notes/NotesTimeline.jsx`
- `src/components/Notes/AddNoteForm.jsx`

### State Management

- React hooks such as `useCustomers`, `useAffiliations`, and `useNotes`
- Context providers in `src/context` manage toast notifications and customer state

---

## Control Flows

### Customer Creation Flow

1. User fills customer form in React UI.
2. Frontend calls `customerService.createCustomer()`.
3. Axios sends `POST /api/v1/customers` to backend.
4. Backend validates payload and creates `Customer` record.
5. Backend commits transaction and returns the created customer ID.
6. Frontend updates UI state with the new record.

### Contact Management Flow

1. User adds a contact from a customer detail view.
2. Frontend calls `contactService.createContact(customerId, data)`.
3. Backend verifies the target customer exists.
4. If `is_primary=true`, backend clears previous primary contacts.
5. Backend creates new `Contact` and returns response.

### Affiliation Flow

1. User creates an affiliation linking two customers.
2. Frontend calls `affiliationService.createAffiliation(data)`.
3. Backend verifies both customers exist and that affiliation is unique.
4. Backend persists the `Affiliation` entity.

### Notes Flow

1. User adds a note for a customer.
2. Frontend calls the notes endpoint.
3. Backend persists `CustomerNote` and returns the result.

---

## API Reference

Base URL: `http://localhost:8000/api/v1`

### Health

- `GET /health`
- `GET /`

### Customers

- `GET /customers` - list customers with optional `skip`, `limit`, `search`, `status`
- `GET /customers/{customer_id}` - get single customer
- `POST /customers` - create customer
- `PUT /customers/{customer_id}` - update customer
- `DELETE /customers/{customer_id}` - soft delete customer
- `POST /customers/{customer_id}/reactivate` - reactivate customer

### Contacts

- `POST /contacts/customer/{customer_id}` - create contact
- `GET /contacts/customer/{customer_id}` - list contacts
- `GET /contacts/customer/{customer_id}/primary` - get primary contact
- `GET /contacts/{contact_id}` - get contact by ID
- `PUT /contacts/{contact_id}` - update contact
- `DELETE /contacts/{contact_id}` - soft delete contact

### Affiliations

- `GET /affiliations` - list affiliations
- `POST /affiliations` - create affiliation
- `DELETE /affiliations/{affiliation_id}` - delete affiliation

### Notes

- `GET /notes/customer/{customer_id}` - list notes for a customer
- `POST /notes/customer/{customer_id}` - create note for a customer

---

## Deployment

### Docker Compose

The root `docker-compose.yml` defines three services:

- `postgres`: PostgreSQL database
- `backend`: FastAPI application
- `frontend`: React frontend

Network: `crm_network`

Volumes:

- `postgres_data` for PostgreSQL persistence

### Backend Dockerfile

Backend uses a multi-stage Python build, installs dependencies from `backend/requirements.txt`, and runs Uvicorn on port `8000`.

---

## Local Setup

### Prerequisites

- Docker and Docker Compose
- Node.js / npm (optional for direct frontend development)
- Python 3.11 (optional for local backend development)

### Run with Docker Compose

```bash
cd c:/projects/crm-app
docker compose up --build
```

### Local Backend Only

```bash
cd c:/projects/crm-app/backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Local Frontend Only

```bash
cd c:/projects/crm-app/frontend
npm install
npm start
```

The frontend expects `REACT_APP_API_URL` to point to `http://localhost:8000/api/v1`.

---

## Environment Variables

The backend loads configuration from `.env` using `pydantic-settings`.

Important variables:

- `POSTGRES_HOST`
- `POSTGRES_PORT`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `ENVIRONMENT`
- `DEBUG`
- `SECRET_KEY`

### Example `.env`

```env
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=crm_db
ENVIRONMENT=development
DEBUG=true
SECRET_KEY=your-secret-key
```

---

## Testing

### Backend tests

The backend contains basic test files in `backend/` such as:

- `test_db_conn.py`
- `test_imports.py`
- `test_simple_seed.py`

Run them using your preferred test runner once the environment is configured.

---

## Notes and Observations

- The backend is designed as a RESTful API with versioned routes under `/api/v1`.
- SQLAlchemy ORM models define strong relational integrity and cascade behavior.
- The frontend service layer centralizes Axios calls and is ready for auth token injection.
- The Docker Compose configuration supports full local development with hot reload for the backend.

---

## Project Structure

```text
backend/
  app/
    api/v1/
      customers.py
      contacts.py
      affiliations.py
      notes.py
      health.py
    config.py
    database.py
    main.py
    models.py
  requirements.txt
frontend/
  src/
    services/
    pages/
    components/
    context/
docker-compose.yml
README.md
```

---

## Contact

For questions about the architecture or implementation details, inspect:

- `backend/app/main.py`
- `backend/app/models.py`
- `backend/app/config.py`
- `frontend/src/services/api.js`
- `docker-compose.yml`
