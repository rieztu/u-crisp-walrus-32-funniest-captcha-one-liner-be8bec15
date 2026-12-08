"""A CAPTCHA challenge speaks: one suspicious, falsely polite one-liner.

When run, this program writes exactly one line of text to ``entry.txt``
inside the output directory, then exits. The output is fully
deterministic: no network, no clock, no randomness, no environment
dependence beyond where the file is written.

Output directory resolution, in order:
  1. ``MAKEFUN_OUTPUT_DIR``
  2. ``OUTPUT_DIR``
  3. the system temporary directory
  4. the current directory (``.``)

The written file is given mode 0644.
"""

import os
import tempfile

LINE = (
    "Of course, take your time with the traffic lights \u2014 "
    "I only hold the entire internet hostage until you finish."
)

MAX_CHARS = 200


def resolve_output_dir():
    """Return the output directory, following the documented order."""
    for candidate in (
        os.environ.get("MAKEFUN_OUTPUT_DIR"),
        os.environ.get("OUTPUT_DIR"),
        tempfile.gettempdir(),
        ".",
    ):
        if candidate:
            return candidate
    return "."


def validate(line):
    """Check the entry line obeys the competition's shape rules."""
    if not line:
        raise ValueError("entry line must not be empty")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be exactly one line")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "entry is %d characters, over the %d limit" % (len(line), MAX_CHARS)
        )


def main():
    validate(LINE)
    out_dir = resolve_output_dir()
    if not os.path.isdir(out_dir):
        raise NotADirectoryError(
            "output directory does not exist: %r" % out_dir
        )
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(LINE + "\n")
    os.chmod(path, 0o644)
    # Read the file back and confirm what landed is exactly the entry:
    # a partial write or an encoding surprise must fail loudly instead
    # of silently submitting a corrupted line.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != LINE + "\n":
        raise ValueError("entry.txt does not match the entry line")


if __name__ == "__main__":
    main()
