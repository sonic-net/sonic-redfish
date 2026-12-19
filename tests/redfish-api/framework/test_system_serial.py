#######################################
# SPDX-License-Identifier: Apache-2.0
# Copyright (C) 2026 Nexthop AI
# Copyright (C) 2026 SONiC Project
# Author: Nexthop AI
# Author: SONiC Project
# Author: Chinmoy Dey <chinmoy@nexthop.ai>
# License file: sonic-redfish/LICENSE
#######################################

"""Systems/system reports the Switch-Host serial a BMC finds in STATE_DB.

On a BMC, pmon's chassis_db_init writes the Switch-Host serial to
CHASSIS_INFO|chassis 1 as switch_host_serial. The ComputerSystem resource is
the Switch-Host, so its SerialNumber is that value, ahead of the FRU EEPROM and
CONFIG_DB DEVICE_METADATA, which describe the BMC (sonic-net/sonic-redfish#43).

chassis_db_init runs once and nothing orders it before the bridge, so the
value must also be picked up when it is written after the bridge has started.

These are written in Python and not as JSON cases because they write to
STATE_DB, restart the bridge and wait for an asynchronous update.
"""

import time

from data.redis_seed import CHASSIS_INFO, CHASSIS_INFO_KEY, DEVICE_METADATA
from framework.restart_bridge import start_bridge, stop_bridge

SYSTEM_URI = "/redfish/v1/Systems/system"
CHASSIS_URI = "/redfish/v1/Chassis/chassis"
FIELD = "switch_host_serial"

# The bridge applies a STATE_DB write asynchronously
SETTLE_TIMEOUT_SEC = 10.0
SETTLE_POLL_SEC = 0.2
# How long to watch for a change that must not happen
QUIET_SEC = 2.0


def _serial(redfish, uri=SYSTEM_URI):
    resp = redfish.get(uri)
    assert resp.status_code == 200, f"GET {uri}: {resp.status_code} {resp.text}"
    return resp.json().get("SerialNumber")


def _wait_for_serial(redfish, expected):
    """Poll Systems/system until SerialNumber is `expected`; return the last value."""
    deadline = time.monotonic() + SETTLE_TIMEOUT_SEC
    actual = _serial(redfish)
    while actual != expected and time.monotonic() < deadline:
        time.sleep(SETTLE_POLL_SEC)
        actual = _serial(redfish)
    return actual


def test_system_serial_is_switch_host_serial(redfish):
    """The seeded Switch-Host serial wins over DEVICE_METADATA.serial_number."""
    assert CHASSIS_INFO[FIELD] != DEVICE_METADATA["serial_number"]
    assert _wait_for_serial(redfish, CHASSIS_INFO[FIELD]) == CHASSIS_INFO[FIELD]


def test_chassis_serial_is_not_switch_host_serial(redfish):
    """Chassis/chassis is the BMC's own enclosure and keeps its own source."""
    assert _wait_for_serial(redfish, CHASSIS_INFO[FIELD]) == CHASSIS_INFO[FIELD]
    assert _serial(redfish, CHASSIS_URI) == DEVICE_METADATA["serial_number"]


def test_system_serial_follows_state_db(redfish, state_db):
    """A new value written by pmon is reported without restarting the bridge."""
    assert _wait_for_serial(redfish, CHASSIS_INFO[FIELD]) == CHASSIS_INFO[FIELD]

    new_serial = "TST-SWITCH-HOST-SN-CHANGED"
    state_db.hset(CHASSIS_INFO_KEY, FIELD, new_serial)

    assert _wait_for_serial(redfish, new_serial) == new_serial


def test_placeholder_does_not_replace_serial(redfish, state_db):
    """"N/A", which chassis_db_init writes when there is no Switch-Host, is not a serial."""
    assert _wait_for_serial(redfish, CHASSIS_INFO[FIELD]) == CHASSIS_INFO[FIELD]

    state_db.hset(CHASSIS_INFO_KEY, FIELD, "N/A")

    deadline = time.monotonic() + QUIET_SEC
    while time.monotonic() < deadline:
        assert _serial(redfish) == CHASSIS_INFO[FIELD]
        time.sleep(SETTLE_POLL_SEC)


def test_system_serial_published_after_bridge_start(redfish, state_db):
    """Cold boot order: the bridge starts before pmon has run chassis_db_init.

    Without the row the bridge falls back to its other sources (here CONFIG_DB
    DEVICE_METADATA). When the row appears, the Switch-Host serial replaces
    that value while the bridge keeps running.
    """
    stop_bridge()
    state_db.delete(CHASSIS_INFO_KEY)
    start_bridge()
    try:
        deadline = time.monotonic() + QUIET_SEC
        while time.monotonic() < deadline:
            assert _serial(redfish) == DEVICE_METADATA["serial_number"]
            time.sleep(SETTLE_POLL_SEC)

        state_db.hset(CHASSIS_INFO_KEY, mapping=CHASSIS_INFO)

        assert _wait_for_serial(redfish, CHASSIS_INFO[FIELD]) == CHASSIS_INFO[FIELD]
    finally:
        # Leave the row in place for whatever runs next, even on failure
        state_db.hset(CHASSIS_INFO_KEY, mapping=CHASSIS_INFO)
