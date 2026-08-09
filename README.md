# ResolveFlow — Campus Complaint & Resolution System

A full-stack campus complaint tracking project built with **Python, FastAPI, Pydantic, MongoDB/PyMongo, HTML, CSS and vanilla JavaScript**.

## Problem
Campus issues are often reported informally through calls, messages or word of mouth. That makes it difficult to know who owns the issue, what its current status is, and whether it was actually resolved.

ResolveFlow gives students a structured way to report complaints and gives admins a simple resolution desk for assignment, progress updates and status tracking.

## Features
- Report complaints with category and priority
- Browse and filter complaints
- Track complaints using reporter email
- Assign staff to complaints
- Status workflow: Open → Assigned → In Progress → Resolved / Reopened / Closed
- Add progress-history notes
- Delete complaints in admin demo
- Swagger documentation
- Zero-setup mock MongoDB mode with `mongomock`
- Optional real MongoDB connection

## Tech Stack
- Backend: Python 3.9+, FastAPI
- Validation: Pydantic
- Database access: PyMongo
- Database: MongoDB or mongomock
- Frontend: HTML, CSS, vanilla JavaScript

## Run locally

```bash
python3 -m venv venv
source venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
python3 -m uvicorn main:app --reload
```

Open:
- Frontend: http://127.0.0.1:8000/app/
- Swagger: http://127.0.0.1:8000/docs

By default the project uses `mongomock`, so no separate MongoDB installation is required for demo/study.

### Use real MongoDB

```bash
export USE_MOCK_DB=false
export MONGODB_URI="mongodb://localhost:27017"
export MONGODB_DB="campus_complaints"
python3 -m uvicorn main:app --reload
```

## Main API routes
- `POST /api/complaints`
- `GET /api/complaints`
- `GET /api/complaints/{id}`
- `PATCH /api/complaints/{id}/assign`
- `PATCH /api/complaints/{id}/status`
- `POST /api/complaints/{id}/updates`
- `DELETE /api/complaints/{id}`

## Suggested demo flow
1. Report a complaint from the frontend.
2. Browse it under Browse Complaints.
3. Search it from My Complaints using the reporter email.
4. Open Resolution Admin.
5. Assign a staff member.
6. Change status to In Progress.
7. Add a progress note.
8. Mark it Resolved.
9. Verify the same status appears in the student view.

