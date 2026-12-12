#######################################
# SPDX-License-Identifier: Apache-2.0
# Copyright (C) 2026 Nexthop AI
# Copyright (C) 2024 SONiC Project
# Author: Nexthop AI
# Author: SONiC Project
# License file: sonic-redfish/LICENSE
#######################################

"""FirmwareInventory when a version source is unavailable.

sonic-dbus-bridge reads the switch version from STATE_DB
BMC_FW_INVENTORY|SONIC_OS and the BMC version from
/etc/sonic/sonic_version.yml, once, when it starts. When a source is missing
the member must stay in the collection and report the placeholder "N/A"; it
must not show a stale or invented version.

Written in Python and not as a JSON case because the sources have to be
removed and the bridge restarted before the GET, then put back for the cases
that follow.
"""

import os

import pytest

from data.redis_seed import SONIC_VERSION_FILE, seed, seed_sonic_version
from framework import restart_bridge

FW_INVENTORY = "/redfish/v1/UpdateService/FirmwareInventory"
SWITCH_KEY = "BMC_FW_INVENTORY|SONIC_OS"
VERSION_UNAVAILABLE = "N/A"


@pytest.fixture
def bridge_without_version_sources(state_db):
    """Restart the bridge with neither version source present."""
    state_db.delete(SWITCH_KEY)
    if os.path.exists(SONIC_VERSION_FILE):
        os.remove(SONIC_VERSION_FILE)
    try:
        restart_bridge.stop_bridge()
        restart_bridge.start_bridge()
        yield
    finally:
        seed()
        seed_sonic_version()
        restart_bridge.stop_bridge()
        restart_bridge.start_bridge()


def test_unavailable_versions_report_placeholder(redfish, bridge_without_version_sources):
    collection = redfish.get(FW_INVENTORY)
    assert collection.status_code == 200
    members = [m["@odata.id"] for m in collection.json()["Members"]]

    for component in ("switch", "bmc"):
        uri = f"{FW_INVENTORY}/{component}"
        assert uri in members, f"{component} left the collection: {members}"

        resp = redfish.get(uri)
        assert resp.status_code == 200, f"{uri}: HTTP {resp.status_code}"
        assert resp.json().get("Version") == VERSION_UNAVAILABLE, (
            f"{uri}: Version {resp.json().get('Version')!r}")


def test_versions_return_after_sources_are_restored(redfish):
    """The fixture above leaves the service reporting real versions again."""
    for component in ("switch", "bmc"):
        resp = redfish.get(f"{FW_INVENTORY}/{component}")
        assert resp.status_code == 200
        assert resp.json().get("Version") not in (None, "", VERSION_UNAVAILABLE)
