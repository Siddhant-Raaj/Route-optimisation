from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

SOURCE_FILE = Path(__file__).with_name(
    "btp_2_(route_optimization_for_seamless_delivery_operations).py"
)

spec = importlib.util.spec_from_file_location("route_optimizer", SOURCE_FILE)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Could not load app from {SOURCE_FILE}")

module = importlib.util.module_from_spec(spec)

# Required for dataclasses to work correctly
sys.modules[spec.name] = module

spec.loader.exec_module(module)

app = module.app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
