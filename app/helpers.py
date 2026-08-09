from bson import ObjectId
from fastapi import HTTPException, status

from app.database import complaints_collection

VALID_PRIORITIES = {"Low", "Medium", "High", "Critical"}
VALID_STATUSES = {"Open", "Assigned", "In Progress", "Resolved", "Reopened", "Closed"}
VALID_CATEGORIES = {"Hostel", "Wi-Fi", "Classroom", "Transport", "Maintenance", "Other"}


def ensure_object_id(complaint_id: str) -> ObjectId:
    if not ObjectId.is_valid(complaint_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid complaint id.",
        )
    return ObjectId(complaint_id)


def get_complaint_or_404(complaint_id: str):
    object_id = ensure_object_id(complaint_id)
    complaint = complaints_collection.find_one({"_id": object_id})
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complaint not found.",
        )
    return complaint


def serialize_complaint(document):
    return {
        "id": str(document["_id"]),
        "title": document["title"],
        "description": document["description"],
        "category": document["category"],
        "priority": document["priority"],
        "reported_by": document["reported_by"],
        "reporter_email": document["reporter_email"],
        "status": document["status"],
        "assigned_to": document.get("assigned_to"),
        "created_at": document["created_at"],
        "updated_at": document["updated_at"],
        "updates": document.get("updates", []),
    }
