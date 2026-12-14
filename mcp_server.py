import os
from google.cloud import storage
import ipaddress
import json
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from fastmcp import FastMCP


mcp = FastMCP("auth-log-analyzer")
SAMPLE_LOG = Path(__file__).with_name("sample_auth.jsonl")
ALERT_WINDOW = timedelta(minutes=5)
MIN_FAILED_ATTEMPTS = 3


@dataclass
class LoginEvent:
    timestamp: datetime
    timestamp_text: str
    username: str
    source_ip: str
    status: str


def read_log_lines() -> Iterator[str]:
    uri = os.getenv("LOGINTRACE_LOG_URI")

    if not uri:
        with SAMPLE_LOG.open(encoding="utf-8") as log_file:
            yield from log_file
        return

    if not uri.startswith("gs://"):
        raise ValueError("The log URI must start with gs://")

    bucket_name, _, object_name = uri.removeprefix("gs://").partition("/")
    if not bucket_name or not object_name:
        raise ValueError("Use a log URI like gs://bucket/file.jsonl")

    client = storage.Client()
    blob = client.bucket(bucket_name).blob(object_name)
    yield from blob.download_as_text(encoding="utf-8").splitlines()


def read_login_events() -> Iterator[LoginEvent | None]:
    for line in read_log_lines():
        yield parse_login_line(line)


def parse_login_line(line: str) -> LoginEvent | None:
    """Turn one line into a login event if it has valid fields."""
    try:
        record = json.loads(line)
    except json.JSONDecodeError:
        return None

    if not isinstance(record, dict):
        return None

    timestamp_text = record.get("timestamp")
    username = record.get("username")
    source_ip = record.get("source_ip")
    status = record.get("status")

    if (
        not isinstance(timestamp_text, str)
        or not isinstance(username, str)
        or not username.strip()
        or not isinstance(source_ip, str)
        or not isinstance(status, str)
        or status not in {"success", "failure"}
    ):
        return None

    try:
        timestamp = datetime.fromisoformat(timestamp_text.replace("Z", "+00:00"))
        ipaddress.ip_address(source_ip)
    except ValueError:
        return None

    if timestamp.utcoffset() != timedelta(0):
        return None

    return LoginEvent(
        timestamp=timestamp,
        timestamp_text=timestamp_text,
        username=username,
        source_ip=source_ip,
        status=status,
    )


@mcp.tool
def summarize_auth_log() -> str:
    """Count successful, failed, and skipped lines in the sample login log."""
    passed = 0
    failed = 0
    skipped = 0

    for event in read_login_events():
        if event is None:
            skipped += 1
        elif event.status == "success":
            passed += 1
        else:
            failed += 1

    return f"Passed: {passed}\nFailed: {failed}\nSkipped: {skipped}"


@mcp.tool
def find_suspicious_logins() -> str:
    """Find three or more failures for the same user and IP within five minutes.

    Include a successful login if it happened within five minutes of the last
    failure in the group.
    """
    events_by_identity: dict[tuple[str, str], list[LoginEvent]] = {}

    for event in read_login_events():
        if event is None:
            continue

        identity = (event.username, event.source_ip)
        events_by_identity.setdefault(identity, []).append(event)

    alerts = []

    for (username, source_ip), events in events_by_identity.items():
        events.sort(key=lambda event: event.timestamp)
        failures = [event for event in events if event.status == "failure"]
        start = 0

        while start + MIN_FAILED_ATTEMPTS <= len(failures):
            first_failure = failures[start].timestamp
            end = start

            while (
                end < len(failures)
                and failures[end].timestamp - first_failure <= ALERT_WINDOW
            ):
                end += 1

            if end - start < MIN_FAILED_ATTEMPTS:
                start += 1
                continue

            burst = failures[start:end]
            last_failure = burst[-1].timestamp
            alert = {
                "username": username,
                "ip_address": source_ip,
                "failed_attempt_count": len(burst),
                "failed_timestamps": [event.timestamp_text for event in burst],
            }

            for event in events:
                if (
                    event.status == "success"
                    and last_failure <= event.timestamp <= last_failure + ALERT_WINDOW
                ):
                    alert["successful_login_timestamp"] = event.timestamp_text
                    break

            alerts.append(alert)
            start = end

    return json.dumps(alerts, indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")