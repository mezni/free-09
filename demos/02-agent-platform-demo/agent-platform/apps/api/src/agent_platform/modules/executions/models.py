from pydantic import BaseModel


class Change(BaseModel):
    repo: str
    path: str
    content: str
    request: str
    run_id: str | None = None
