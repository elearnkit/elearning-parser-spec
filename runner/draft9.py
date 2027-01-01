"""Project canonical draft 10 JSON Lines to the draft 9 protocol 4 shape."""
import sys

import draft8


def project(line):
    return draft8.project(line, draft8.DRAFT10)


if __name__ == "__main__":
    for line in sys.stdin.buffer:
        sys.stdout.buffer.write(project(line))
