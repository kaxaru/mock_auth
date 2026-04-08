import uuid

from pydantic import BaseModel


class PermissionRead(BaseModel):
    id: uuid.UUID
    name: str
    resource: str
    action: str
    codename: str

    model_config = {"from_attributes": True}


class PermissionCreate(BaseModel):
    name: str
    resource: str
    action: str
    codename: str


class AssignPermissionDTO(BaseModel):
    permission_id: uuid.UUID
