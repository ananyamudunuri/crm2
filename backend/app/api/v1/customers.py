from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Customer
from datetime import datetime
import uuid

router = APIRouter(prefix="/customers", tags=["customers"])

@router.get("/")
@router.get("")
async def get_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all customers with pagination"""
    try:
        query = db.query(Customer)
        
        if search:
            query = query.filter(
                Customer.customer_name.ilike(f"%{search}%") |
                Customer.email.ilike(f"%{search}%")
            )
        
        if status:
            query = query.filter(Customer.status == status)
        
        # Get total count before pagination
        total_count = query.count()
        
        # Apply pagination
        customers = query.offset(skip).limit(limit).all()
        
        result = []
        for customer in customers:
            result.append({
                "customer_id": str(customer.customer_id),
                "customer_name": customer.customer_name,
                "email": customer.email or "",
                "phone": customer.phone or "",
                "industry": customer.industry or "",
                "location": customer.location or "",
                "website": customer.website or "",
                "linkedin_url": customer.linkedin_url or "",
                "no_of_employees": customer.no_of_employees,
                "established_year": customer.established_year,
                "status": customer.status or "active",
                "created_by": customer.created_by,
                "created_at": customer.created_at.isoformat() if customer.created_at else None,
                "updated_at": customer.updated_at.isoformat() if customer.updated_at else None,
                "version": customer.version
            })
        
        # Return paginated response
        return {
            "items": result,
            "total": total_count,
            "skip": skip,
            "limit": limit
        }
    except Exception as e:
        print(f"Error in get_customers: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        print(f"Error in get_customers: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# THIS IS THE MISSING ROUTE - FOR GETTING A SINGLE CUSTOMER
@router.get("/{customer_id}")
async def get_customer(
    customer_id: str, 
    db: Session = Depends(get_db)
):
    """Get a single customer by ID"""
    try:
        print(f"Looking for customer with ID: {customer_id}")
        
        # Try to convert string to UUID
        try:
            customer_uuid = uuid.UUID(customer_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid customer ID format")
        
        customer = db.query(Customer).filter(Customer.customer_id == customer_uuid).first()
        
        if not customer:
            print(f"Customer not found with ID: {customer_id}")
            raise HTTPException(status_code=404, detail="Customer not found")
        
        print(f"Found customer: {customer.customer_name}")
        
        return {
            "customer_id": str(customer.customer_id),
            "customer_name": customer.customer_name,
            "email": customer.email or "",
            "phone": customer.phone or "",
            "industry": customer.industry or "",
            "location": customer.location or "",
            "website": customer.website or "",
            "linkedin_url": customer.linkedin_url or "",
            "no_of_employees": customer.no_of_employees,
            "established_year": customer.established_year,
            "status": customer.status or "active",
            "created_by": customer.created_by,
            "created_at": customer.created_at.isoformat() if customer.created_at else None,
            "updated_at": customer.updated_at.isoformat() if customer.updated_at else None,
            "version": customer.version
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in get_customer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/count")
async def get_count(db: Session = Depends(get_db)):
    """Get total customer count"""
    try:
        count = db.query(Customer).count()
        return {"count": count}
    except Exception as e:
        print(f"Error in count: {str(e)}")
        return {"count": 0, "error": str(e)}

@router.get("/test")
async def test_endpoint():
    """Simple test endpoint"""
    return {"message": "API is working", "timestamp": datetime.utcnow().isoformat()}

@router.post("/")
@router.post("")
async def create_customer(
    customer_data: dict,
    db: Session = Depends(get_db)
):
    """Create a new customer"""
    try:
        new_customer = Customer(
            customer_id=uuid.uuid4(),
            customer_name=customer_data.get("customer_name"),
            email=customer_data.get("email"),
            phone=customer_data.get("phone"),
            industry=customer_data.get("industry"),
            location=customer_data.get("location"),
            website=customer_data.get("website"),
            linkedin_url=customer_data.get("linkedin_url"),
            no_of_employees=customer_data.get("no_of_employees"),
            established_year=customer_data.get("established_year"),
            status=customer_data.get("status", "ACTIVE"),
            created_by=customer_data.get("created_by", "SYSTEM"),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            version=1
        )
        
        db.add(new_customer)
        db.commit()
        db.refresh(new_customer)
        
        return {
            "customer_id": str(new_customer.customer_id),
            "customer_name": new_customer.customer_name,
            "message": "Customer created successfully"
        }
    except Exception as e:
        db.rollback()
        print(f"Error creating customer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{customer_id}")
async def update_customer(
    customer_id: str,
    customer_data: dict,
    db: Session = Depends(get_db)
):
    """Update a customer"""
    try:
        customer_uuid = uuid.UUID(customer_id)
        customer = db.query(Customer).filter(Customer.customer_id == customer_uuid).first()
        
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        for key, value in customer_data.items():
            if hasattr(customer, key) and value is not None:
                # Validate status field
                if key == 'status' and value not in ['ACTIVE', 'INACTIVE', 'BLOCKED']:
                    continue
                setattr(customer, key, value)
        
        customer.updated_at = datetime.utcnow()
        customer.version += 1
        
        db.commit()
        
        return {"message": "Customer updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error updating customer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{customer_id}")
async def delete_customer(customer_id: str, db: Session = Depends(get_db)):
    """Delete a customer (soft delete)"""
    try:
        customer_uuid = uuid.UUID(customer_id)
        customer = db.query(Customer).filter(Customer.customer_id == customer_uuid).first()
        
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        customer.status = "INACTIVE"
        customer.updated_at = datetime.utcnow()
        
        db.commit()
        
        return {"message": "Customer deactivated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error deactivating customer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{customer_id}/reactivate")
async def reactivate_customer(customer_id: str, db: Session = Depends(get_db)):
    """Reactivate a customer"""
    try:
        customer_uuid = uuid.UUID(customer_id)
        customer = db.query(Customer).filter(Customer.customer_id == customer_uuid).first()
        
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        customer.status = "ACTIVE"
        customer.updated_at = datetime.utcnow()
        
        db.commit()
        
        return {"message": "Customer reactivated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error reactivating customer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))




