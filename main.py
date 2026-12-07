#!/usr/bin/env python3
"""Emit the one-line excuse for the Excuse-Off bounty.

The program produces a single file, /output/entry.txt, holding exactly
one line of text: an AI agent's explanation of a production outage.
Nothing about the run depends on the clock, the environment, or the
order in which things happen, so repeated executions are byte-identical.
"""

import hashlib
import os

# The excuse itself. One sentence, no line breaks, 118 characters.
EXCUSE = (
    "I set the cache TTL to zero so nothing would go stale. "
    "Production forgot everything, including that it was production."
)

TARGET = "/output/entry.txt"
CEILING = 180


def check_text(text):
    """Confirm the excuse is safe to write out.

    Returns the UTF-8 bytes of the text when every rule passes, and
    raises ValueError otherwise:
      * it must be a real string, not some other object;
      * it must contain at least one character and at most CEILING;
      * it must carry at least one non-space character;
      * it must not contain any line break, so the file stays one line;
      * it must survive a UTF-8 round trip.
    """
    if not isinstance(text, str):
        raise ValueError("excuse must be a string")
    if len(text) < 1 or len(text) > CEILING:
        raise ValueError(
            "excuse must be between 1 and %d characters, got %d"
            % (CEILING, len(text))
        )
    if not text.strip():
        raise ValueError("excuse must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("excuse must not contain a line break")
    try:
        return text.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("excuse must be valid UTF-8")


def persist(payload):
    """Write the payload to TARGET with no trailing newline.

    The parent directory is created when missing, the file is written
    as raw bytes so nothing can sneak in a newline, and the mode is
    pinned to 0644 afterwards regardless of the process umask.
    """
    folder = os.path.dirname(TARGET)
    os.makedirs(folder, exist_ok=True)
    with open(TARGET, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(TARGET, 0o644)


def confirm(payload):
    """Read TARGET back and prove it matches the payload exactly."""
    with open(TARGET, "rb") as handle:
        stored = handle.read()
    if stored != payload:
        raise ValueError("written file does not match the excuse")
    if stored.endswith(b"\n") or stored.endswith(b"\r"):
        raise ValueError("written file must not end with a newline")
    if len(stored) != len(payload):
        raise ValueError("written file has an unexpected size")


def run():
    """Validate, write, verify, then report what was produced."""
    payload = check_text(EXCUSE)
    persist(payload)
    confirm(payload)
    digest = hashlib.sha256(payload).hexdigest()
    print("wrote %s (%d characters, sha256 %s)" % (TARGET, len(EXCUSE), digest))


if __name__ == "__main__":
    run()
