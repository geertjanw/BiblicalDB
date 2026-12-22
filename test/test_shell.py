"""Types queries into the BiblicalDB shell, and checks the colours and the end of a statement. Needs a Unix-like system.

python test/test_shell.py path/to/duckdb
"""

import fcntl
import os
import pty
import re
import select
import struct
import sys
import tempfile
import termios
import time

# the colours of the dark mode of the shell
KEYWORD, NUMBER, STRING, COMMENT, PLAIN = "38;5;33", "38;5;212", "38;5;220", "90", ""

# (dialect, [(text, colour), ...]): the texts are typed one after the other, separated by a space
TESTS = [
    (None, [("SELECT", KEYWORD), ("weight,", PLAIN), ("42", NUMBER), ("FROM", KEYWORD), ("ducks", PLAIN)]),
    (None, [("BEHOLD", PLAIN), ("42", NUMBER), ("AMEN", PLAIN)]),
    (
        "biblical",
        [
            ("BEHOLD", KEYWORD),
            ("flock", PLAIN),
            ("OUT OF", KEYWORD),
            ("people", PLAIN),
            ("SUCH AS", KEYWORD),
            ("flock", PLAIN),
            (">", PLAIN),
            ("1.3", NUMBER),
            ("MOREOVER", KEYWORD),
            ("tribe", PLAIN),
            ("=", PLAIN),
            ("'Judah'", STRING),
        ],
    ),
    # modern keywords keep their colour, and lower case gets one
    ("biblical", [("SELECT", KEYWORD), ("42", NUMBER), ("out of", KEYWORD), ("people", PLAIN)]),
    # words that stand for an operator, a number or the end of the statement
    (
        "biblical",
        [("BEHOLD", KEYWORD), ("flock", PLAIN), ("DOTH EXCEED", KEYWORD), ("A SCORE", KEYWORD)]
        + [("PLUS", KEYWORD), ("2", NUMBER), ("AMEN", KEYWORD)],
    ),
    # a phrase is only coloured when it is complete
    ("biblical", [("BEHOLD", KEYWORD), ("flock", PLAIN), ("FALLETH", PLAIN), ("SHORT", PLAIN)]),
    ("biblical", [("BEHOLD", KEYWORD), ("flock", PLAIN), ("FALLETH SHORT OF", KEYWORD), ("3", NUMBER)]),
    # words that are only there for the sound of them have the colour of a comment
    (
        "biblical",
        [("VERILY", COMMENT), ("BEHOLD", KEYWORD), ("42", NUMBER), ("I SAY UNTO THEE", COMMENT)],
    ),
    # quoted, a word is a name
    ("biblical", [("BEHOLD", KEYWORD), ('"void",', PLAIN), ("VOID", KEYWORD)]),
]


class Shell:
    def __init__(self, path):
        pid, self.fd = pty.fork()
        if pid == 0:
            env = {k: v for k, v in os.environ.items() if k not in ("NO_COLOR", "AI_AGENT", "CLAUDECODE")}
            env.update(TERM="xterm-256color", LC_ALL="C.UTF-8", HOME=tempfile.mkdtemp())
            os.execve(path, [path, "-no-agent", "-dark-mode"], env)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 200, 0, 0))
        self.read(3)

    def read(self, seconds=0.5):
        output = b""
        end = time.time() + seconds
        while time.time() < end:
            if select.select([self.fd], [], [], 0.05)[0]:
                output += os.read(self.fd, 65536)
        return output.decode("utf-8", "replace")

    def type(self, text):
        for char in text:
            os.write(self.fd, char.encode())
            time.sleep(0.005)
        return self.read()


def coloured_line(output):
    """Returns the last version of the edited line as a list of (character, colour)"""
    line = output[output.rindex("memory") :]
    line = line[line.index("D ") + 2 :]
    colour, result = PLAIN, []
    for code, char in re.findall(r"\x1b\[([0-9;]*)[A-Za-z]|(.)", line, re.S):
        if char:
            if char in "\r\n":
                break
            result.append((char, colour))
        elif code in ("00", "0"):
            colour = PLAIN
        elif code in (KEYWORD, NUMBER, STRING, COMMENT):
            colour = code
    return result


failures = 0
for dialect, words in TESTS:
    shell = Shell(os.path.abspath(sys.argv[1]))
    if dialect:
        shell.type(f"SET current_dialect = '{dialect}';\r")
    line = coloured_line(shell.type(" ".join(text for text, _ in words)))
    expected = []
    for text, colour in words:
        expected += [(char, None if char == " " else colour) for char in text] + [(" ", None)]
    actual = [(char, None if char == " " else colour) for char, colour in line]
    if actual != expected[:-1]:
        failures += 1
        print(f"FAIL {' '.join(text for text, _ in words)}\n  expected {expected[:-1]}\n  actual   {actual}")
    os.close(shell.fd)

# (typed lines, whether the last one ends the statement)
AMEN_TESTS = [
    (["BEHOLD 40 PLUS 2 SURNAMED x AMEN"], True),
    (["BEHOLD 40 PLUS 2 SURNAMED x;"], True),
    (["behold 40 plus 2 surnamed x amen"], True),
    (["BEHOLD 40 PLUS 2 SURNAMED x AMEN -- a comment"], True),
    (["BEHOLD 40 PLUS 2 SURNAMED x", "AMEN"], True),
    (["BEHOLD 40 PLUS 2 SURNAMED x"], False),
    (['BEHOLD 40 PLUS 2 SURNAMED "AMEN"'], False),
    (["BEHOLD 40 PLUS 2 SURNAMED x, 'AMEN'"], False),
    (["BEHOLD 40 PLUS 2 SURNAMED amended"], False),
]
for lines, ends in AMEN_TESTS:
    shell = Shell(os.path.abspath(sys.argv[1]))
    shell.type("SET current_dialect = 'biblical';\r")
    # without the codes of the terminal, which have numbers of their own
    output = [re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", shell.type(line + "\r")) for line in lines]
    if any("42" in o for o in output[:-1]) or ("42" in output[-1]) != ends:
        failures += 1
        print(f"FAIL {lines}")
    os.close(shell.fd)

total = len(TESTS) + len(AMEN_TESTS)
print(f"{total - failures} of {total} passed")
sys.exit(failures > 0)
