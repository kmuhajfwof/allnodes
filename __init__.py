"""
OFM FACTORY - Unified loader for all node packs in this folder.
Does NOT modify any original files. Just aggregates NODE_CLASS_MAPPINGS
from each sub-pack with an OFM_FACTORY_ prefix.
"""

import os
import sys
import importlib
import importlib.util
import logging

log = logging.getLogger("OFM_FACTORY")

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# All sub-pack folder names (as they are on disk)
_SUBPACKS = [
    "ComfyUI-Dynamic-Lora-Scheduler",
    "comfyui-segment-anything-2",
    "comfyui-teskors-utils-main",
    "ComfyUI-WanAnimatePreprocess",
    "ComfyUI-WanVideoWrapper",
    "ComfyUI-ZMG-Nodes",
    "comfyui-kjnodes",
    "comfyui-videohelpersuite",
]

_loaded_count = 0

for _sp in _SUBPACKS:
    _sp_dir = os.path.join(_BASE_DIR, _sp)
    _sp_init = os.path.join(_sp_dir, "__init__.py")
    if not os.path.isfile(_sp_init):
        log.warning(f"OFM FACTORY: Skipping {_sp} (no __init__.py)")
        continue
    try:
        # Create a unique module name that won't clash
        _mod_name = f"ofm_factory_sub.{_sp.replace('-', '_').replace(' ', '_')}"

        # Ensure the sub-pack dir is on sys.path so its internal
        # relative imports work (e.g. from .nodes import ...)
        if _sp_dir not in sys.path:
            sys.path.insert(0, _sp_dir)

        _spec = importlib.util.spec_from_file_location(_mod_name, _sp_init, submodule_search_locations=[_sp_dir])
        _mod = importlib.util.module_from_spec(_spec)
        sys.modules[_mod_name] = _mod
        _spec.loader.exec_module(_mod)

        _cm = getattr(_mod, "NODE_CLASS_MAPPINGS", {})
        _dm = getattr(_mod, "NODE_DISPLAY_NAME_MAPPINGS", {})

        for _k, _cls in _cm.items():
            _nk = f"OFM_FACTORY_{_k}"
            NODE_CLASS_MAPPINGS[_nk] = _cls
            NODE_DISPLAY_NAME_MAPPINGS[_nk] = f"OFM FACTORY {_dm.get(_k, _k)}"
            _loaded_count += 1

    except Exception as e:
        log.warning(f"OFM FACTORY: Failed to load {_sp}: {e}")
        import traceback

        traceback.print_exc()

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]

print(f"\033[94mOFM FACTORY: \033[92m{_loaded_count} nodes loaded\033[0m")
