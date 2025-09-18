from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime

class ServerBase(BaseModel):
    """Base schema for Server with common fields."""
    hostname: str = Field(..., min_length=1, max_length=255, description="Server hostname")
    ip_address: str = Field(..., min_length=7, max_length=45, description="Server IP address (IPv4 or IPv6)")
    username: str = Field(default="ubuntu", min_length=1, max_length=100, description="SSH username")
    endpoints: Optional[List[str]] = Field(default=[], description="List of available endpoints/ports")

    @validator('hostname')
    def validate_hostname(cls, v):
        """Validate hostname format."""
        if not v or not v.strip():
            raise ValueError('Hostname cannot be empty')
        return v.strip()

    @validator('ip_address')
    def validate_ip_address(cls, v):
        """Basic IP address validation."""
        import ipaddress
        try:
            ipaddress.ip_address(v)
            return v
        except ValueError:
            raise ValueError('Invalid IP address format')

    @validator('endpoints', pre=True)
    def validate_endpoints(cls, v):
        """Ensure endpoints is a list."""
        if v is None:
            return []
        if isinstance(v, str):
            return [v]
        if not isinstance(v, list):
            raise ValueError('Endpoints must be a list of strings')
        return v

class ServerCreate(ServerBase):
    """Schema for creating a new server."""
    pass

class ServerUpdate(BaseModel):
    """Schema for updating server information."""
    hostname: Optional[str] = Field(None, min_length=1, max_length=255)
    ip_address: Optional[str] = Field(None, min_length=7, max_length=45)
    username: Optional[str] = Field(None, min_length=1, max_length=100)
    endpoints: Optional[List[str]] = Field(None)

    @validator('hostname')
    def validate_hostname(cls, v):
        if v is not None and (not v or not v.strip()):
            raise ValueError('Hostname cannot be empty')
        return v.strip() if v else v

    @validator('ip_address')
    def validate_ip_address(cls, v):
        if v is not None:
            import ipaddress
            try:
                ipaddress.ip_address(v)
            except ValueError:
                raise ValueError('Invalid IP address format')
        return v

    @validator('endpoints', pre=True)
    def validate_endpoints(cls, v):
        if v is None:
            return v
        if isinstance(v, str):
            return [v]
        if not isinstance(v, list):
            raise ValueError('Endpoints must be a list of strings')
        return v

class ServerResponse(ServerBase):
    """Schema for server responses including database fields."""
    id: int
    last_updated: datetime

    class Config:
        from_attributes = True  # For Pydantic v2
        # orm_mode = True  # For Pydantic v1

class ServerListResponse(BaseModel):
    """Schema for server list responses."""
    servers: List[ServerResponse]
    total: int

# Change Log Schemas
class ChangeLogResponse(BaseModel):
    """Schema for change log responses."""
    id: int
    server_id: Optional[int]
    hostname: str
    ip_address: str
    username: str
    endpoints: List[str]
    change_type: str
    old_data: Optional[dict]
    new_data: Optional[dict]
    change_description: Optional[str]
    created_at: datetime
    applied_to_ansible: str

    class Config:
        from_attributes = True

class ChangeLogListResponse(BaseModel):
    """Schema for change log list responses."""
    changes: List[ChangeLogResponse]
    total: int

class ChangeLogUpdate(BaseModel):
    """Schema for updating change log status."""
    applied_to_ansible: str = Field(..., pattern="^(pending|applied|failed)$")

class ErrorResponse(BaseModel):
    """Schema for error responses."""
    error: str
    detail: Optional[str] = None

class SuccessResponse(BaseModel):
    """Schema for success responses."""
    message: str
    data: Optional[dict] = None
