"""Hawa's step 7: run the AI on every passage in quality/en and quality/sw.

    python scripts/quality_check.py

Writes quality/results.md. A person must still read every answer: the script only
points out numbers that went missing.
"""
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.services.ai_service import AIError, assist_text  # noqa: E402

PAUSE_SECONDS = 7  # stay under free-tier rate limits


def main():
    load_dotenv(ROOT / ".env")
    lines = ["# AI quality check", "",
             "Mark each PASS or FAIL. A changed number, name, warning or \"not\" is a FAIL.", ""]
    for language in ("en", "sw"):
        files = sorted((ROOT / "quality" / language).glob("*.txt"))
        print(f"{language}: {len(files)} passages (the guide asks for 10)")
        for path in files:
            text = path.read_text(encoding="utf-8").strip()
            lines += [f"## {language}/{path.name}", "", "**Original:** " + text, ""]
            try:
                reply = assist_text(text, "simplify", language=language)
                if reply.get("mock"):
                    sys.exit("Set AI_PROVIDER=gemini and AI_API_KEY in .env first.")
                missing = sorted(set(re.findall(r"\d+", text)) - set(re.findall(r"\d+", reply["result"])))
                lines += ["**Simplified:** " + reply["result"], ""]
                if missing:
                    lines += ["**CHECK, numbers not found:** " + ", ".join(missing), ""]
                lines += ["Verdict: ____   Notes: ____", ""]
                print("  done", path.name)
            except AIError as exc:
                lines += [f"**Not run:** {exc.key}", ""]
                print("  failed", path.name, exc.key)
            time.sleep(PAUSE_SECONDS)
    (ROOT / "quality" / "results.md").write_text("\n".join(lines), encoding="utf-8")
    print("Wrote quality/results.md")


if __name__ == "__main__":
    main()
