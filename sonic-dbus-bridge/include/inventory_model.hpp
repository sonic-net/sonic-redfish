///////////////////////////////////////
// SPDX-License-Identifier: Apache-2.0
// Copyright (C) 2026 Nexthop AI
// Copyright (C) 2024 SONiC Project
// Author: Nexthop AI
// Author: SONiC Project
// License file: sonic-redfish/LICENSE
///////////////////////////////////////

#pragma once

#include "types.hpp"
#include <optional>

namespace sonic::dbus_bridge
{

/**
 * @brief Inventory model builder and normalizer
 * 
 * Merges data from multiple sources with a per-field precedence that prefers
 * CONFIG_DB (Redis). The base MAC address comes from CONFIG_DB only.
 */
class InventoryModelBuilder
{
  public:
    /**
     * @brief Build inventory model from all sources
     * 
     * @param fruInfo FRU EEPROM data (optional)
     * @param deviceMetadata CONFIG_DB metadata (optional)
     * @param platformDesc platform.json description (optional)
     * @param chassisState STATE_DB chassis state (optional)
     * @param switchHostSerial Switch-Host serial number a BMC finds in
     *        STATE_DB CHASSIS_INFO|chassis 1 (optional)
     * @return Complete InventoryModel
     */
    static InventoryModel build(
        const std::optional<FruInfo>& fruInfo,
        const std::optional<DeviceMetadata>& deviceMetadata,
        const std::optional<PlatformDescription>& platformDesc,
        const std::optional<ChassisState>& chassisState,
        const std::optional<std::string>& switchHostSerial = std::nullopt);

  private:
    /**
     * @brief Build chassis info with fallback priority
     */
    static ChassisInfo buildChassisInfo(
        const std::optional<FruInfo>& fruInfo,
        const std::optional<DeviceMetadata>& deviceMetadata,
        const std::optional<PlatformDescription>& platformDesc);

    /**
     * @brief Build system info with fallback priority
     */
    static SystemInfo buildSystemInfo(
        const std::optional<FruInfo>& fruInfo,
        const std::optional<DeviceMetadata>& deviceMetadata,
        const std::optional<std::string>& switchHostSerial);

    /**
     * @brief Build PSU list from platform.json
     */
    static std::vector<PsuInfo> buildPsuList(
        const std::optional<PlatformDescription>& platformDesc);

    /**
     * @brief Build fan list from platform.json
     */
    static std::vector<FanInfo> buildFanList(
        const std::optional<PlatformDescription>& platformDesc);

};

/**
 * @brief Compare two inventory models for changes
 * 
 * @param oldModel Previous model
 * @param newModel New model
 * @return true if models differ
 */
bool hasChanged(const InventoryModel& oldModel, const InventoryModel& newModel);

} // namespace sonic::dbus_bridge

