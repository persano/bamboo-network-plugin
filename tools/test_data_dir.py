"""Self-check for get_data_dir path resolution. Run: python tools/test_data_dir.py"""

import os
import sys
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


def p(*parts):
    return os.path.join(*parts)


# Package under <data_dir>/orca_plugins (hub wheel layout) -> that data_dir.
# get_data_dir abspaths __file__ first, so the expectation does too.
mod.__file__ = p("build", "data_dir", "orca_plugins", "_subscribed", "user",
                 "uuid", "__whl_extracted__", "open_bambu_networking",
                 "open_bambu_networking", "__init__.py")
assert mod.get_data_dir() == os.path.abspath(p("build", "data_dir")), mod.get_data_dir()

# Manual install directly under orca_plugins.
mod.__file__ = p("appdata", "OrcaSlicer", "orca_plugins", "open_bambu_networking",
                 "open_bambu_networking.py")
assert mod.get_data_dir() == os.path.abspath(p("appdata", "OrcaSlicer")), mod.get_data_dir()
assert mod.get_primary_plugin_dir() == os.path.abspath(p("appdata", "OrcaSlicer", "plugins"))

# No orca_plugins ancestor (dev run from a repo checkout) -> instance default.
mod.__file__ = p("repo", "checkout", "open_bambu_networking.py")
expected = p(os.environ.get("APPDATA", ""), "OrcaSlicer") if sys.platform.startswith("win") else None
if expected is not None:
    assert mod.get_data_dir() == expected, mod.get_data_dir()
    assert mod.get_primary_plugin_dir() == p(expected, "plugins")
assert mod._data_dir_from(p("repo", "checkout")) == ""

# Walk terminates at a filesystem root instead of looping.
assert mod._data_dir_from(os.sep) == ""

print("test_data_dir: OK")
