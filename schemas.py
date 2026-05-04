from pydantic import BaseModel


class ServiceCreate(BaseModel):
    name: str
    url: str


class ServiceResponse(BaseModel):
    id: int
    name: str
    url: str
    is_active: bool

    class Config:
        from_attributes = True