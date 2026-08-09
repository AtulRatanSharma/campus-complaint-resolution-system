from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from app.database import complaints_collection
from app.helpers import (
    VALID_CATEGORIES,
    VALID_PRIORITIES,
    VALID_STATUSES,
    get_complaint_or_404,
    serialize_complaint,
)
from app.schemas import (
    AssignmentUpdate,
    ComplaintCreate,
    ComplaintOut,
    ProgressUpdate,
    StatusUpdate,
)

router = APIRouter(prefix="/api", tags=["Complaints"])


@router.get("/health")
def health_check():
    return {"status": "ok"}


@router.post("/complaints", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED)
def create_complaint(payload: ComplaintCreate):
    if payload.priority not in VALID_PRIORITIES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Priority must be one of: {', '.join(sorted(VALID_PRIORITIES))}",
        )
    if payload.category not in VALID_CATEGORIES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Category must be one of: {', '.join(sorted(VALID_CATEGORIES))}",
        )

    now = datetime.utcnow()
    document = payload.dict()
    document.update(
        {
            "status": "Open",
            "assigned_to": None,
            "created_at": now,
            "updated_at": now,
            "updates": [],
        }
    )

    result = complaints_collection.insert_one(document)
    created = complaints_collection.find_one({"_id": result.inserted_id})
    return serialize_complaint(created)


@router.get("/complaints", response_model=List[ComplaintOut])
def list_complaints(
    status_filter: Optional[str] = Query(None, alias="status"),
    category: Optional[str] = None,
    priority: Optional[str] = None,
    reporter_email: Optional[str] = None,
):
    filters = {}
    if status_filter:
        filters["status"] = status_filter
    if category:
        filters["category"] = category
    if priority:
        filters["priority"] = priority
    if reporter_email:
        filters["reporter_email"] = reporter_email

    documents = complaints_collection.find(filters).sort("created_at", -1)
    return [serialize_complaint(document) for document in documents]


@router.get("/complaints/{complaint_id}", response_model=ComplaintOut)
def get_complaint(complaint_id: str):
    return serialize_complaint(get_complaint_or_404(complaint_id))


@router.patch("/complaints/{complaint_id}/assign", response_model=ComplaintOut)
def assign_complaint(complaint_id: str, payload: AssignmentUpdate):
    complaint = get_complaint_or_404(complaint_id)
    new_status = complaint["status"]
    if new_status == "Open":
        new_status = "Assigned"

    complaints_collection.update_one(
        {"_id": complaint["_id"]},
        {
            "$set": {
                "assigned_to": payload.assigned_to,
                "status": new_status,
                "updated_at": datetime.utcnow(),
            }
        },
    )
    updated = complaints_collection.find_one({"_id": complaint["_id"]})
    return serialize_complaint(updated)


@router.patch("/complaints/{complaint_id}/status", response_model=ComplaintOut)
def update_status(complaint_id: str, payload: StatusUpdate):
    complaint = get_complaint_or_404(complaint_id)
    if payload.status not in VALID_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Status must be one of: {', '.join(sorted(VALID_STATUSES))}",
        )

    if payload.status in {"Assigned", "In Progress"} and not complaint.get("assigned_to"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Assign the complaint before moving it to this status.",
        )

    complaints_collection.update_one(
        {"_id": complaint["_id"]},
        {"$set": {"status": payload.status, "updated_at": datetime.utcnow()}},
    )
    updated = complaints_collection.find_one({"_id": complaint["_id"]})
    return serialize_complaint(updated)


@router.post("/complaints/{complaint_id}/updates", response_model=ComplaintOut)
def add_progress_update(complaint_id: str, payload: ProgressUpdate):
    complaint = get_complaint_or_404(complaint_id)
    now = datetime.utcnow()
    update_item = {
        "message": payload.message,
        "updated_by": payload.updated_by,
        "created_at": now,
    }
    complaints_collection.update_one(
        {"_id": complaint["_id"]},
        {"$push": {"updates": update_item}, "$set": {"updated_at": now}},
    )
    updated = complaints_collection.find_one({"_id": complaint["_id"]})
    return serialize_complaint(updated)


@router.delete("/complaints/{complaint_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_complaint(complaint_id: str):
    complaint = get_complaint_or_404(complaint_id)
    complaints_collection.delete_one({"_id": complaint["_id"]})
    return None
