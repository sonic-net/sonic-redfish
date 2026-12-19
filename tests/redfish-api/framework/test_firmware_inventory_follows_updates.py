#######################################
# SPDX-License-Identifier: Apache-2.0
# Copyright (C) 2026 Nexthop AI
# Copyright (C) 2024 SONiC Project
# Author: Nexthop AI
# Author: SONiC Project
# License file: sonic-redfish/LICENSE
#######################################

"""FirmwareInventory follows BMC_FW_INVENTORY while the bridge runs.

The Switch-Host publishes its NOS and BIOS versions to STATE_DB
BMC_FW_INVENTORY|SONIC_OS and |BIOS after it has booted, which can be long
after sonic-dbus-bridge started. The switch and bios members must pick up a
row that is written or changed later, with no bridge restart.

Written in Python and not as a JSON case because the bridge has to start
without the row, and the GET has to be repeated until the change is served.
"""

import time

import pytest

from data.redis_seed import FIRMWARE
from framework import restart_bridge

FW_INVENTORY = "/redfish/v1/UpdateService/FirmwareInventory"
VERSION_UNAVAILABLE = "N/A"
FOLLOW_TIMEOUT = 10


def _wait_for_version(redfish, component, expected):
    uri = f"{FW_INVENTORY}/{component}"
    deadline = time.monotonic() + FOLLOW_TIMEOUT
    while True:
        resp = redfish.get(uri)
        assert resp.status_code == 200, f"{uri}: HTTP {resp.status_code}"
        version = resp.json().get("Version")
        if version == expected:
            return
        assert time.monotonic() < deadline, (
            f"{uri}: Version {version!r}, expected {expected!r} within {FOLLOW_TIMEOUT}s")
        time.sleep(0.5)


@pytest.mark.parametrize("component, row", [("switch", "SONIC_OS"), ("bios", "BIOS")])
def test_version_follows_state_db(redfish, state_db, component, row):
    key = f"BMC_FW_INVENTORY|{row}"
    seeded = FIRMWARE[row]["version"]

    # The bridge starts before the Switch-Host has published.
    state_db.delete(key)
    restart_bridge.stop_bridge()
    restart_bridge.start_bridge()
    _wait_for_version(redfish, component, VERSION_UNAVAILABLE)

    # The Switch-Host publishes its version.
    state_db.hset(key, "version", seeded)
    _wait_for_version(redfish, component, seeded)

    # The Switch-Host comes back with another version, then the first again.
    state_db.hset(key, "version", seeded + "-updated")
    _wait_for_version(redfish, component, seeded + "-updated")
    state_db.hset(key, "version", seeded)
    _wait_for_version(redfish, component, seeded)
