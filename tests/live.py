"""Opt-in smoke test using only fictional examples in a temporary library."""

import os
import tempfile
from pathlib import Path

from folio import engine as e

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        os.environ["FOLIO_DB"] = str(Path(folder) / "test.sqlite")
        for name, body in e.DEMO.items():
            e.add(name, body.encode())
        r = e.ask(
            "O której godzinie powiadomić koordynatora, jeśli brakuje potwierdzenia FX?",
            True,
        )
        print(r)
        if (
            not r["answer"]
            or "15:30" not in r["answer"]
            or not any("15:30" in s["body"] for s in r["sources"])
        ):
            raise SystemExit("Check model output and evidence.")
        print("Live retrieval and generation OK")
