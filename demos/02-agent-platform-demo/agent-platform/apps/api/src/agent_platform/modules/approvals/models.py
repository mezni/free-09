from pydantic import BaseModel


class Review(BaseModel):
    approved: bool
    comments: str


class Approve(BaseModel):
    digest: str
