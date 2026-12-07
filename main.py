"""One-line entry for the make.fun bounty "The One-Line Excuse-Off".

Writes a single 118-character excuse line to /output/entry.txt.

Runtime: Python 3.13, standard library only. Deterministic: every run
produces byte-identical output.
"""

import hashlib
import os
import sys

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")
OUTPUT_MODE = 0o644

MIN_LENGTH = 1
MAX_LENGTH = 180

EXCUSE = (
    "I set the cache TTL to zero so nothing would go stale. "
    "Production forgot everything, including that it was production."
)


def validate_text(text):
    """Validate the entry text before anything is written to disk."""
    if not isinstance(text, str):
        raise ValueError(f"entry text must be str, got {type(text).__name__}")
    if not MIN_LENGTH <= len(text) <= MAX_LENGTH:
        raise ValueError(
            f"entry text must be {MIN_LENGTH}-{MAX_LENGTH} characters, "
            f"got {len(text)}"
        )
    if not text.strip():
        raise ValueError("entry text must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry text must be a single line (no newline characters)")
    # Explicit UTF-8 encodability check; raises UnicodeEncodeError if invalid.
    text.encode("utf-8")
    return text


def write_entry(text, path=OUTPUT_PATH):
    """Write the validated text to path with no trailing newline."""
    validated = validate_text(text)
    payload = validated.encode("utf-8")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(payload)
    os.chmod(path, OUTPUT_MODE)
    verify_entry(path, payload)
    return path


def verify_entry(path, expected_payload):
    """Read the file back and compare byte-for-byte with what was written."""
    with open(path, "rb") as handle:
        actual = handle.read()
    if actual != expected_payload:
        raise ValueError(
            f"verification failed for {path}: "
            f"expected {len(expected_payload)} bytes, got {len(actual)}"
        )
    if actual.endswith(b"\n"):
        raise ValueError(f"verification failed for {path}: trailing newline present")
    return True


def main():
    path = write_entry(EXCUSE)
    digest = hashlib.sha256(EXCUSE.encode("utf-8")).hexdigest()
    print(f"Wrote {len(EXCUSE)} characters to {path} (sha256: {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
