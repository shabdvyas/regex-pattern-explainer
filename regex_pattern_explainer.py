"""Regex pattern explainer.

Breaks a regular expression into human-readable parts (anchors,
character classes, groups, quantifiers, escapes) and tests it against
sample strings, showing matches and captured groups.
"""
import re

ESCAPES = {r"\d": "a digit (0-9)", r"\D": "a non-digit",
           r"\w": "a word character (letter, digit, _)",
           r"\W": "a non-word character", r"\s": "whitespace",
           r"\S": "a non-whitespace character",
           r"\b": "a word boundary", r"\.": "a literal dot",
           r"\\": "a literal backslash"}
QUANTIFIERS = {"*": "zero or more times", "+": "one or more times",
               "?": "zero or one time (optional)"}


def explain(pattern):
    """Tokenise the pattern left to right into plain-English parts."""
    parts = []
    i = 0
    while i < len(pattern):
        char = pattern[i]
        two = pattern[i:i + 2]
        if two in ESCAPES:
            parts.append((two, ESCAPES[two]))
            i += 2
        elif char == "^":
            parts.append((char, "start of string"))
            i += 1
        elif char == "$":
            parts.append((char, "end of string"))
            i += 1
        elif char == ".":
            parts.append((char, "any single character"))
            i += 1
        elif char == "[":
            end = pattern.index("]", i)
            inside = pattern[i + 1:end]
            negated = inside.startswith("^")
            parts.append((pattern[i:end + 1],
                          f"one character {'NOT ' if negated else ''}"
                          f"in set [{inside.lstrip('^')}]"))
            i = end + 1
        elif pattern.startswith("(?:", i):
            parts.append(("(?:", "start of non-capturing group"))
            i += 3
        elif pattern.startswith("(?P<", i):
            end = pattern.index(">", i)
            parts.append((pattern[i:end + 1],
                          f"start of named group '{pattern[i + 4:end]}'"))
            i = end + 1
        elif char == "(":
            parts.append((char, "start of capturing group"))
            i += 1
        elif char == ")":
            parts.append((char, "end of group"))
            i += 1
        elif char == "|":
            parts.append((char, "OR"))
            i += 1
        elif char == "{":
            end = pattern.index("}", i)
            spec = pattern[i + 1:end]
            parts.append((pattern[i:end + 1],
                          f"repeat previous {spec} times"))
            i = end + 1
        elif char in QUANTIFIERS:
            lazy = pattern[i + 1:i + 2] == "?"
            parts.append((char + ("?" if lazy else ""),
                          QUANTIFIERS[char] + (" (lazy)" if lazy else "")))
            i += 2 if lazy else 1
        else:
            parts.append((char, f"literal '{char}'"))
            i += 1
    return parts


def test_pattern(pattern, samples):
    compiled = re.compile(pattern)
    results = []
    for sample in samples:
        match = compiled.search(sample)
        results.append({
            "sample": sample,
            "matched": bool(match),
            "match_text": match.group(0) if match else None,
            "groups": match.groups() if match else (),
            "named": match.groupdict() if match else {},
        })
    return results


def format_explanation(pattern, samples):
    lines = [f"Pattern: {pattern}", "Breakdown:"]
    lines += [f"  {token:12s} {meaning}"
              for token, meaning in explain(pattern)]
    lines.append("Tests:")
    for result in test_pattern(pattern, samples):
        mark = "MATCH" if result["matched"] else "no match"
        extra = ""
        if result["groups"]:
            extra = f" groups={result['groups']}"
        if result["named"]:
            extra += f" named={result['named']}"
        lines.append(f"  [{mark}] {result['sample']!r}{extra}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_explanation(
        r"^(?P<user>[\w.]+)@(?P<domain>[\w-]+)\.(com|in)$",
        ["shabd.vyas@example.in", "not-an-email", "a@b.org"]))
    print()
    print(format_explanation(r"\d{4}-\d{2}-\d{2}",
                             ["Date: 2026-12-18", "18/12/2026"]))
