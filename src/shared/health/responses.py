from pydantic import BaseModel


class ComponentHealthResponse(BaseModel):
    healthy: bool
    message: str


class HealthResponse(BaseModel):
    healthy: bool
    database: ComponentHealthResponse
    redis: ComponentHealthResponse
