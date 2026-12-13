"""Preserve the assessment's attribution format for this AI-assisted project."""

import re
import sys
from pathlib import Path


def main() -> int:
    message = Path(sys.argv[1]).read_text(encoding="utf-8").rstrip("\r\n")
    if not re.search(r"\n\n\nCo-authored-by: [^\n<>]+ <[^\n<>]+>\Z", message):
        print(
            "Commit rejected: end the message with two empty lines followed by "
            "Co-authored-by: Codex <codex@users.noreply.github.com> "
            "(or the actual AI tool used). Use commit.cleanup=verbatim.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
