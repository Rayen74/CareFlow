"""API tests for clinic services, staff schedules, patient profiles, and appointments."""

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient


def _auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    res = client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _future_weekday_slot(weekday: int, hour: int, minute: int = 0) -> datetime:
    now = datetime.now(timezone.utc)
    days_ahead = (weekday - now.weekday()) % 7
    if days_ahead == 0:
        days_ahead = 7
    target_date = (now + timedelta(days=days_ahead)).date()
    return datetime(
        target_date.year,
        target_date.month,
        target_date.day,
        hour,
        minute,
        tzinfo=timezone.utc,
    )


def test_clinic_and_appointment_lifecycle(
    client: TestClient, admin_headers: dict[str, str]
):
    admin_hdr = admin_headers

    # 1. Create a MEDICAL_STAFF user and a PATIENT user
    staff_user_res = client.post(
        "/users",
        headers=admin_hdr,
        json={
            "email": "dr.smith@example.com",
            "full_name": "Dr. Smith",
            "password": "StaffPass123!",
            "role": "MEDICAL_STAFF",
        },
    )
    assert staff_user_res.status_code == 201
    staff_user_id = staff_user_res.json()["id"]

    reg_res = client.post(
        "/auth/register",
        json={
            "email": "alice@example.com",
            "full_name": "Alice Patient",
            "password": "PatientPass123!",
        },
    )
    assert reg_res.status_code == 201
    patient_hdr = _auth_header(client, "alice@example.com", "PatientPass123!")
    staff_hdr = _auth_header(client, "dr.smith@example.com", "StaffPass123!")

    # Patient profile was auto-created
    me_patient = client.get("/patients/me", headers=patient_hdr)
    assert me_patient.status_code == 200
    patient_id = me_patient.json()["id"]

    # 2. Create service & staff profile & Monday schedule (09:00-17:00, break 12:00-13:00)
    svc_res = client.post(
        "/services",
        headers=admin_hdr,
        json={
            "name": "General Consultation",
            "specialty": "General Medicine",
            "default_duration_minutes": 30,
        },
    )
    assert svc_res.status_code == 201
    service_id = svc_res.json()["id"]

    staff_res = client.post(
        "/staff",
        headers=admin_hdr,
        json={
            "user_id": staff_user_id,
            "specialty": "General Medicine",
            "service_ids": [service_id],
        },
    )
    assert staff_res.status_code == 201
    staff_id = staff_res.json()["id"]

    sched_res = client.put(
        f"/staff/{staff_id}/schedules",
        headers=admin_hdr,
        json={
            "day_of_week": 0,
            "open_time": "09:00:00",
            "close_time": "17:00:00",
            "break_start": "12:00:00",
            "break_end": "13:00:00",
        },
    )
    assert sched_res.status_code == 200

    # Medical staff can view own schedule
    my_sched = client.get("/staff/me/schedules", headers=staff_hdr)
    assert my_sched.status_code == 200
    assert len(my_sched.json()) == 1

    # 3. Validation failures: outside hours, during break, in the past
    outside_res = client.post(
        "/appointments",
        headers=patient_hdr,
        json={
            "staff_member_id": staff_id,
            "service_id": service_id,
            "start_at": _future_weekday_slot(0, 8, 0).isoformat(),
        },
    )
    assert outside_res.status_code == 400

    break_res = client.post(
        "/appointments",
        headers=patient_hdr,
        json={
            "staff_member_id": staff_id,
            "service_id": service_id,
            "start_at": _future_weekday_slot(0, 12, 15).isoformat(),
        },
    )
    assert break_res.status_code == 400

    past_res = client.post(
        "/appointments",
        headers=patient_hdr,
        json={
            "staff_member_id": staff_id,
            "service_id": service_id,
            "start_at": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
        },
    )
    assert past_res.status_code == 400

    # 4. Valid booking -> end_at is computed server-side (+30 min)
    slot_10 = _future_weekday_slot(0, 10, 0)
    book_res = client.post(
        "/appointments",
        headers=patient_hdr,
        json={
            "staff_member_id": staff_id,
            "service_id": service_id,
            "start_at": slot_10.isoformat(),
        },
    )
    assert book_res.status_code == 201
    appt = book_res.json()
    assert appt["patient_id"] == patient_id
    assert appt["status"] == "CONFIRMED"

    # Overlapping booking -> 409 Conflict
    conflict_res = client.post(
        "/appointments",
        headers=patient_hdr,
        json={
            "staff_member_id": staff_id,
            "service_id": service_id,
            "start_at": _future_weekday_slot(0, 10, 15).isoformat(),
        },
    )
    assert conflict_res.status_code == 409

    # 5. Reschedule to 10:15 (overlapping own previous slot) -> succeeds because self is excluded
    resched_res = client.patch(
        f"/appointments/{appt['id']}/reschedule",
        headers=patient_hdr,
        json={"start_at": _future_weekday_slot(0, 10, 15).isoformat()},
    )
    assert resched_res.status_code == 200

    # 6. Cancel -> frees the slot
    cancel_res = client.post(
        f"/appointments/{appt['id']}/cancel",
        headers=patient_hdr,
    )
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "CANCELLED"

    rebook_res = client.post(
        "/appointments",
        headers=patient_hdr,
        json={
            "staff_member_id": staff_id,
            "service_id": service_id,
            "start_at": _future_weekday_slot(0, 10, 15).isoformat(),
        },
    )
    assert rebook_res.status_code == 201
