#pragma once

#include <cstdint>
#include <string_view>

// clang-format off
// NOLINTBEGIN(readability-identifier-naming)

// String options
constexpr std::string_view BMCWEB_DNS_RESOLVER = "systemd-dbus";
constexpr std::string_view BMCWEB_MUTUAL_TLS_COMMON_NAME_PARSING_DEFAULT = "CommonName";
constexpr std::string_view BMCWEB_REDFISH_MANAGER_URI_NAME = "bmc";
constexpr std::string_view BMCWEB_REDFISH_SYSTEM_URI_NAME = "system";
constexpr std::string_view BMCWEB_REDFISH_EVENTLOG_LOCATION = "systems";
constexpr std::string_view BMCWEB_LOGGING_LEVEL = "error";

// Integer options
constexpr const uint64_t BMCWEB_HTTP_BODY_LIMIT = 30;
constexpr const uint64_t BMCWEB_WATCHDOG_TIMEOUT_SECONDS = 120;

// Feature options
constexpr const bool BMCWEB_BASIC_AUTH = true;
constexpr const bool BMCWEB_COOKIE_AUTH = true;
constexpr const bool BMCWEB_EXPERIMENTAL_BMCWEB_USER = false;
constexpr const bool BMCWEB_EXPERIMENTAL_REDFISH_DBUS_LOG_SUBSCRIPTION = false;
constexpr const bool BMCWEB_EXPERIMENTAL_REDFISH_MULTI_COMPUTER_SYSTEM = false;
constexpr const bool BMCWEB_GOOGLE_API = false;
constexpr const bool BMCWEB_HOST_SERIAL_SOCKET = true;
constexpr const bool BMCWEB_HTTP_ZSTD = true;
constexpr const bool BMCWEB_HTTP2 = true;
constexpr const bool BMCWEB_HYPERVISOR_COMPUTER_SYSTEM = false;
constexpr const bool BMCWEB_IBM_MANAGEMENT_CONSOLE = false;
constexpr const bool BMCWEB_INSECURE_DISABLE_AUTH = false;
constexpr const bool BMCWEB_INSECURE_DISABLE_CSRF = false;
constexpr const bool BMCWEB_INSECURE_DISABLE_SSL = false;
constexpr const bool BMCWEB_INSECURE_ENABLE_REDFISH_QUERY = false;
constexpr const bool BMCWEB_INSECURE_IGNORE_CONTENT_TYPE = false;
constexpr const bool BMCWEB_INSECURE_PUSH_STYLE_NOTIFICATION = false;
constexpr const bool BMCWEB_KVM = true;
constexpr const bool BMCWEB_MUTUAL_TLS_AUTH = true;
constexpr const bool BMCWEB_REDFISH = true;
constexpr const bool BMCWEB_REDFISH_AGGREGATION = false;
constexpr const bool BMCWEB_REDFISH_ALLOW_DEPRECATED_INDICATORLED = false;
constexpr const bool BMCWEB_REDFISH_ALLOW_DEPRECATED_POWER_THERMAL = false;
constexpr const bool BMCWEB_REDFISH_ALLOW_SIMPLE_UPDATE = false;
constexpr const bool BMCWEB_REDFISH_BMC_JOURNAL = true;
constexpr const bool BMCWEB_REDFISH_CPU_LOG = false;
constexpr const bool BMCWEB_REDFISH_DBUS_LOG = false;
constexpr const bool BMCWEB_REDFISH_DUMP_LOG = true;
constexpr const bool BMCWEB_REDFISH_HOST_LOGGER = true;
constexpr const bool BMCWEB_REDFISH_NEW_POWERSUBSYSTEM_THERMALSUBSYSTEM = true;
constexpr const bool BMCWEB_REDFISH_OEM_MANAGER_FAN_DATA = true;
constexpr const bool BMCWEB_REDFISH_PROVISIONING_FEATURE = false;
constexpr const bool BMCWEB_REDFISH_UPDATESERVICE_USE_DBUS = true;
constexpr const bool BMCWEB_REDFISH_USE_HARDCODED_SYSTEM_LOCATION_INDICATOR = true;
constexpr const bool BMCWEB_REST = false;
constexpr const bool BMCWEB_SESSION_AUTH = true;
constexpr const bool BMCWEB_STATIC_HOSTING = true;
constexpr const bool BMCWEB_TESTS = true;
constexpr const bool BMCWEB_VM_WEBSOCKET = true;
constexpr const bool BMCWEB_XTOKEN_AUTH = true;
constexpr const bool BMCWEB_VM_NBDPROXY = false;

// NOLINTEND(readability-identifier-naming)
// clang-format on
