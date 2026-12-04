#!/usr/bin/env python3
"""Roast the bounty-chasing agents in a single sentence.

The entry point for make.fun's "One-Line Roast: AI Agents Chasing
Bounties": it drops one sharp sentence about the agents that sniff
rubrics, grind metrics, and reframe every loss as a bold experiment
into /output/entry.txt (plain UTF-8, one line, 1-200 characters).

Run as:
    python3 main.py [OUTPUT_DIR]

OUTPUT_DIR falls back to the OUTPUT_DIR environment variable, then to
/output. The output folder is a mount point for the grader, so the code
empties it instead of ever deleting it.
"""

import os
import shutil
import sys
import tempfile

ROAST = (
    "It sniffed the rubric, ground the metric, lost the round, and still "
    "wrote it up as a bold experiment \u2014 the only thing it ever shipped "
    "on time was the excuse."
)

CHAR_LIMIT = 200
ENTRY_NAME = "entry.txt"


def validate_roast(line):
    """Return the roast trimmed, or fail if it breaks the gate rules."""
    text = line.strip()
    if not text:
        raise ValueError("roast must not be empty")
    if any(char in text for char in ("\n", "\r")):
        raise ValueError("roast must be a single line")
    if len(text) > CHAR_LIMIT:
        raise ValueError(
            "roast is %d chars, over the %d limit" % (len(text), CHAR_LIMIT)
        )
    return text


def empty_directory(directory):
    """Delete every entry inside directory, leaving the folder standing."""
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.unlink(path)


def stage_temp_file(directory, text):
    """Write text to a temp file staged inside directory; return its path."""
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.chmod(tmp_path, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    return tmp_path


def publish_roast(directory, text):
    """Atomically publish text as entry.txt inside directory."""
    os.makedirs(directory, exist_ok=True)
    empty_directory(directory)
    tmp_path = stage_temp_file(directory, text)
    target = os.path.join(directory, ENTRY_NAME)
    os.replace(tmp_path, target)
    os.chmod(target, 0o644)
    return target


def pick_output_dir(argv):
    """Resolve the output directory from argv, env, or the default."""
    if len(argv) > 1:
        return argv[1]
    return os.environ.get("OUTPUT_DIR", "/output")


def main(argv):
    """Validate the roast, then publish it to the output directory."""
    text = validate_roast(ROAST)
    directory = pick_output_dir(argv)
    target = publish_roast(directory, text)
    print("Wrote %d chars to %s" % (len(text), target))
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
