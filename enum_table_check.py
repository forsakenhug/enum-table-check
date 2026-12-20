"""Compare explicit numeric IDs in a Java enum with an independent string table."""
import argparse
import json
from pathlib import Path
import re

ARG = r'(?:"(?:\\.|[^"\\])*"|null|[-+]?[0-9]+)'
CONSTANT = re.compile(r"\s*([A-Z][A-Z0-9_]*)\s*\(\s*(" + ARG +
                      r"(?:\s*,\s*" + ARG + r")*)\s*\)\s*([,;])")
ARGUMENT = re.compile(ARG)


def enum_table(text, enum, column):
    if column < 2:
        raise ValueError("field must be 2 or higher (the first argument is the ID)")
    text = re.sub(r"(?m)^\s*//[^\n]*", "", text)
    declarations = list(re.finditer(r"\benum\s+" + re.escape(enum) + r"\b[^{};]*\{", text))
    if len(declarations) != 1:
        raise ValueError("expected exactly one enum declaration")
    offset = declarations[0].end()
    table = {}
    while True:
        match = CONSTANT.match(text, offset)
        if not match:
            raise ValueError("unsupported enum constant near character " + str(offset))
        name, raw, separator = match.groups()
        args = ARGUMENT.findall(raw)
        if not re.fullmatch(r"[-+]?[0-9]+", args[0]) or len(args) < column:
            raise ValueError(f"{name}: expected a numeric ID and enough arguments")
        number = int(args[0])
        if number in table:
            raise ValueError(f"duplicate ID {number}")
        value = args[column - 1]
        if value != "null" and not value.startswith('"'):
            raise ValueError(f"{name}: contract field is not a string")
        table[number] = json.loads(value)
        offset = match.end()
        if separator == ";":
            return table


def expected_table(raw):
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if not re.fullmatch(r"0|-?[1-9][0-9]*", key) or not isinstance(value, str) or not value:
                raise ValueError("contract entries must be decimal IDs and non-empty strings")
            number = int(key)
            if number in result:
                raise ValueError(f"duplicate contract ID {number}")
            result[number] = value
        return result
    result = json.loads(raw, object_pairs_hook=unique_pairs)
    if not isinstance(result, dict) or not result:
        raise ValueError("empty or invalid contract")
    return result


def compare(actual, expected):
    return [
        {"id": number, "expected": value, "actual": actual.get(number), "defined": number in actual}
        for number, value in sorted(expected.items())
        if actual.get(number) != value
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("java", type=Path)
    parser.add_argument("contract", type=Path)
    parser.add_argument("--enum", required=True)
    parser.add_argument("--field", type=int, required=True, help="1-based enum-constructor argument")
    args = parser.parse_args()
    try:
        enum = enum_table(args.java.read_text(encoding="utf-8-sig"), args.enum, args.field)
        expected = expected_table(args.contract.read_text(encoding="utf-8-sig"))
        differences = compare(enum, expected)
        print(json.dumps({"checked": len(expected), "differences": differences}, indent=2, ensure_ascii=True))
        return int(bool(differences))
    except (OSError, ValueError) as error:
        parser.exit(2, f"input error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
