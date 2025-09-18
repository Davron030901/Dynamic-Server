from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models import Server, ChangeLog, ChangeType
from app.schemas import ServerCreate, ServerUpdate, ChangeLogUpdate
from typing import Optional, List
import logging
import json

logger = logging.getLogger(__name__)

class ServerCRUD:
    """CRUD operations for Server model."""

    @staticmethod
    def get_server(db: Session, server_id: int) -> Optional[Server]:
        """Get server by ID."""
        try:
            return db.query(Server).filter(Server.id == server_id).first()
        except Exception as e:
            logger.error(f"Error getting server {server_id}: {e}")
            raise

    @staticmethod
    def get_server_by_hostname(db: Session, hostname: str) -> Optional[Server]:
        """Get server by hostname."""
        try:
            return db.query(Server).filter(Server.hostname == hostname).first()
        except Exception as e:
            logger.error(f"Error getting server by hostname {hostname}: {e}")
            raise

    @staticmethod
    def get_server_by_ip(db: Session, ip_address: str) -> Optional[Server]:
        """Get server by IP address."""
        try:
            return db.query(Server).filter(Server.ip_address == ip_address).first()
        except Exception as e:
            logger.error(f"Error getting server by IP {ip_address}: {e}")
            raise

    @staticmethod
    def get_servers(db: Session, skip: int = 0, limit: int = 100) -> List[Server]:
        """Get list of servers with pagination."""
        try:
            return db.query(Server).offset(skip).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting servers: {e}")
            raise

    @staticmethod
    def get_servers_count(db: Session) -> int:
        """Get total count of servers."""
        try:
            return db.query(Server).count()
        except Exception as e:
            logger.error(f"Error counting servers: {e}")
            raise

    @staticmethod
    def create_server(db: Session, server: ServerCreate) -> Server:
        """Create a new server and log the change."""
        try:
            db_server = Server(
                hostname=server.hostname,
                ip_address=server.ip_address,
                username=server.username,
                endpoints=server.endpoints or []
            )
            db.add(db_server)
            db.flush()  # Get the ID before commit
            
            # Log the change
            change_log = ChangeLog(
                server_id=db_server.id,
                hostname=server.hostname,
                ip_address=server.ip_address,
                username=server.username,
                endpoints=server.endpoints or [],
                change_type=ChangeType.CREATED,
                new_data={
                    "hostname": server.hostname,
                    "ip_address": server.ip_address,
                    "username": server.username,
                    "endpoints": server.endpoints or []
                },
                change_description=f"Server '{server.hostname}' created"
            )
            db.add(change_log)
            db.commit()
            db.refresh(db_server)
            logger.info(f"Created server: {server.hostname} ({server.ip_address})")
            return db_server
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Integrity error creating server: {e}")
            if "hostname" in str(e):
                raise ValueError(f"Server with hostname '{server.hostname}' already exists")
            elif "ip_address" in str(e):
                raise ValueError(f"Server with IP '{server.ip_address}' already exists")
            else:
                raise ValueError("Server with this data already exists")
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating server: {e}")
            raise

    @staticmethod
    def update_server(db: Session, server_id: int, server_update: ServerUpdate) -> Optional[Server]:
        """Update server information and log the change."""
        try:
            db_server = db.query(Server).filter(Server.id == server_id).first()
            if not db_server:
                return None

            # Store old data for change log
            old_data = {
                "hostname": db_server.hostname,
                "ip_address": db_server.ip_address,
                "username": db_server.username,
                "endpoints": db_server.endpoints or []
            }

            update_data = server_update.dict(exclude_unset=True)
            changes = []
            for field, value in update_data.items():
                old_value = getattr(db_server, field)
                if old_value != value:
                    changes.append(f"{field}: {old_value} -> {value}")
                    setattr(db_server, field, value)

            if changes:
                # Store new data for change log
                new_data = {
                    "hostname": db_server.hostname,
                    "ip_address": db_server.ip_address,
                    "username": db_server.username,
                    "endpoints": db_server.endpoints or []
                }

                # Log the change
                change_log = ChangeLog(
                    server_id=server_id,
                    hostname=db_server.hostname,
                    ip_address=db_server.ip_address,
                    username=db_server.username,
                    endpoints=db_server.endpoints or [],
                    change_type=ChangeType.UPDATED,
                    old_data=old_data,
                    new_data=new_data,
                    change_description=f"Server '{db_server.hostname}' updated: {', '.join(changes)}"
                )
                db.add(change_log)

            db.commit()
            db.refresh(db_server)
            logger.info(f"Updated server {server_id}: {db_server.hostname}")
            return db_server
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Integrity error updating server {server_id}: {e}")
            if "hostname" in str(e):
                raise ValueError(f"Hostname '{server_update.hostname}' already exists")
            elif "ip_address" in str(e):
                raise ValueError(f"IP address '{server_update.ip_address}' already exists")
            else:
                raise ValueError("Server with this data already exists")
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating server {server_id}: {e}")
            raise

    @staticmethod
    def delete_server(db: Session, server_id: int) -> bool:
        """Delete server by ID and log the change."""
        try:
            db_server = db.query(Server).filter(Server.id == server_id).first()
            if not db_server:
                return False

            # Store data for change log before deletion
            old_data = {
                "hostname": db_server.hostname,
                "ip_address": db_server.ip_address,
                "username": db_server.username,
                "endpoints": db_server.endpoints or []
            }

            # Log the change
            change_log = ChangeLog(
                server_id=None,  # Server will be deleted
                hostname=db_server.hostname,
                ip_address=db_server.ip_address,
                username=db_server.username,
                endpoints=db_server.endpoints or [],
                change_type=ChangeType.DELETED,
                old_data=old_data,
                change_description=f"Server '{db_server.hostname}' deleted"
            )
            db.add(change_log)

            db.delete(db_server)
            db.commit()
            logger.info(f"Deleted server {server_id}: {db_server.hostname}")
            return True
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting server {server_id}: {e}")
            raise

class ChangeLogCRUD:
    """CRUD operations for ChangeLog model."""

    @staticmethod
    def get_changes(db: Session, skip: int = 0, limit: int = 100, status: Optional[str] = None) -> List[ChangeLog]:
        """Get list of changes with pagination and optional status filter."""
        try:
            query = db.query(ChangeLog)
            if status:
                query = query.filter(ChangeLog.applied_to_ansible == status)
            return query.order_by(ChangeLog.created_at.desc()).offset(skip).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting changes: {e}")
            raise

    @staticmethod
    def get_changes_count(db: Session, status: Optional[str] = None) -> int:
        """Get total count of changes."""
        try:
            query = db.query(ChangeLog)
            if status:
                query = query.filter(ChangeLog.applied_to_ansible == status)
            return query.count()
        except Exception as e:
            logger.error(f"Error counting changes: {e}")
            raise

    @staticmethod
    def get_change(db: Session, change_id: int) -> Optional[ChangeLog]:
        """Get change by ID."""
        try:
            return db.query(ChangeLog).filter(ChangeLog.id == change_id).first()
        except Exception as e:
            logger.error(f"Error getting change {change_id}: {e}")
            raise

    @staticmethod
    def update_change_status(db: Session, change_id: int, status_update: ChangeLogUpdate) -> Optional[ChangeLog]:
        """Update change status."""
        try:
            db_change = db.query(ChangeLog).filter(ChangeLog.id == change_id).first()
            if not db_change:
                return None

            db_change.applied_to_ansible = status_update.applied_to_ansible
            db.commit()
            db.refresh(db_change)
            logger.info(f"Updated change {change_id} status to {status_update.applied_to_ansible}")
            return db_change
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating change {change_id}: {e}")
            raise

# Create instances for easy import
crud_server = ServerCRUD()
crud_change_log = ChangeLogCRUD()
