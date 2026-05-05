from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
import logging

from app.models import Contact, Customer
from app.schemas import ContactCreate, ContactUpdate

logger = logging.getLogger(__name__)


class ContactCRUD:
    @staticmethod
    def create(db: Session, customer_id: UUID, contact_data: ContactCreate, user: str = "SYSTEM") -> Contact:
        """Create a new contact for a customer"""
        customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
        if not customer:
            raise ValueError(f"Customer with ID {customer_id} not found")
        
        # If this contact is set as primary, unset other primary contacts
        if contact_data.is_primary:
            db.query(Contact).filter(
                Contact.customer_id == customer_id,
                Contact.is_primary == True
            ).update({Contact.is_primary: False})
        
        contact = Contact(
            **contact_data.model_dump(exclude_unset=True),
            customer_id=customer_id,
            created_by=user
        )
        
        db.add(contact)
        db.commit()
        db.refresh(contact)
        
        logger.info(f"Contact created for customer {customer.customer_name} by {user}")
        return contact
    
    @staticmethod
    def get(db: Session, contact_id: UUID) -> Optional[Contact]:
        """Get contact by ID"""
        return db.query(Contact).filter(Contact.contact_id == contact_id).first()
    
    @staticmethod
    def get_by_customer(db: Session, customer_id: UUID, skip: int = 0, limit: int = 100) -> List[Contact]:
        """Get all contacts for a customer"""
        return db.query(Contact).filter(
            Contact.customer_id == customer_id,
            Contact.status == "ACTIVE"
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_primary_contact(db: Session, customer_id: UUID) -> Optional[Contact]:
        """Get primary contact for a customer"""
        return db.query(Contact).filter(
            Contact.customer_id == customer_id,
            Contact.is_primary == True,
            Contact.status == "ACTIVE"
        ).first()
    
    @staticmethod
    def update(db: Session, contact_id: UUID, update_data: ContactUpdate, user: str = "SYSTEM") -> Contact:
        """Update contact details"""
        contact = ContactCRUD.get(db, contact_id)
        if not contact:
            raise ValueError(f"Contact with ID {contact_id} not found")
        
        # Handle primary contact logic
        if update_data.is_primary:
            db.query(Contact).filter(
                Contact.customer_id == contact.customer_id,
                Contact.is_primary == True,
                Contact.contact_id != contact_id
            ).update({Contact.is_primary: False})
        
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(contact, field, value)
        
        db.commit()
        db.refresh(contact)
        
        logger.info(f"Contact {contact_id} updated by {user}")
        return contact
    
    @staticmethod
    def delete(db: Session, contact_id: UUID, user: str = "SYSTEM") -> bool:
        """Soft delete contact"""
        contact = ContactCRUD.get(db, contact_id)
        if not contact:
            raise ValueError(f"Contact with ID {contact_id} not found")
        
        contact.status = "INACTIVE"
        db.commit()
        
        logger.warning(f"Contact {contact_id} deactivated by {user}")
        return True


def create_contact(db: Session, customer_id: UUID, contact_data: ContactCreate, user: str = "SYSTEM") -> Contact:
    return ContactCRUD.create(db, customer_id, contact_data, user)

def get_customer_contacts(db: Session, customer_id: UUID, **kwargs) -> List[Contact]:
    return ContactCRUD.get_by_customer(db, customer_id, **kwargs)

def update_contact(db: Session, contact_id: UUID, update_data: ContactUpdate, user: str = "SYSTEM") -> Contact:
    return ContactCRUD.update(db, contact_id, update_data, user)

def delete_contact(db: Session, contact_id: UUID, user: str = "SYSTEM") -> bool:
    return ContactCRUD.delete(db, contact_id, user)