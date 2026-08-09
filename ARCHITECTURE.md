# Architecture

## Request flow

Browser frontend
→ `fetch()` request
→ FastAPI route in `app/routes.py`
→ Pydantic schema validation
→ business-rule checks
→ PyMongo collection operation
→ MongoDB / mongomock document
→ serialization
→ JSON response
→ frontend updates the UI

## Complaint document shape

```json
{
  "_id": "ObjectId(...) ",
  "title": "Wi-Fi unavailable in Block B",
  "description": "...",
  "category": "Wi-Fi",
  "priority": "High",
  "reported_by": "Atul Sharma",
  "reporter_email": "atul@example.com",
  "status": "Open",
  "assigned_to": null,
  "created_at": "datetime",
  "updated_at": "datetime",
  "updates": []
}
```

## Why MongoDB fits this project
Complaint updates can naturally be stored as an array nested inside each complaint document. This demonstrates a document-oriented design that contrasts with the SQL/SQLAlchemy approach in the Campus Placement Tracker.
