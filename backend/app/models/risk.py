from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    event,
    select,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.database import Base


class Risk(Base):
    __tablename__ = "risks"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    title = Column(
        String(255),
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    likelihood = Column(
        Integer,
        nullable=False
    )

    impact = Column(
        Integer,
        nullable=False
    )

    risk_score = Column(
        Integer,
        nullable=False
    )

    status = Column(
        String(50),
        default="Open"
    )

    # ======================================================
    # Tenant Ownership
    # ======================================================

    organization_id = Column(
        Integer,
        ForeignKey("organizations.id"),
        nullable=False,
        index=True,
    )

    # ======================================================
    # Ownership
    # ======================================================

    owner_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # ======================================================
    # Creation Attribution
    # ======================================================

    created_by_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # ======================================================
    # Timestamps
    # ======================================================

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    # ======================================================
    # Relationships
    # ======================================================

    organization = relationship(
        "Organization",
        foreign_keys=[organization_id],
    )

    owner = relationship(
        "User",
        foreign_keys=[owner_id],
        back_populates="risks",
        # selectin: the display name is read for every row in a list,
        # so load all owners in one extra query instead of one per row.
        lazy="selectin",
    )

    created_by = relationship(
        "User",
        foreign_keys=[created_by_id],
        back_populates="created_risks"
    )

    risk_controls = relationship(
        "RiskControl",
        back_populates="risk",
        cascade="all, delete-orphan"
    )

    risk_treatments = relationship(
        "RiskTreatment",
        back_populates="risk",
        cascade="all, delete-orphan",
        order_by="RiskTreatment.created_at",
    )

    response_decisions = relationship(
        "RiskResponseDecisionRecord",
        back_populates="risk",
        cascade="all, delete-orphan",
        order_by="RiskResponseDecisionRecord.created_at",
    )

    response_executions = relationship(
        "RiskResponseExecutionRecord",
        back_populates="risk",
        cascade="all, delete-orphan",
        order_by="RiskResponseExecutionRecord.created_at",
    )

    response_workflows = relationship(
        "RiskResponseWorkflowRecord",
        back_populates="risk",
        cascade="all, delete-orphan",
        order_by="RiskResponseWorkflowRecord.created_at",
    )

    # ------------------------------------------------------
    # Display name
    # ------------------------------------------------------
    #
    # The API used to return only the id, which left the UI showing
    # "User #2" in tables. Resolving the name here keeps the lookup on
    # the server, where the relationship already exists, so every role
    # sees a name without needing the admin-only user list.

    @property
    def owner_name(self) -> str | None:
        return self.owner.full_name if self.owner else None



@event.listens_for(Risk, "before_insert")
def _default_risk_organization(mapper, connection, target):
    """
    A risk always belongs to a tenant.

    When no organization is given, use the owner's organization. If the
    owner cannot be found the column stays empty and the database rejects
    the insert (NOT NULL), so a risk can never be stored without a tenant.
    """

    if target.organization_id is not None:
        return

    from app.models.user import User

    users = User.__table__

    organization_id = connection.execute(
        select(users.c.organization_id).where(
            users.c.id == target.owner_id
        )
    ).scalar_one_or_none()

    if organization_id is not None:
        target.organization_id = organization_id