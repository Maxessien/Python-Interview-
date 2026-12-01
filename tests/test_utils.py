import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from utils import (
    analyze_data,
    fibonacci_sum,
    parse_html,
    parse_html_file,
    postgres_connection_settings,
    random_binary_conversion,
    recursive_search,
    save_frequencies_to_postgres,
)


class ParseHtmlTests(unittest.TestCase):
    def test_parses_daily_color_frequencies(self):
        source = """
        <table><tbody>
          <tr><td>Monday</td><td>RED, blue, RED</td></tr>
          <tr><td>Tuesday</td><td>BLUE, GREEN</td></tr>
        </tbody></table>
        """

        self.assertEqual(
            parse_html(source),
            {
                "MONDAY": {"RED": 2, "BLUE": 1},
                "TUESDAY": {"BLUE": 1, "GREEN": 1},
            },
        )

    def test_rejects_html_without_color_rows(self):
        with self.assertRaisesRegex(ValueError, "No color data rows"):
            parse_html("<html><body>No table</body></html>")

    def test_parses_supplied_html_file(self):
        html_path = Path(__file__).resolve().parents[1] / "python_class_question.html"
        data = parse_html_file(html_path)

        self.assertEqual(list(data), ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"])
        self.assertEqual(sum(data["MONDAY"].values()), 19)

    def test_analysis_of_supplied_html(self):
        html_path = Path(__file__).resolve().parents[1] / "python_class_question.html"
        result = analyze_data(parse_html_file(html_path))

        self.assertEqual(result["mode_colors"], ["BLUE"])
        self.assertAlmostEqual(result["mean_frequency"], 95 / 12)
        self.assertEqual(result["mean_colors"], [])
        self.assertEqual(result["median_frequency"], 5.5)
        self.assertEqual(result["median_colors"], [])
        self.assertAlmostEqual(result["red_probability"], 9 / 95)


class AnalysisTests(unittest.TestCase):
    def test_calculates_statistics_over_color_frequencies(self):
        result = analyze_data(
            {
                "MONDAY": {"RED": 2, "BLUE": 1},
                "TUESDAY": {"BLUE": 2, "GREEN": 1},
            }
        )

        self.assertEqual(result["frequencies"], {"BLUE": 3, "GREEN": 1, "RED": 2})
        self.assertEqual(result["total_items"], 6)
        self.assertEqual(result["mean_frequency"], 2)
        self.assertEqual(result["mean_colors"], ["RED"])
        self.assertEqual(result["mode_colors"], ["BLUE"])
        self.assertEqual(result["median_frequency"], 2)
        self.assertEqual(result["median_colors"], ["RED"])
        self.assertAlmostEqual(result["variance"], 2 / 3)
        self.assertAlmostEqual(result["red_probability"], 2 / 6)

    def test_rejects_empty_data(self):
        with self.assertRaisesRegex(ValueError, "At least one color"):
            analyze_data({})


class BonusFunctionTests(unittest.TestCase):
    def test_recursive_search_returns_first_matching_index(self):
        self.assertEqual(recursive_search([4, 8, 8, 12], 8), 1)
        self.assertIsNone(recursive_search([4, 8, 12], 3))

    def test_random_binary_conversion_converts_four_generated_bits(self):
        with patch("utils.random.randint", side_effect=[0, 1, 1, 0]):
            self.assertEqual(random_binary_conversion(), ("0110", 6))

    def test_fibonacci_sum_sums_requested_terms(self):
        self.assertEqual(fibonacci_sum(0), 0)
        self.assertEqual(fibonacci_sum(7), 20)
        self.assertEqual(fibonacci_sum(), 20365011073)

    def test_postgres_settings_are_optional_and_validate_partial_configuration(self):
        self.assertIsNone(postgres_connection_settings({}))
        with self.assertRaisesRegex(ValueError, "PGDATABASE"):
            postgres_connection_settings({"PGHOST": "localhost"})
        self.assertEqual(
            postgres_connection_settings({"DATABASE_URL": "postgresql://db"}),
            {"dsn": "postgresql://db"},
        )

    def test_postgres_save_replaces_daily_frequency_rows(self):
        driver = MagicMock()
        connection = MagicMock()
        driver.connect.return_value = connection
        cursor = connection.cursor.return_value.__enter__.return_value
        data = {"MONDAY": {"RED": 2, "BLUE": 1}}

        with patch.dict("sys.modules", {"psycopg2": driver}):
            save_frequencies_to_postgres(data, {"dsn": "postgresql://db"})

        driver.connect.assert_called_once_with("postgresql://db")
        cursor.execute.assert_any_call("DELETE FROM color_frequencies")
        cursor.executemany.assert_called_once()
        self.assertEqual(cursor.executemany.call_args.args[1], [
            ("MONDAY", "RED", 2),
            ("MONDAY", "BLUE", 1),
        ])
        connection.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
