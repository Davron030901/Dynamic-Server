from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import logging
import uvicorn

from app.database import get_db, create_tables
from app.models import Server
from app.schemas import (
    ServerCreate, 
    ServerUpdate, 
    ServerResponse, 
    ServerListResponse,
    ChangeLogResponse,
    ChangeLogListResponse,
    ChangeLogUpdate,
    ErrorResponse,
    SuccessResponse
)
from app.crud import crud_server, crud_change_log

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Dynamic Server Management API",
    description="A production-ready API for managing server information collected via Ansible",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on application startup."""
    try:
        create_tables()
        logger.info("Application started successfully")
    except Exception as e:
        logger.error(f"Startup error: {e}")
        raise

# Health check endpoint
@app.get("/health", status_code=200)
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "message": "Dynamic Server API is running"}

# Root endpoint
@app.get("/", status_code=200)
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Dynamic Server Management API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

# Get all servers
@app.get(
    "/servers", 
    response_model=ServerListResponse,
    status_code=200,
    summary="Get all servers",
    description="Retrieve a list of all registered servers with pagination support"
)
async def get_servers(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all servers with pagination."""
    try:
        servers = crud_server.get_servers(db, skip=skip, limit=limit)
        total = crud_server.get_servers_count(db)
        
        return ServerListResponse(
            servers=[ServerResponse.from_orm(server) for server in servers],
            total=total
        )
    except Exception as e:
        logger.error(f"Error getting servers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while retrieving servers"
        )

# Get server by ID
@app.get(
    "/servers/{server_id}",
    response_model=ServerResponse,
    status_code=200,
    summary="Get server by ID",
    description="Retrieve a specific server by its ID"
)
async def get_server(server_id: int, db: Session = Depends(get_db)):
    """Get server by ID."""
    try:
        server = crud_server.get_server(db, server_id=server_id)
        if not server:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Server with ID {server_id} not found"
            )
        return ServerResponse.from_orm(server)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting server {server_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while retrieving server"
        )

# Create new server
@app.post(
    "/servers",
    response_model=ServerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new server",
    description="Add a new server to the database"
)
async def create_server(server: ServerCreate, db: Session = Depends(get_db)):
    """Create a new server."""
    try:
        # Check if server already exists
        existing_hostname = crud_server.get_server_by_hostname(db, server.hostname)
        if existing_hostname:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Server with hostname '{server.hostname}' already exists"
            )
        
        existing_ip = crud_server.get_server_by_ip(db, server.ip_address)
        if existing_ip:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Server with IP '{server.ip_address}' already exists"
            )
        
        db_server = crud_server.create_server(db, server)
        
        return ServerResponse.from_orm(db_server)
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error creating server: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while creating server"
        )

# Update server
@app.put(
    "/servers/{server_id}",
    response_model=ServerResponse,
    status_code=200,
    summary="Update server information",
    description="Update information for an existing server"
)
async def update_server(
    server_id: int, 
    server_update: ServerUpdate, 
    db: Session = Depends(get_db)
):
    """Update server information."""
    try:
        # Check if server exists
        existing_server = crud_server.get_server(db, server_id)
        if not existing_server:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Server with ID {server_id} not found"
            )
        
        # Check for conflicts with other servers
        if server_update.hostname:
            hostname_conflict = crud_server.get_server_by_hostname(db, server_update.hostname)
            if hostname_conflict and hostname_conflict.id != server_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Another server with hostname '{server_update.hostname}' already exists"
                )
        
        if server_update.ip_address:
            ip_conflict = crud_server.get_server_by_ip(db, server_update.ip_address)
            if ip_conflict and ip_conflict.id != server_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Another server with IP '{server_update.ip_address}' already exists"
                )
        
        updated_server = crud_server.update_server(db, server_id, server_update)
        
        return ServerResponse.from_orm(updated_server)
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error updating server {server_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while updating server"
        )

# Delete server
@app.delete(
    "/servers/{server_id}",
    response_model=SuccessResponse,
    status_code=200,
    summary="Delete server",
    description="Remove a server from the database"
)
async def delete_server(server_id: int, db: Session = Depends(get_db)):
    """Delete server by ID."""
    try:
        # Store server data before deletion for webhook
        server_to_delete = crud_server.get_server(db, server_id)
        if not server_to_delete:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Server with ID {server_id} not found"
            )
        
        success = crud_server.delete_server(db, server_id)
        
        return SuccessResponse(
            message=f"Server {server_id} deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting server {server_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while deleting server"
        )

# Exception handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "Not Found", "detail": "The requested resource was not found"}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal Server Error", "detail": "An unexpected error occurred"}
    )

# Change Log Endpoints
@app.get(
    "/changes",
    response_model=ChangeLogListResponse,
    status_code=200,
    summary="Get all change logs",
    description="Retrieve a list of all server changes with optional status filtering"
)
async def get_changes(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    db: Session = Depends(get_db)
):
    """Get all change logs with pagination and optional status filter."""
    try:
        # Validate status parameter
        if status and status not in ["pending", "applied", "failed"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Status must be one of: pending, applied, failed"
            )
        
        changes = crud_change_log.get_changes(db, skip=skip, limit=limit, status=status)
        total = crud_change_log.get_changes_count(db, status=status)
        
        return ChangeLogListResponse(
            changes=[ChangeLogResponse.from_orm(change) for change in changes],
            total=total
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting changes: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while retrieving changes"
        )

@app.get(
    "/changes/pending",
    response_model=ChangeLogListResponse,
    status_code=200,
    summary="Get pending changes",
    description="Retrieve all changes that are pending application to Ansible"
)
async def get_pending_changes(db: Session = Depends(get_db)):
    """Get all pending changes."""
    try:
        changes = crud_change_log.get_changes(db, limit=1000, status="pending")
        total = crud_change_log.get_changes_count(db, status="pending")
        
        return ChangeLogListResponse(
            changes=[ChangeLogResponse.from_orm(change) for change in changes],
            total=total
        )
    except Exception as e:
        logger.error(f"Error getting pending changes: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while retrieving pending changes"
        )

@app.get(
    "/changes/{change_id}",
    response_model=ChangeLogResponse,
    status_code=200,
    summary="Get change log by ID",
    description="Retrieve a specific change log by its ID"
)
async def get_change(change_id: int, db: Session = Depends(get_db)):
    """Get change log by ID."""
    try:
        change = crud_change_log.get_change(db, change_id=change_id)
        if not change:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Change log with ID {change_id} not found"
            )
        return ChangeLogResponse.from_orm(change)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting change {change_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while retrieving change"
        )

@app.put(
    "/changes/{change_id}/status",
    response_model=ChangeLogResponse,
    status_code=200,
    summary="Update change log status",
    description="Update the status of a change log (pending, applied, failed)"
)
async def update_change_status(
    change_id: int,
    status_update: ChangeLogUpdate,
    db: Session = Depends(get_db)
):
    """Update change log status."""
    try:
        change = crud_change_log.get_change(db, change_id)
        if not change:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Change log with ID {change_id} not found"
            )
        
        updated_change = crud_change_log.update_change_status(db, change_id, status_update)
        return ChangeLogResponse.from_orm(updated_change)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating change {change_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while updating change status"
        )

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
