///////////////////////////////////////
// SPDX-License-Identifier: Apache-2.0
// Copyright (C) 2026 Nexthop AI
// Copyright (C) 2026 SONiC Project
// Author: Nexthop AI
// Author: SONiC Project
// Author: Chinmoy Dey <chinmoy@nexthop.ai>
// License file: sonic-redfish/LICENSE
///////////////////////////////////////
//
// Header-only description of where a BMC finds the Switch-Host serial number
// in STATE_DB: pmon's chassis_db_init writes it to CHASSIS_INFO|chassis 1 as
// switch_host_serial. No external dependencies so it can be unit tested
// standalone.

#pragma once

#include <algorithm>
#include <array>
#include <cctype>
#include <optional>
#include <string>
#include <string_view>

namespace sonic::dbus_bridge::switch_host
{

// STATE_DB row and field written by chassis_db_init
inline constexpr std::string_view KEY_CHASSIS_INFO = "CHASSIS_INFO|chassis 1";
inline constexpr std::string_view FIELD_SWITCH_HOST_SERIAL = "switch_host_serial";

/**
 * @brief Turn the raw switch_host_serial value into a usable serial number
 *
 * chassis_db_init writes "N/A" on a device that is not a BMC, and a platform
 * module may return a placeholder when it cannot read the EEPROM. Those, and
 * an empty value, are not serial numbers.
 *
 * @param raw Field value as read from STATE_DB
 * @return The serial with surrounding white space removed, or nullopt when
 *         the value does not carry one
 */
inline std::optional<std::string> usableSerial(std::string_view raw)
{
    auto isSpace = [](unsigned char c) { return std::isspace(c) != 0; };
    while (!raw.empty() && isSpace(static_cast<unsigned char>(raw.front())))
    {
        raw.remove_prefix(1);
    }
    while (!raw.empty() && isSpace(static_cast<unsigned char>(raw.back())))
    {
        raw.remove_suffix(1);
    }
    if (raw.empty())
    {
        return std::nullopt;
    }

    std::string upper(raw);
    std::transform(upper.begin(), upper.end(), upper.begin(),
                   [](unsigned char c) {
                       return static_cast<char>(std::toupper(c));
                   });
    static constexpr std::array<std::string_view, 3> placeholders = {
        "N/A", "NA", "NONE"};
    if (std::find(placeholders.begin(), placeholders.end(), upper) !=
        placeholders.end())
    {
        return std::nullopt;
    }

    return std::string(raw);
}

} // namespace sonic::dbus_bridge::switch_host
