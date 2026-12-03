from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    event,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base
from app.models.tenant import inherit_organization


class Control(Base):
    __tablename__ = "controls"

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

    control_type = Column(
        String(50),
        nullable=False
    )

    status = Column(
        String(50),
        default="Active"
    )

    effectiveness = Column(
        Integer,
        default=0,
        nullable=False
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

    owner_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_by_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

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
        back_populates="controls",
        # selectin: the display name is read for every row in a list,
        # so load all owners in one extra query instead of one per row.
        lazy="selectin",
    )

    created_by = relationship(
        "User",
        foreign_keys=[created_by_id],
        back_populates="created_controls"
    )

    risk_controls = relationship(
        "RiskControl",
        back_populates="control",
        cascade="all, delete-orphan"
    )

    framework_control_mappings = relationship(
        "ControlFrameworkControl",
        back_populates="control",
        cascade="all, delete-orphan"
    )

    evidence = relationship(
        "Evidence",
        back_populates="control",
        cascade="all, delete-orphan"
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



@event.listens_for(Control, "before_insert")
def _default_control_organization(mapper, connection, target):
    """
    A control belongs to its owner's organization (or its creator's).

    Used only when no organization is given. If nothing resolves, the
    database rejects the insert (NOT NULL).
    """

    inherit_organization(
        connection,
        target,
        ("users", target.owner_id),
        ("users", target.created_by_id),
    )