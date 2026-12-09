"""PostgreSQL-backed concurrency integration tests for appointment booking.

Set POSTGRES_TEST_URL to run against a real PostgreSQL instance, e.g.:
    POSTGRES_TEST_URL=postgresql+psycopg://flowcare:flowcare_dev@localhost:5433/flowcare
"""

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.session import Base
from app.models.clinic import Service, StaffMember, WorkSchedule
from app.models.patient import Patient
from app.models.user import Role, User
from app.services import appointment_service

POSTGRES_TEST_URL = os.getenv("POSTGRES_TEST_URL")


@pytest.mark.postgres
@pytest.mark.skipif(
    not POSTGRES_TEST_URL,
    reason="POSTGRES_TEST_URL not set; skipping PostgreSQL integration test",
)
def test_concurrent_booking_serializes_with_for_update():
    """Only one of 5 concurrent booking attempts for the same slot may succeed."""
    assert POSTGRES_TEST_URL is not None
    engine = create_engine(POSTGRES_TEST_URL)
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with SessionLocal() as db:
        staff_user = User(
            email=f"conc-staff-{datetime.now().timestamp()}@flowcare.test",
            full_name="Conc Staff",
            hashed_password="hash",
            role=Role.MEDICAL_STAFF,
        )
        patient_user = User(
            email=f"conc-pat-{datetime.now().timestamp()}@flowcare.test",
            full_name="Conc Patient",
            hashed_password="hash",
            role=Role.PATIENT,
        )
        db.add_all([staff_user, patient_user])
        db.flush()

        service = Service(
            name=f"Conc Service {datetime.now().timestamp()}",
            specialty="General",
            default_duration_minutes=30,
        )
        staff = StaffMember(user_id=staff_user.id, services=[service])
        patient = Patient(user_id=patient_user.id)
        db.add_all([service, staff, patient])
        db.flush()

        now = datetime.now(timezone.utc)
        days_ahead = (0 - now.weekday()) % 7 or 7
        target_date = (now + timedelta(days=days_ahead)).date()
        slot = datetime(
            target_date.year,
            target_date.month,
            target_date.day,
            11,
            0,
            tzinfo=timezone.utc,
        )

        db.add(
            WorkSchedule(
                staff_member_id=staff.id,
                day_of_week=0,
                open_time=datetime.strptime("09:00", "%H:%M").time(),
                close_time=datetime.strptime("17:00", "%H:%M").time(),
            )
        )
        db.commit()
        ids = (patient.id, staff.id, service.id, slot)

    def attempt_book() -> str:
        with SessionLocal() as db:
            try:
                appointment_service.book_appointment(
                    db,
                    patient_id=ids[0],
                    staff_member_id=ids[1],
                    service_id=ids[2],
                    start_at=ids[3],
                )
                return "ok"
            except appointment_service.AppointmentError as exc:
                return f"err:{exc.status_code}"

    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda _: attempt_book(), range(5)))

    assert results.count("ok") == 1
    assert results.count("err:409") == 4
