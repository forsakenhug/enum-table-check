import unittest

from enum_table_check import compare, enum_table, expected_table


def table(constants):
    return enum_table(f"class Holder {{ enum Briefing implements Table {{ {constants} }} }}", "Briefing", 3)


class ContractTest(unittest.TestCase):
    def test_id_not_enum_ordinal(self):
        actual = table('LEVEL_3(11, "multi", "THIRD"), LEVEL_1(5, "multi", "FIRST");')
        self.assertEqual(compare(actual, {5: "FIRST", 11: "THIRD"}), [])

    def test_shifted_values(self):
        actual = table('FIRST(39, "multi", "FIRST"), EXTRA(40, "single", "BONUS"), SECOND(41, "multi", "SECOND");')
        self.assertEqual([row["id"] for row in compare(actual, {39: "FIRST", 40: "SECOND", 41: "THIRD"})], [40, 41])

    def test_missing_is_distinct_from_null(self):
        actual = table('NONE(4, null, null);')
        result = compare(actual, {4: "A", 5: "B"})
        self.assertTrue(result[0]["defined"])
        self.assertFalse(result[1]["defined"])

    def test_duplicate_or_unsupported_constant_rejected(self):
        for bad in ('A(1, "x", "a"), B(1, "x", "b");', 'A(1, "x", compute());', 'A(1, "x");'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                table(bad)

    def test_duplicate_contract_id_rejected(self):
        with self.assertRaises(ValueError):
            expected_table('{"40":"A","40":"B"}')

    def test_escaped_string_and_spaces(self):
        self.assertEqual(table(r'FIRST(5, "x", "a, \"b\"");')[5], 'a, "b"')


if __name__ == "__main__":
    unittest.main()
