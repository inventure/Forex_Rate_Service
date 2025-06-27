from typing import Any

from pydantic import BaseModel


class ExampleResponseSchema(BaseModel):
    status_code: int
    data: Any
