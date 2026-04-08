import uuid

from pydantic import BaseModel


class RoleRead(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None

    model_config = {"from_attributes": True}


class RoleCreate(BaseModel):
    name: str
    description: str | None = None


class RoleUpdate(BaseModel):
    name: str
    description: str | None = None


class AssignRoleDTO(BaseModel):
    role_id: uuid.UUID
