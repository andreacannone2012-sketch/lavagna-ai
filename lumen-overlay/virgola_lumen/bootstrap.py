"""Start Lumen Learn with Virgola's Italian/English localization overlay."""
from __future__ import annotations

import os
import sys

LUMEN_ROOT = os.getenv("LUMEN_ROOT", "/app/lumen")
if LUMEN_ROOT not in sys.path:
    sys.path.insert(0, LUMEN_ROOT)

from virgola_lumen.locale import install

install()

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "server.app:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        reload=False,
    )
