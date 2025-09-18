from sqlalchemy import Column, Integer, String, JSON, DateTime, func, Text, Enum
from sqlalchemy.ext.declarative import declarative_base
from app.database import Base
import enum

class ChangeType(enum.Enum):
    CREATED = "created"
    UPDATED = "updated"
    DELETED = "deleted"

class Server(Base):
    """
    SQLAlchemy model for the servers table.
    Stores information about connected servers including hostname, IP, endpoints, etc.
    """
    __tablename__ = "servers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    hostname = Column(String(255), unique=True, index=True, nullable=False)
    ip_address = Column(String(45), unique=True, index=True, nullable=False)  # Supports IPv6
    username = Column(String(100), nullable=False, default="ubuntu")
    endpoints = Column(JSON, nullable=True, default=list)  # Array of strings stored as JSON
    last_updated = Column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now(),
        nullable=False
    )

    def __repr__(self):
        return f"<Server(id={self.id}, hostname='{self.hostname}', ip='{self.ip_address}')>"

    def to_dict(self):
        """Convert model instance to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "hostname": self.hostname,
            "ip_address": self.ip_address,
            "username": self.username,
            "endpoints": self.endpoints or [],
            "last_updated": self.last_updated.isoformat() if self.last_updated else None
        }

class ChangeLog(Base):
    """
    SQLAlchemy model for tracking changes to servers.
    Stores all create, update, delete operations for audit and YAML generation.
    """
    __tablename__ = "change_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    server_id = Column(Integer, nullable=True)  # NULL for deleted servers
    hostname = Column(String(255), nullable=False)
    ip_address = Column(String(45), nullable=False)
    username = Column(String(100), nullable=False)
    endpoints = Column(JSON, nullable=True, default=list)
    change_type = Column(Enum(ChangeType), nullable=False)
    old_data = Column(JSON, nullable=True)  # Previous data for updates
    new_data = Column(JSON, nullable=True)  # New data for updates
    change_description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    applied_to_ansible = Column(String(50), default="pending", nullable=False)  # pending, applied, failed

    def __repr__(self):
        return f"<ChangeLog(id={self.id}, hostname='{self.hostname}', change_type='{self.change_type.value}')>"

    def to_dict(self):
        """Convert model instance to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "server_id": self.server_id,
            "hostname": self.hostname,
            "ip_address": self.ip_address,
            "username": self.username,
            "endpoints": self.endpoints or [],
            "change_type": self.change_type.value,
            "old_data": self.old_data,
            "new_data": self.new_data,
            "change_description": self.change_description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "applied_to_ansible": self.applied_to_ansible
        }
