from sqlalchemy import Column, String, Integer, Text, DateTime, Boolean, CheckConstraint, UniqueConstraint, ForeignKey, Index, JSON, BigInteger
from sqlalchemy.dialects.postgresql import UUID, INET
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from enum import Enum

from app.database import Base


class CustomerStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"


class RelationshipType(str, Enum):
    AFFILIATE = "AFFILIATE"
    SUBSIDIARY = "SUBSIDIARY"
    PARTNER = "PARTNER"
    VENDOR = "VENDOR"


class NoteType(str, Enum):
    GENERAL = "GENERAL"
    IMPORTANT = "IMPORTANT"
    FOLLOW_UP = "FOLLOW_UP"
    MEETING = "MEETING"
    CALL = "CALL"


class Customer(Base):
    __tablename__ = "customers"
    
    customer_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_name = Column(String(255), nullable=False, unique=True, index=True)
    industry = Column(String(255), nullable=True)
    phone = Column(String(500), nullable=True)
    email = Column(String(255), nullable=True)
    location = Column(Text, nullable=True)
    website = Column(String(255), nullable=True)
    linkedin_url = Column(String(255), nullable=True)
    no_of_employees = Column(Integer, nullable=True)
    established_year = Column(Integer, nullable=True)
    status = Column(String(20), default=CustomerStatus.ACTIVE.value, nullable=False, index=True)
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    version = Column(Integer, default=1)
    
    # Relationships
    notes = relationship("CustomerNote", back_populates="customer", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="customer", cascade="all, delete-orphan")
    parent_affiliations = relationship(
        "Affiliation", 
        foreign_keys="Affiliation.parent_customer_id",
        back_populates="parent_customer",
        cascade="all, delete-orphan"
    )
    affiliate_affiliations = relationship(
        "Affiliation",
        foreign_keys="Affiliation.affiliate_customer_id",
        back_populates="affiliate_customer"
    )
    
    def __repr__(self):
        return f"<Customer {self.customer_name}>"


class Affiliation(Base):
    __tablename__ = "affiliations"
    
    affiliation_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    parent_customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False)
    affiliate_customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False)
    relationship_type = Column(String(50), default=RelationshipType.AFFILIATE.value)
    notes = Column(Text, nullable=True)
    status = Column(String(20), default="ACTIVE")
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    
    parent_customer = relationship("Customer", foreign_keys=[parent_customer_id], back_populates="parent_affiliations")
    affiliate_customer = relationship("Customer", foreign_keys=[affiliate_customer_id], back_populates="affiliate_affiliations")
    
    __table_args__ = (
        CheckConstraint("parent_customer_id != affiliate_customer_id", name="no_self_affiliation"),
        UniqueConstraint("parent_customer_id", "affiliate_customer_id", "relationship_type", name="unique_affiliation"),
    )


class CustomerNote(Base):
    __tablename__ = "customer_notes"
    
    note_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False)
    note_text = Column(Text, nullable=False)
    note_type = Column(String(50), default=NoteType.GENERAL.value)
    created_by = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_edited = Column(Boolean, default=False)
    edited_at = Column(DateTime(timezone=True), nullable=True)
    edited_by = Column(String(255), nullable=True)
    
    customer = relationship("Customer", back_populates="notes")


class Contact(Base):
    __tablename__ = "contacts"
    
    contact_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False)
    
    # Personal Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    title = Column(String(100))
    department = Column(String(100))
    
    # Contact Details
    email = Column(String(255))
    phone = Column(String(50))
    mobile = Column(String(50))
    fax = Column(String(50))
    
    # Address Information
    address_line1 = Column(String(255))
    address_line2 = Column(String(255))
    city = Column(String(100))
    state = Column(String(100))
    postal_code = Column(String(20))
    country = Column(String(100))
    
    # Additional Information
    notes = Column(Text)
    is_primary = Column(Boolean, default=False)
    
    # Status & Tracking
    status = Column(String(20), default="ACTIVE")
    created_by = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    customer = relationship("Customer", back_populates="contacts")
    
    def __repr__(self):
        return f"<Contact {self.first_name} {self.last_name}>"


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    log_id = Column(BigInteger, primary_key=True, autoincrement=True)
    table_name = Column(String(100), nullable=False)
    record_id = Column(UUID(as_uuid=True), nullable=False)
    action = Column(String(20), nullable=False)
    old_data = Column(JSON, nullable=True)
    new_data = Column(JSON, nullable=True)
    changed_by = Column(String(255), nullable=False)
    changed_at = Column(DateTime(timezone=True), server_default=func.now())
    ip_address = Column(INET, nullable=True)
    user_agent = Column(Text, nullable=True)
# app/models.py (add these to existing models)
from sqlalchemy import Column, String, Boolean, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import uuid
from datetime import datetime
import enum

class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    USER = "USER"

class User(Base):
    __tablename__ = "users"
    
    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
