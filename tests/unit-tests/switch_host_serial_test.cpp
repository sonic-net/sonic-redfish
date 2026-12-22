///////////////////////////////////////
// SPDX-License-Identifier: Apache-2.0
// Copyright (C) 2026 Nexthop AI
// Copyright (C) 2026 SONiC Project
// Author: Nexthop AI
// Author: SONiC Project
// Author: Chinmoy Dey <chinmoy@nexthop.ai>
// License file: sonic-redfish/LICENSE
///////////////////////////////////////

#include <gtest/gtest.h>
#include "switch_host_serial.hpp"

namespace sonic::dbus_bridge::test {

using switch_host::usableSerial;

// The row and field are a contract with pmon's chassis_db_init
TEST(SwitchHostSerial, StateDbLocation)
{
    EXPECT_EQ(switch_host::KEY_CHASSIS_INFO, "CHASSIS_INFO|chassis 1");
    EXPECT_EQ(switch_host::FIELD_SWITCH_HOST_SERIAL, "switch_host_serial");
}

TEST(SwitchHostSerial, RealSerialIsKept)
{
    EXPECT_EQ(usableSerial("ABC1234567"), "ABC1234567");
    // A serial that merely contains a placeholder is still a serial
    EXPECT_EQ(usableSerial("NA12345"), "NA12345");
    EXPECT_EQ(usableSerial("SN-N/A-01"), "SN-N/A-01");
}

TEST(SwitchHostSerial, SurroundingWhiteSpaceIsRemoved)
{
    EXPECT_EQ(usableSerial("  ABC1234567\n"), "ABC1234567");
    EXPECT_EQ(usableSerial("ABC 123"), "ABC 123");
}

// chassis_db_init writes "N/A" on a device that is not a BMC
TEST(SwitchHostSerial, PlaceholdersAreNotSerials)
{
    EXPECT_EQ(usableSerial("N/A"), std::nullopt);
    EXPECT_EQ(usableSerial("n/a"), std::nullopt);
    EXPECT_EQ(usableSerial("NA"), std::nullopt);
    EXPECT_EQ(usableSerial("None"), std::nullopt);
    EXPECT_EQ(usableSerial(" N/A "), std::nullopt);
}

TEST(SwitchHostSerial, EmptyIsNotASerial)
{
    EXPECT_EQ(usableSerial(""), std::nullopt);
    EXPECT_EQ(usableSerial("   "), std::nullopt);
}

} // namespace sonic::dbus_bridge::test
