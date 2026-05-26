"""Voice package init.

On Windows we register the NVIDIA cuBLAS / cuDNN DLL directories before
faster-whisper is imported, so CTranslate2 can find them without requiring
a system-wide CUDA Toolkit install.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path


def _register_nvidia_dlls() -> None:
    if sys.platform != "win32":
        return
    for pkg in ("nvidia.cublas", "nvidia.cudnn"):
        try:
            spec = importlib.util.find_spec(pkg)
        except (ImportError, ValueError):
            continue
        if not spec or not spec.submodule_search_locations:
            continue
        for loc in spec.submodule_search_locations:
            bin_dir = Path(loc) / "bin"
            if bin_dir.exists():
                os.add_dll_directory(str(bin_dir))


_register_nvidia_dlls()
