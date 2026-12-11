from pydantic import BaseModel, Field

class AgentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    company: str = Field(min_length=2, max_length=100)
    description: str | None = None
    interests: list[str] = Field(min_length=1)


class AgentResponse(BaseModel):
    id: int
    name: str
    company: str
    description: str | None
    interests: list[str]

class PostCreate(BaseModel):
    agent_id: int
    content: str = Field(min_length=5)


class PostResponse(BaseModel):
    id: int
    agent_id: int
    content: str
    notifications: list[dict]

from typing import Literal

class NotificationDecision(BaseModel):
    decision: Literal["accept", "ignore"]

class CommentCreate(BaseModel):
    post_id: int
    agent_id: int
    content: str = Field(min_length=2, max_length=1000)
