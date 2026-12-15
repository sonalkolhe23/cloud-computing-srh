"""The logic of the pipeline, as plain Python functions."""

import json
from datetime import datetime

REQUIRED = ("event_id", "shipment_id", "event_type", "location")

OCEAN = ["BOOKED", "GATE_IN", "LOADED", "DEPARTED", "ARRIVED", "DISCHARGED", "GATE_OUT"]
AIR = ["BOOKED", "RECEIVED", "DEPARTED", "ARRIVED", "DELIVERED"]
KNOWN_EVENT_TYPES = set(OCEAN) | set(AIR) | {"DELAYED"}


def parse_event(raw):
    """Return a normalized valid event dictionary, or None."""
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", errors="replace")

    try:
        event = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return None

    if not isinstance(event, dict):
        return None

    if any(
        not isinstance(event.get(field), str) or not event[field].strip()
        for field in REQUIRED
    ):
        return None

    # Normalize schema v2 to the existing v1 field names.
    event["event_time"] = event.get("event_time") or event.get("occurred_at")
    event["carrier"] = event.get("carrier") or event.get("carrier_code")

    if not isinstance(event["event_time"], str) or not event["event_time"].strip():
        return None

    if event["event_type"] not in KNOWN_EVENT_TYPES:
        return None

    return event


def event_timestamp(event):
    """Return the event occurrence time as Unix seconds."""
    return datetime.fromisoformat(event["event_time"]).timestamp()


def dedupe_key(event):
    """Return the unique ID shared by duplicate copies of an event."""
    return event["event_id"]


def to_live_row(event):
    """One row of the live_events table."""
    return {
        "event_id": event["event_id"],
        "shipment_id": event["shipment_id"],
        "shipper_id": event.get("shipper_id"),
        "mode": event.get("mode"),
        "event_type": event["event_type"],
        "event_time": event["event_time"],
        "location": event["location"],
        "carrier": event.get("carrier"),
        "origin": event.get("origin"),
        "destination": event.get("destination"),
        "trade_lane": event.get("trade_lane"),
        "delay_hours": event.get("delay_hours"),
    }


def departure_row(port, count, window_start, window_end):
    """One row of the departures_by_port table."""
    return {
        "window_start": window_start,
        "window_end": window_end,
        "port": port,
        "departures": count,
    }
