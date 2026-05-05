from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models import Contact, Customer

router = APIRouter(prefix="/contacts", tags=["Contacts"])


@router.post("/customer/{customer_id}", response_model=dict, status_code=201)
def create_contact(
    customer_id: UUID,
    contact_data: dict,
    db: Session = Depends(get_db)
):
    """Create a new contact for a customer"""
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    try:
        # If this contact is set as primary, unset other primary contacts
        if contact_data.get("is_primary"):
            db.query(Contact).filter(
                Contact.customer_id == customer_id,
                Contact.is_primary == True
            ).update({Contact.is_primary: False})
        
        # Create contact
        contact = Contact(
            customer_id=customer_id,
            first_name=contact_data.get("first_name"),
            last_name=contact_data.get("last_name"),
            title=contact_data.get("title"),
            department=contact_data.get("department"),
            email=contact_data.get("email"),
            phone=contact_data.get("phone"),
            mobile=contact_data.get("mobile"),
            fax=contact_data.get("fax"),
            address_line1=contact_data.get("address_line1"),
            address_line2=contact_data.get("address_line2"),
            city=contact_data.get("city"),
            state=contact_data.get("state"),
            postal_code=contact_data.get("postal_code"),
            country=contact_data.get("country"),
            notes=contact_data.get("notes"),
            is_primary=contact_data.get("is_primary", False),
            created_by=contact_data.get("created_by", "SYSTEM"),
            status="ACTIVE"
        )
        
        db.add(contact)
        db.commit()
        db.refresh(contact)
        
        # Return simple dict without datetime conversion issues
        return {
            "contact_id": str(contact.contact_id),
            "customer_id": str(contact.customer_id),
            "first_name": contact.first_name,
            "last_name": contact.last_name,
            "title": contact.title,
            "department": contact.department,
            "email": contact.email,
            "phone": contact.phone,
            "mobile": contact.mobile,
            "fax": contact.fax,
            "address_line1": contact.address_line1,
            "address_line2": contact.address_line2,
            "city": contact.city,
            "state": contact.state,
            "postal_code": contact.postal_code,
            "country": contact.country,
            "notes": contact.notes,
            "is_primary": contact.is_primary,
            "status": contact.status,
            "created_by": contact.created_by,
            "created_at": contact.created_at.isoformat() if contact.created_at else None,
            "updated_at": contact.updated_at.isoformat() if contact.updated_at else None,
            "message": "Contact created successfully"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/customer/{customer_id}", response_model=dict)
def get_customer_contacts(
    customer_id: UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all contacts for a customer"""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    contacts = db.query(Contact).filter(
        Contact.customer_id == customer_id,
        Contact.status == "ACTIVE"
    ).offset(skip).limit(limit).all()
    
    total = db.query(Contact).filter(
        Contact.customer_id == customer_id,
        Contact.status == "ACTIVE"
    ).count()
    
    # Convert to dict for JSON response
    items = []
    for contact in contacts:
        items.append({
            "contact_id": str(contact.contact_id),
            "customer_id": str(contact.customer_id),
            "first_name": contact.first_name,
            "last_name": contact.last_name,
            "title": contact.title,
            "department": contact.department,
            "email": contact.email,
            "phone": contact.phone,
            "mobile": contact.mobile,
            "fax": contact.fax,
            "address_line1": contact.address_line1,
            "address_line2": contact.address_line2,
            "city": contact.city,
            "state": contact.state,
            "postal_code": contact.postal_code,
            "country": contact.country,
            "notes": contact.notes,
            "is_primary": contact.is_primary,
            "status": contact.status,
            "created_by": contact.created_by,
            "created_at": contact.created_at.isoformat() if contact.created_at else None,
            "updated_at": contact.updated_at.isoformat() if contact.updated_at else None
        })
    
    return {
        "items": items,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@router.get("/{contact_id}", response_model=dict)
def get_contact(
    contact_id: UUID,
    db: Session = Depends(get_db)
):
    """Get contact by ID"""
    contact = db.query(Contact).filter(Contact.contact_id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    return {
        "contact_id": str(contact.contact_id),
        "customer_id": str(contact.customer_id),
        "first_name": contact.first_name,
        "last_name": contact.last_name,
        "title": contact.title,
        "department": contact.department,
        "email": contact.email,
        "phone": contact.phone,
        "mobile": contact.mobile,
        "fax": contact.fax,
        "address_line1": contact.address_line1,
        "address_line2": contact.address_line2,
        "city": contact.city,
        "state": contact.state,
        "postal_code": contact.postal_code,
        "country": contact.country,
        "notes": contact.notes,
        "is_primary": contact.is_primary,
        "status": contact.status,
        "created_by": contact.created_by,
        "created_at": contact.created_at.isoformat() if contact.created_at else None,
        "updated_at": contact.updated_at.isoformat() if contact.updated_at else None
    }


@router.put("/{contact_id}", response_model=dict)
def update_contact(
    contact_id: UUID,
    contact_data: dict,
    db: Session = Depends(get_db)
):
    """Update contact details"""
    contact = db.query(Contact).filter(Contact.contact_id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    try:
        # If setting as primary, unset other primary contacts
        if contact_data.get("is_primary"):
            db.query(Contact).filter(
                Contact.customer_id == contact.customer_id,
                Contact.is_primary == True,
                Contact.contact_id != contact_id
            ).update({Contact.is_primary: False})
        
        # Update fields
        for key, value in contact_data.items():
            if hasattr(contact, key) and value is not None:
                setattr(contact, key, value)
        
        db.commit()
        db.refresh(contact)
        
        return {
            "contact_id": str(contact.contact_id),
            "first_name": contact.first_name,
            "last_name": contact.last_name,
            "is_primary": contact.is_primary,
            "message": "Contact updated successfully"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{contact_id}", response_model=dict)
def delete_contact(
    contact_id: UUID,
    db: Session = Depends(get_db)
):
    """Soft delete contact"""
    contact = db.query(Contact).filter(Contact.contact_id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    try:
        contact.status = "INACTIVE"
        db.commit()
        
        return {
            "message": "Contact deactivated successfully",
            "contact_id": str(contact_id)
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/customer/{customer_id}/primary", response_model=dict)
def get_primary_contact(
    customer_id: UUID,
    db: Session = Depends(get_db)
):
    """Get primary contact for a customer"""
    contact = db.query(Contact).filter(
        Contact.customer_id == customer_id,
        Contact.is_primary == True,
        Contact.status == "ACTIVE"
    ).first()
    
    if not contact:
        raise HTTPException(status_code=404, detail="No primary contact found")
    
    return {
        "contact_id": str(contact.contact_id),
        "first_name": contact.first_name,
        "last_name": contact.last_name,
        "email": contact.email,
        "phone": contact.phone
    }
