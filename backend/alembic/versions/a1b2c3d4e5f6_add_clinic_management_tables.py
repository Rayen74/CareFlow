"""add clinic management tables

Revision ID: a1b2c3d4e5f6
Revises: 38b185e81672
Create Date: 2026-12-09 13:45:00.000000

"""
from typing import Sequence, Union
import uuid

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "38b185e81672"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create clinic management tables and backfill patient profiles."""
    op.create_table(
        "services",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("specialty", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("default_duration_minutes", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_services_name"), "services", ["name"], unique=True)
    op.create_index(
        op.f("ix_services_specialty"), "services", ["specialty"], unique=False
    )

    op.create_table(
        "staff_members",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("specialty", sa.String(length=100), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_staff_members_user_id"),
        "staff_members",
        ["user_id"],
        unique=True,
    )

    op.create_table(
        "staff_services",
        sa.Column("staff_member_id", sa.Uuid(), nullable=False),
        sa.Column("service_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["service_id"], ["services.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["staff_member_id"], ["staff_members.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("staff_member_id", "service_id"),
    )

    op.create_table(
        "work_schedules",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("staff_member_id", sa.Uuid(), nullable=False),
        sa.Column("day_of_week", sa.Integer(), nullable=False),
        sa.Column("open_time", sa.Time(), nullable=False),
        sa.Column("close_time", sa.Time(), nullable=False),
        sa.Column("break_start", sa.Time(), nullable=True),
        sa.Column("break_end", sa.Time(), nullable=True),
        sa.ForeignKeyConstraint(
            ["staff_member_id"], ["staff_members.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "staff_member_id", "day_of_week", name="uq_staff_day"
        ),
    )
    op.create_index(
        op.f("ix_work_schedules_staff_member_id"),
        "work_schedules",
        ["staff_member_id"],
        unique=False,
    )

    op.create_table(
        "patients",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("phone", sa.String(length=30), nullable=True),
        sa.Column("date_of_birth", sa.Date(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_patients_user_id"), "patients", ["user_id"], unique=True
    )

    op.create_table(
        "appointments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("patient_id", sa.Uuid(), nullable=False),
        sa.Column("staff_member_id", sa.Uuid(), nullable=False),
        sa.Column("service_id", sa.Uuid(), nullable=False),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "status",
            sa.Enum("CONFIRMED", "CANCELLED", name="appointment_status"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["patient_id"], ["patients.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["service_id"], ["services.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["staff_member_id"], ["staff_members.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_appointments_end_at"), "appointments", ["end_at"], unique=False
    )
    op.create_index(
        op.f("ix_appointments_patient_id"),
        "appointments",
        ["patient_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_appointments_service_id"),
        "appointments",
        ["service_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_appointments_staff_member_id"),
        "appointments",
        ["staff_member_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_appointments_start_at"),
        "appointments",
        ["start_at"],
        unique=False,
    )

    # Backfill Patient profiles for existing PATIENT users
    conn = op.get_bind()
    patient_users = conn.execute(
        sa.text(
            "SELECT id FROM users WHERE role = 'PATIENT' "
            "AND id NOT IN (SELECT user_id FROM patients)"
        )
    ).fetchall()
    for (user_id,) in patient_users:
        conn.execute(
            sa.text(
                "INSERT INTO patients (id, user_id) VALUES (:id, :user_id)"
            ),
            {"id": uuid.uuid4(), "user_id": user_id},
        )


def downgrade() -> None:
    """Drop clinic management tables."""
    op.drop_index(op.f("ix_appointments_start_at"), table_name="appointments")
    op.drop_index(
        op.f("ix_appointments_staff_member_id"), table_name="appointments"
    )
    op.drop_index(op.f("ix_appointments_service_id"), table_name="appointments")
    op.drop_index(op.f("ix_appointments_patient_id"), table_name="appointments")
    op.drop_index(op.f("ix_appointments_end_at"), table_name="appointments")
    op.drop_table("appointments")
    op.execute("DROP TYPE IF EXISTS appointment_status")

    op.drop_index(op.f("ix_patients_user_id"), table_name="patients")
    op.drop_table("patients")

    op.drop_index(
        op.f("ix_work_schedules_staff_member_id"), table_name="work_schedules"
    )
    op.drop_table("work_schedules")
    op.drop_table("staff_services")

    op.drop_index(op.f("ix_staff_members_user_id"), table_name="staff_members")
    op.drop_table("staff_members")

    op.drop_index(op.f("ix_services_specialty"), table_name="services")
    op.drop_index(op.f("ix_services_name"), table_name="services")
    op.drop_table("services")
