# Bazel build for sonic-redfish (Linux AMD64 Trixie)

`sonic-redfish` provides native Bazel 8.5.1 targets for both `sonic-dbus-bridge`
(including `bmcweb-activate`) and patched `bmcweb` (upstream `6926d430` plus all
10 SONiC patches, `oem-extension/`, `rmc-events/`, and DMTF/OEM JSON schemas):

- `//:sonic-dbus-bridge` and `//:bmcweb-activate`: native C++23 PIE executables.
- `//:sonic_dbus_bridge_runtime` / `//:sonic_dbus_bridge_debug_symbols` /
  `//:sonic_dbus_bridge_runtime_packages`: stripped runtime TAR, paired `.build-id`
  debug symbols TAR, and Debian runtime package metadata.
- `//:bmcweb`, `//:bmcweb_bin_runtime`, `//:bmcweb_www_payload`,
  `//:bmcweb_debug_symbols`, `//:bmcweb_runtime_packages`: patched `bmcweb` ELF,
  stripped runtime TAR (binary, PAM, systemd units), static web/Redfish schema TAR,
  paired debug symbols TAR, and Debian runtime package metadata.
- `//tests/unit-tests:all`: native C++ GoogleTest unit test suite
  (`field_mapping_test`, `host_state_mapping_test`, `inventory_model_test`,
  `leak_sensor_sync_test`).

Legacy Make / Debian packaging (`Makefile`, `sonic-dbus-bridge/debian/*`,
`patches/*`) is preserved unchanged. `MODULE.bazel.lock` is generated at build
time and git-ignored.

## Commands

```bash
bazel build //:sonic-dbus-bridge //:bmcweb-activate \
  //:sonic_dbus_bridge_runtime //:sonic_dbus_bridge_debug_symbols \
  //:sonic_dbus_bridge_runtime_packages \
  //:bmcweb //:bmcweb_bin_runtime //:bmcweb_www_payload \
  //:bmcweb_debug_symbols //:bmcweb_runtime_packages \
  //:inotifywait_runtime //:inotifywait_debug_symbols

bazel test --nocache_test_results //tests/unit-tests:all
```
