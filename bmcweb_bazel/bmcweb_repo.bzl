"""Repository rule to prepare patched upstream bmcweb with SONiC OEM & rmc-events overlays."""

def _bmcweb_prepared_impl(ctx):
    ctx.download_and_extract(
        url = ctx.attr.url,
        sha256 = ctx.attr.sha256,
        stripPrefix = ctx.attr.strip_prefix,
    )

    # Copy SONiC OEM extension headers & schemas (mirrors Makefile copy-oem-extension)
    for dst, src_label in ctx.attr.overlays.items():
        src_path = ctx.path(src_label)
        ctx.file(dst, ctx.read(src_path), executable = False)

    # Link DMTF leak-detection schemas into json-schema-installed (mirrors Makefile copy-rmc-events)
    for schema in [
        "LeakDetection.v1_1_0.json",
        "LeakDetector.v1_5_0.json",
        "LeakDetectorCollection.json",
    ]:
        ctx.symlink(
            "redfish-core/schema/dmtf/json-schema/" + schema,
            "redfish-core/schema/dmtf/json-schema-installed/" + schema,
        )

    # Apply ordered SONiC patches (0001..0010)
    for patch_label in ctx.attr.patches:
        ctx.patch(patch_label, strip = 1)

    # Inject bmcweb_config.h and BUILD.bazel
    ctx.file("bmcweb_config.h", ctx.read(ctx.path(ctx.attr.config_h)), executable = False)
    ctx.file("BUILD.bazel", ctx.read(ctx.path(ctx.attr.build_file)), executable = False)

bmcweb_prepared = repository_rule(
    implementation = _bmcweb_prepared_impl,
    attrs = {
        "url": attr.string(mandatory = True),
        "sha256": attr.string(mandatory = True),
        "strip_prefix": attr.string(mandatory = True),
        "overlays": attr.string_keyed_label_dict(allow_files = True, mandatory = True),
        "patches": attr.label_list(allow_files = True, mandatory = True),
        "config_h": attr.label(allow_single_file = True, mandatory = True),
        "build_file": attr.label(allow_single_file = True, mandatory = True),
    },
)
