# CRM App Architecture

## Purpose

This document describes the architectural design of the CRM application, including component structure, data flow, system boundaries, and deployment topology.

---

## System Overview

The CRM application is a web-based system composed of three primary layers:

1. **Frontend (React SPA)**
   - Delivers user experience for customer, contact, note, and affiliation management.
   - Uses Axios service wrappers to communicate with the backend API.
2. **Backend (FastAPI)**
   - Exposes RESTful endpoints under `/api/v1`.
   - Handles request validation, business logic, and persistence interactions.
3. **Database (PostgreSQL)**
   - Stores relational data for customers, contacts, affiliations, notes, and audit logs.

---

## Component Diagram

```mermaid
flowchart TD
    subgraph User
      Browser[Web Browser]
    end

    subgraph Frontend[React Frontend]
      UI[UI Components]
      Services[API Services]
      Hooks[State Hooks / Context]
    end

    subgraph Backend[FastAPI Backend]
      API[API Routing]
      Controllers[Request Handlers]
      Models[SQLAlchemy Models]
      DBLayer[DB Session / ORM]
    end

    subgraph Database[PostgreSQL]
      Customers[customers]
      Contacts[contacts]
      Affiliations[affiliations]
      Notes[customer_notes]
      Audit[ audit_logs ]
    end

    Browser -->|HTTP/HTTPS| UI
    UI -->|Axios REST calls| Services
    Services --> API
    API --> Controllers
    Controllers --> DBLayer
    DBLayer --> Database

    style Browser fill:#f8f0ff,stroke:#333
    style UI fill:#d6f5d6,stroke:#333
    style Services fill:#d6f5d6,stroke:#333
    style API fill:#bbdefb,stroke:#333
    style Controllers fill:#bbdefb,stroke:#333
    style DBLayer fill:#ffecb3,stroke:#333
    style Database fill:#ffe0b2,stroke:#333
```

---

## Data Model Summary

### Customer

- Primary entity representing a client organization
- Contains contact metadata and lifecycle status
- Relationships:
  - `contacts`: one-to-many
  - `notes`: one-to-many
  - `parent_affiliations` and `affiliate_affiliations`: bidirectional relationship via `Affiliation`

### Contact

- Associated with a single customer
- Includes personal details and `is_primary` flag
- Supports soft delete through `status`

### Affiliation

- Links two customers in a hierarchical relationship
- Prevents self-affiliation and duplicate relationships

### CustomerNote

- Captures plain-text commentary and activity notes
- Stores creator metadata and edit history

### AuditLog

- Stores change events for audit and compliance
- Includes JSON payloads for old/new data states

---

## API Layer

### URL Namespace

- `/api/v1/customers`
- `/api/v1/contacts`
- `/api/v1/affiliations`
- `/api/v1/notes`
- `/api/v1/health`

### Backend Routing Structure

- `backend/app/main.py`
  - Loads `customers`, `contacts`, `affiliations`, `notes`, and `health` routers
  - Applies CORS and request logging middleware
  - Uses an app lifespan manager for database initialization

- Each API module handles a focused domain:
  - `customers.py` - customer CRUD, search, status updates
  - `contacts.py` - contact management and primary contact business rules
  - `affiliations.py` - create and delete affiliation links
  - `notes.py` - create and read customer notes

---

## Control Flows

### Customer Creation

```mermaid
sequenceDiagram
    participant User
    participant React
    participant Backend
    participant Postgres

    User->>React: Fill customer form
    React->>Backend: POST /api/v1/customers
    Backend->>Postgres: INSERT customer
    Postgres-->>Backend: Return created record
    Backend-->>React: JSON response
    React-->>User: Display created customer
```

### Contact Creation with Primary Logic

```mermaid
sequenceDiagram
    participant User
    participant React
    participant Backend
    participant Postgres

    User->>React: Submit contact for customer
    React->>Backend: POST /api/v1/contacts/customer/{customer_id}
    Backend->>Postgres: Verify customer exists
    Backend->>Postgres: Set other contacts is_primary=false (if new primary)
    Backend->>Postgres: INSERT contact record
    Postgres-->>Backend: Record created
    Backend-->>React: JSON response
```

### Affiliation Creation

```mermaid
sequenceDiagram
    participant User
    participant React
    participant Backend
    participant Postgres

    User->>React: Create affiliation data
    React->>Backend: POST /api/v1/affiliations
    Backend->>Postgres: Validate parent/affiliate exist
    Backend-->>Postgres: Check duplicate affiliation
    Backend->>Postgres: INSERT affiliation
    Backend-->>React: Success response
```

---

## Deployment Topology

### Docker Compose

The root `docker-compose.yml` launches:

- `postgres` service
- `backend` service using `backend/Dockerfile`
- `frontend` service building from `frontend`

All services communicate on `crm_network`.

### Backend Container

- Exposes port `8000`
- Runs `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Uses environment variables for DB configuration and debug mode

### Frontend Container

- Exposes port `3000`
- Uses `REACT_APP_API_URL` to connect to backend

---

## Operational Considerations

### Database Resilience

- Connection pooling configured via SQLAlchemy
- `pool_pre_ping=True` ensures stale connections are refreshed
- `init_db()` automates table creation on startup

### Error Handling

- FastAPI request validation errors return structured 422 responses
- Backend catches and converts exceptions to HTTP errors
- Frontend logs errors from Axios interceptors for debugging

### Extensibility

The architecture supports:

- adding authorization and authentication middleware
- introducing event-driven notifications
- extending domain models with new entities such as leads, accounts, or tasks
- adding GraphQL or WebSocket layers if real-time collaboration is required

---

## Important File Locations

- `backend/app/main.py`
- `backend/app/config.py`
- `backend/app/database.py`
- `backend/app/models.py`
- `backend/app/api/v1/customers.py`
- `backend/app/api/v1/contacts.py`
- `backend/app/api/v1/affiliations.py`
- `backend/app/api/v1/notes.py`
- `frontend/src/services/api.js`
- `frontend/src/services/customerService.js`
- `frontend/src/services/contactService.js`
- `frontend/src/services/noteService.js`
- `frontend/src/services/affiliationService.js`
- `docker-compose.yml`

---

## Notes

This document is intended as a reference for developers and architects to understand the current CRM application design and to support future enhancements.
