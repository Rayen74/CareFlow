"""Locust load-test scenarios for FlowCare (Patient 4 : Receptionist 1)."""

import itertools
import os
import random
from datetime import datetime, timedelta, timezone

from locust import HttpUser, between, events, task

SYNTHETIC_PASSWORD = os.getenv("SYNTHETIC_PASSWORD", "LoadTestPass123!")
NUM_PATIENTS = int(os.getenv("SEED_PATIENTS", "20"))
NUM_RECEPTIONISTS = int(os.getenv("SEED_RECEPTIONISTS", "5"))

# Configurable CI thresholds (default: < 1% failure rate, p95 < 2000 ms)
MAX_FAIL_RATIO = float(os.getenv("LOCUST_MAX_FAIL_RATIO", "0.01"))
MAX_P95_MS = float(os.getenv("LOCUST_MAX_P95_MS", "2000"))

_patient_counter = itertools.cycle(range(1, NUM_PATIENTS + 1))
_reception_counter = itertools.cycle(range(1, NUM_RECEPTIONISTS + 1))

# Shared contention slot for concurrent booking tests (tomorrow at 10:00 UTC)
_tomorrow = (datetime.now(timezone.utc) + timedelta(days=1)).date()
CONCURRENT_SLOT = datetime(
    _tomorrow.year, _tomorrow.month, _tomorrow.day, 10, 0, tzinfo=timezone.utc
).isoformat()


def _future_slot(days_ahead: int, hour: int, minute: int = 0) -> str:
    target = (datetime.now(timezone.utc) + timedelta(days=days_ahead)).date()
    return datetime(
        target.year, target.month, target.day, hour, minute, tzinfo=timezone.utc
    ).isoformat()


@events.quitting.add_listener
def enforce_thresholds(environment, **kwargs):
    """Fail the Locust process with exit code 1 if SLA thresholds are breached."""
    total = environment.stats.total
    if total.num_requests == 0:
        return
    fail_ratio = total.fail_ratio
    p95 = total.get_response_time_percentile(0.95) or 0.0
    if fail_ratio > MAX_FAIL_RATIO or p95 > MAX_P95_MS:
        print(
            f"THRESHOLD BREACHED: fail_ratio={fail_ratio:.4f} (max {MAX_FAIL_RATIO}), "
            f"p95={p95:.1f}ms (max {MAX_P95_MS}ms)"
        )
        environment.process_exit_code = 1


class BaseFlowCareUser(HttpUser):
    abstract = True
    wait_time = between(0.5, 1.5)
    headers: dict[str, str]
    service_id: str | None = None
    staff_id: str | None = None

    def authenticate(self, email: str) -> None:
        res = self.client.post(
            "/auth/login",
            data={"username": email, "password": SYNTHETIC_PASSWORD},
            name="/auth/login",
        )
        res.raise_for_status()
        token = res.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {token}"}

        svcs = self.client.get("/services", headers=self.headers, name="/services")
        if svcs.ok and svcs.json():
            self.service_id = svcs.json()[0]["id"]

        staff = self.client.get("/staff", headers=self.headers, name="/staff")
        if staff.ok and staff.json():
            self.staff_id = staff.json()[0]["id"]


class PatientUser(BaseFlowCareUser):
    weight = 4

    def on_start(self) -> None:
        idx = next(_patient_counter)
        self.authenticate(f"patient{idx}@example.com")
        self.booked_ids: list[str] = []

    @task(3)
    def browse_catalog_and_appointments(self) -> None:
        self.client.get("/services", headers=self.headers, name="/services")
        self.client.get("/staff", headers=self.headers, name="/staff")
        self.client.get("/patients/me", headers=self.headers, name="/patients/me")
        self.client.get("/appointments", headers=self.headers, name="/appointments")

    @task(2)
    def book_random_slot(self) -> None:
        if not self.service_id or not self.staff_id:
            return
        slot = _future_slot(
            days_ahead=random.randint(2, 30),
            hour=random.choice([8, 9, 10, 11, 14, 15, 16, 17, 18]),
            minute=random.choice([0, 30]),
        )
        with self.client.post(
            "/appointments",
            headers=self.headers,
            json={
                "staff_member_id": self.staff_id,
                "service_id": self.service_id,
                "start_at": slot,
            },
            name="/appointments [book]",
            catch_response=True,
        ) as resp:
            if resp.status_code == 201:
                self.booked_ids.append(resp.json()["id"])
                resp.success()
            elif resp.status_code == 409:
                # Expected business conflict when another user booked this slot
                resp.success()

    @task(1)
    def concurrent_slot_contention(self) -> None:
        if not self.service_id or not self.staff_id:
            return
        with self.client.post(
            "/appointments",
            headers=self.headers,
            json={
                "staff_member_id": self.staff_id,
                "service_id": self.service_id,
                "start_at": CONCURRENT_SLOT,
            },
            name="/appointments [concurrent-contention]",
            catch_response=True,
        ) as resp:
            if resp.status_code in (201, 409):
                resp.success()

    @task(1)
    def reschedule_or_cancel_own(self) -> None:
        if not self.booked_ids:
            return
        appt_id = self.booked_ids.pop(0)
        new_slot = _future_slot(
            days_ahead=random.randint(31, 60),
            hour=random.choice([9, 11, 15, 17]),
        )
        with self.client.patch(
            f"/appointments/{appt_id}/reschedule",
            headers=self.headers,
            json={"start_at": new_slot},
            name="/appointments/{id}/reschedule",
            catch_response=True,
        ) as resp:
            if resp.status_code in (200, 409):
                resp.success()

        self.client.post(
            f"/appointments/{appt_id}/cancel",
            headers=self.headers,
            name="/appointments/{id}/cancel",
        )


class ReceptionistUser(BaseFlowCareUser):
    weight = 1

    def on_start(self) -> None:
        idx = next(_reception_counter)
        self.authenticate(f"reception{idx}@example.com")

    @task(3)
    def view_clinic_operations(self) -> None:
        self.client.get("/services", headers=self.headers, name="/services")
        self.client.get("/staff", headers=self.headers, name="/staff")
        if self.staff_id:
            self.client.get(
                f"/staff/{self.staff_id}/schedules",
                headers=self.headers,
                name="/staff/{id}/schedules",
            )
        self.client.get("/patients", headers=self.headers, name="/patients")
        self.client.get("/appointments", headers=self.headers, name="/appointments")
