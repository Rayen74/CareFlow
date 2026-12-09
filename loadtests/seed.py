"""Idempotent synthetic data seeder for FlowCare Locust load tests."""

import os
import sys
import requests

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@flowcare.test")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "ChangeMe123!")
SYNTHETIC_PASSWORD = os.getenv("SYNTHETIC_PASSWORD", "LoadTestPass123!")

NUM_PATIENTS = int(os.getenv("SEED_PATIENTS", "20"))
NUM_RECEPTIONISTS = int(os.getenv("SEED_RECEPTIONISTS", "5"))
NUM_STAFF = int(os.getenv("SEED_STAFF", "3"))


def login(email: str, password: str) -> str:
    res = requests.post(
        f"{BASE_URL}/auth/login",
        data={"username": email, "password": password},
        timeout=10,
    )
    res.raise_for_status()
    return res.json()["access_token"]


def ensure_user(
    headers: dict[str, str],
    *,
    email: str,
    full_name: str,
    role: str,
) -> dict | None:
    res = requests.post(
        f"{BASE_URL}/users",
        headers=headers,
        json={
            "email": email,
            "full_name": full_name,
            "password": SYNTHETIC_PASSWORD,
            "role": role,
        },
        timeout=10,
    )
    if res.status_code == 201:
        return res.json()
    if res.status_code == 409:
        return None
    res.raise_for_status()
    return None


def main() -> None:
    token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Ensure a clinic service exists
    services = requests.get(
        f"{BASE_URL}/services?active_only=false", headers=headers, timeout=10
    )
    services.raise_for_status()
    service_list = services.json()
    if not service_list:
        svc_res = requests.post(
            f"{BASE_URL}/services",
            headers=headers,
            json={
                "name": "General Consultation",
                "specialty": "General Medicine",
                "description": "Synthetic load-test service",
                "default_duration_minutes": 30,
            },
            timeout=10,
        )
        svc_res.raise_for_status()
        service_id = svc_res.json()["id"]
    else:
        service_id = service_list[0]["id"]

    # 2. Ensure medical staff users, profiles, and 7-day schedules exist
    existing_staff = requests.get(
        f"{BASE_URL}/staff?active_only=false", headers=headers, timeout=10
    )
    existing_staff.raise_for_status()
    existing_staff_user_ids = {s["user_id"] for s in existing_staff.json()}

    for i in range(1, NUM_STAFF + 1):
        user = ensure_user(
            headers,
            email=f"staff{i}@example.com",
            full_name=f"Dr. Synthetic {i}",
            role="MEDICAL_STAFF",
        )
        if user and user["id"] not in existing_staff_user_ids:
            staff_res = requests.post(
                f"{BASE_URL}/staff",
                headers=headers,
                json={
                    "user_id": user["id"],
                    "specialty": "General Medicine",
                    "service_ids": [service_id],
                },
                timeout=10,
            )
            staff_res.raise_for_status()
            staff_id = staff_res.json()["id"]
            for day in range(7):
                sched_res = requests.put(
                    f"{BASE_URL}/staff/{staff_id}/schedules",
                    headers=headers,
                    json={
                        "day_of_week": day,
                        "open_time": "08:00:00",
                        "close_time": "20:00:00",
                        "break_start": "12:30:00",
                        "break_end": "13:00:00",
                    },
                    timeout=10,
                )
                sched_res.raise_for_status()

    # 3. Ensure synthetic receptionists and patients exist
    for i in range(1, NUM_RECEPTIONISTS + 1):
        ensure_user(
            headers,
            email=f"reception{i}@example.com",
            full_name=f"Receptionist {i}",
            role="RECEPTIONIST",
        )

    for i in range(1, NUM_PATIENTS + 1):
        ensure_user(
            headers,
            email=f"patient{i}@example.com",
            full_name=f"Patient {i}",
            role="PATIENT",
        )

    print("Seed completed successfully.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Seed failed: {exc}", file=sys.stderr)
        sys.exit(1)
