#!/usr/bin/env python3
#######################################
# SPDX-License-Identifier: Apache-2.0
# Copyright (C) 2026 Nexthop AI
# Copyright (C) 2024 SONiC Project
# Author: Nexthop AI
# Author: SONiC Project
# Author: Chinmoy Dey <chinmoy@nexthop.ai>
# License file: sonic-redfish/LICENSE
#######################################

"""Seed Redis with deterministic test data for Redfish integration tests.

Populates CONFIG_DB (db 4) and STATE_DB (db 6) with known values so that
tests can assert against predictable Redfish responses.
"""

import os
import redis
import sys


# ---------------------------------------------------------------------------
# Test constants -- tests/redfish-api/framework/conftest.py imports these for assertions
# ---------------------------------------------------------------------------

DEVICE_METADATA = {
    "platform": "arm64-test-platform-r0",
    "hwsku": "TEST-HWSKU-001",
    "hostname": "sonic-test-switch",
    "mac": "00:11:22:33:44:55",
    "type": "StandAlone",
    "manufacturer": "TestManufacturer",
    "serial_number": "TST-SN-000001",
    "part_number": "TST-PN-000001",
    "model": "TestModel-1000",
}

# Trusted client identity. The tests authenticate as AUTH in conftest.py, and
# sonic-dbus-bridge refuses every identity when no trusted list is configured,
# so the list must name it. Seeded before the bridge starts, which reads it once.
REDFISH_CERTS = {
    "client_crt_cname": "bmcweb",
}

FIRMWARE = {
    "SONIC_OS": {"version": "20240101.100"},
    "BIOS": {"version": "1.0.0-test"},
}

# The BMC's own version does not come from Redis: sonic-dbus-bridge reads
# build_version from the BMC's sonic_version.yml. It differs from
# FIRMWARE.SONIC_OS so a switch/bmc mix-up cannot pass.
SONIC_VERSION_FILE = "/etc/sonic/sonic_version.yml"
BMC_VERSION = {"build_version": "20240202.200"}

CHASSIS_STATE = {"power_state": "on"}

# HOST_STATE|switch-host as bmcctld publishes it once it has read the
# Switch-Host module, so the suite starts from a settled On. Cases that need
# the window before bmcctld publishes delete the row and restart the bridge
# (framework/restart_bridge.py --without-host-state).
HOST_STATE = {
    "device_power_state": "POWERED_ON",
    "device_status": "ONLINE",
    "last_change_timestamp": "2026-01-01 00:00:00",
}

# LIQUID_COOLING_INFO|<name> mirrors what thermalctld writes.
LEAK_SENSORS = {
    "leak_sensor_1": {
        "name": "leak_sensor_1",
        "leaking": "No",
        "leak_status": "No",
        "leak_sensor_status": "Good",
        "type": "rope",
        "location": "chassis_front",
        "leak_severity": "None",
    },
}


def seed(host: str = "localhost", port: int = 6379) -> None:
    config_db = redis.StrictRedis(host=host, port=port, db=4,
                                  decode_responses=True)
    state_db = redis.StrictRedis(host=host, port=port, db=6,
                                 decode_responses=True)

    # -- CONFIG_DB (4) -------------------------------------------------------
    config_db.flushdb()
    config_db.hset("DEVICE_METADATA|localhost", mapping=DEVICE_METADATA)
    config_db.hset("REDFISH|certs", mapping=REDFISH_CERTS)

    # -- STATE_DB (6) --------------------------------------------------------
    state_db.flushdb()
    state_db.hset("CHASSIS_STATE|chassis0", mapping=CHASSIS_STATE)
    state_db.hset("HOST_STATE|switch-host", mapping=HOST_STATE)
    for name, fields in FIRMWARE.items():
        state_db.hset(f"BMC_FW_INVENTORY|{name}", mapping=fields)
    for name, fields in LEAK_SENSORS.items():
        state_db.hset(f"LIQUID_COOLING_INFO|{name}", mapping=fields)

    print("redis: test data seeded (CONFIG_DB=4, STATE_DB=6)")


def seed_sonic_version(path: str = SONIC_VERSION_FILE) -> None:
    """Write the BMC's sonic_version.yml with the quoting SONiC images use."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write("---\n")
        for key, value in BMC_VERSION.items():
            f.write(f"{key}: '{value}'\n")
    print(f"sonic_version: {path} written")


if __name__ == "__main__":
    host = sys.argv[1] if len(sys.argv) > 1 else "localhost"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 6379
    seed(host, port)
    seed_sonic_version()
