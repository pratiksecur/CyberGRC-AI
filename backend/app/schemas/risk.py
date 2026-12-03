from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from enum import Enum


class RiskStatus(str, Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    PENDING = "Pending"
    CLOSED = "Closed"


class RiskCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title: str = Field(
        ...,
        min_length=5,
        max_length=255
    )

    description: str = Field(
        ...,
        min_length=10
    )

    likelihood: int = Field(
        ...,
        ge=1,
        le=5
    )

    impact: int = Field(
        ...,
        ge=1,
        le=5
    )

    owner_id: int

    # Accept and validate legacy clients that send status, but the create
    # service deliberately initializes lifecycle state server-side.
    status: Optional[RiskStatus] = None


class RiskUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )

    title: Optional[str] = Field(
        None,
        min_length=5,
        max_length=255
    )

    description: Optional[str] = Field(
        None,
        min_length=10
    )

    likelihood: Optional[int] = Field(
        None,
        ge=1,
        le=5
    )

    impact: Optional[int] = Field(
        None,
        ge=1,
        le=5
    )

    status: Optional[RiskStatus] = Field(
        None
    )

    owner_id: Optional[int] = None


class RiskResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    title: str

    description: str

    likelihood: int

    impact: int

    risk_score: int

    status: str

    owner_id: int

    # Resolved on the server so every role sees a name, not an id.
    owner_name: str | None = None

    created_by_id: int

    created_at: datetime

    updated_at: datetime