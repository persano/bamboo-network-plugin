"""Self-check for get_bundled_plugin_path() arch selection. Run: python tools/test_bundled_path.py"""

import os
import sys
import tempfile
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# The module imports `orca` at top level and subclasses its capability bases;
# outside OrcaSlicer a stub with those three names is enough to import it.
orca_stub = types.ModuleType("orca")
orca_stub.pages = types.SimpleNamespace(PagesPluginCapabilityBase=type("PagesPluginCapabilityBase", (), {}))
orca_stub.script = types.SimpleNamespace(ScriptPluginCapabilityBase=type("ScriptPluginCapabilityBase", (), {}))
orca_stub.base = type("base", (), {})
orca_stub.plugin = lambda obj: obj
sys.modules.setdefault("orca", orca_stub)

import open_bambu_networking as mod

prefix, suffix = mod.get_lib_prefix_suffix()
lib_name = prefix + suffix
native_dir = mod.get_platform_bin_dir()


def fake_package(root):
    mod.__file__ = os.path.join(root, "open_bambu_networking.py")
    return root


def touch(path):
    with open(path, "wb"):
        pass


# Wheel built for this machine's arch -> that path is used as-is.
with tempfile.TemporaryDirectory() as root:
    native = os.path.join(fake_package(root), "bin", native_dir)
    os.makedirs(native)
    touch(os.path.join(native, lib_name))
    assert mod.get_bundled_plugin_path() == os.path.join(native, lib_name)

# Issue #56: OrcaSlicer asks the hub for its compile-time build arch, so
# Windows on ARM receives the x64 wheel while platform.machine() reports the
# native CPU and bin/win_arm64 is the missing preferred path -> the shipped
# build wins.
with tempfile.TemporaryDirectory() as root:
    shipped = os.path.join(fake_package(root), "bin", native_dir)
    os.makedirs(shipped)
    touch(os.path.join(shipped, lib_name))
    other_dir = "win_arm64" if native_dir != "win_arm64" else "win_x64"
    real_platform_bin_dir = mod.get_platform_bin_dir
    mod.get_platform_bin_dir = lambda: other_dir
    try:
        assert mod.get_bundled_plugin_path() == os.path.join(shipped, lib_name)
    finally:
        mod.get_platform_bin_dir = real_platform_bin_dir

# No bin/ at all -> the preferred path comes back, so the install error keeps
# naming the directory it looked in.
with tempfile.TemporaryDirectory() as root:
    preferred = os.path.join(fake_package(root), "bin", native_dir, lib_name)
    assert mod.get_bundled_plugin_path() == preferred
    assert not os.path.exists(preferred)

print("test_bundled_path: PASS")
