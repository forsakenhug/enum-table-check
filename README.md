# Enum Table Check

Catch shifted or missing numeric IDs when a Java enum is meant to match an older file format, a translation table, or documented protocol values. It checks explicit constructor IDs, not enum order.

```sh
python enum_table_check.py GameLevel.java expected.json --enum TextTable --field 3
```

Supply an independently verified JSON table such as `{"5":"INTRO","40":"MULTIPLAYER_2"}`. Only the IDs in that table are compared. The field number is the 1-based constructor argument that carries the expected string. Output lists actual and expected values, distinguishing a missing ID from a defined null.

Scope: uppercase Java enum constants with a decimal first argument and literal string, integer or null arguments; the constant list must end with a semicolon. Standalone line comments are supported; annotations, block comments and computed values are unsupported. This is not a general Java parser and does not read the original game files or execute any source. Exit 0 means match, 1 differences, 2 invalid input. Run `python -m unittest -v`.
