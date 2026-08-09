# Study Guide

## Files to understand first
1. `main.py` — creates FastAPI app, includes router, serves frontend.
2. `app/schemas.py` — Pydantic request/response models.
3. `app/database.py` — MongoDB/mongomock connection.
4. `app/routes.py` — API endpoints and business rules.
5. `app/helpers.py` — reusable validation/serialization helpers.
6. `frontend/app.js` — calls the API using `fetch`.

## Questions you should be able to answer
- Why FastAPI?
- What does Pydantic validate here?
- Why is this project NoSQL instead of SQL?
- What is a MongoDB document?
- What is `_id` / ObjectId?
- What does PyMongo do?
- What is the difference between POST, GET, PATCH and DELETE?
- Why does create return 201?
- Why can invalid IDs return 400 and missing complaints return 404?
- Why can moving an unassigned complaint to In Progress return 409?
- How are progress updates stored inside the complaint document?
- What changes would you make for authentication and real admin roles?

## Source-code practice
After studying the project, try these without AI-generated code:
1. Add a `building` field to a complaint.
2. Add a filter for `reported_by`.
3. Add a route to count complaints by status.
4. Prevent a Closed complaint from moving directly to In Progress.
5. Add pagination with `skip` and `limit`.
