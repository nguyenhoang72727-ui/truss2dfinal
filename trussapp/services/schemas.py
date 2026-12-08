"""Request contracts shared by the public gateway and model service."""

from pydantic import BaseModel


class CreateRequest(BaseModel):
    template: str | None = None
    truss: dict | None = None
