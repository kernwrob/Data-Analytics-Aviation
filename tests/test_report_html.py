"""Offline checks for the HTML report layout (src/report_html.py) with a synthetic executed notebook."""
import unittest

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook, new_output

from src import report_html

PNG = "iVBORw0KGgo="


def table(rows, value="1.23456789"):
    body = "".join(f"<tr><th>{i}</th><td>Kurzstrecke</td><td>{value}</td></tr>" for i in range(rows))
    return ('<table class="dataframe"><thead><tr><th></th><th>aircraft_category</th><th>speed_kmh</th></tr></thead>'
            f"<tbody>{body}</tbody></table>")


def page(*cells):
    notebook = new_notebook(cells=list(cells))
    nbformat.validate(notebook)
    return report_html.render_notebook(notebook, "Test page")


def html_output(content):
    return new_output("display_data", data={"text/html": content, "text/plain": "x"})


class ReportHtmlTest(unittest.TestCase):
    def test_code_is_collapsed_but_kept(self):
        result = page(new_code_cell("answer = 42"))
        self.assertIn('<details class="code">', result)
        self.assertNotIn('<details class="code" open', result)
        self.assertIn("answer", result)

    def test_headings_are_listed_in_the_table_of_contents(self):
        result = page(new_markdown_cell("# Title\n\n## Results"), new_markdown_cell("## Results"))
        self.assertIn('href="#results"', result)
        self.assertIn('id="results-2"', result)

    def test_figures_come_before_tables_of_the_same_cell(self):
        cell = new_code_cell("x", outputs=[html_output(table(2)),
                                           new_output("display_data", data={"image/png": PNG})])
        result = page(cell)
        self.assertLess(result.index("data:image/png;base64"), result.index("<table"))

    def test_long_and_tagged_tables_are_collapsed_short_ones_are_not(self):
        short = page(new_code_cell("x", outputs=[html_output(table(3))]))
        self.assertNotIn("Show details", short)
        long = page(new_code_cell("x", outputs=[html_output(table(40))]))
        self.assertIn("Show details (40 rows: aircraft_category, speed_kmh)", long)
        self.assertEqual(long.count("<tr>"), 41)  # nothing removed
        tagged = page(new_code_cell("x", metadata={"tags": ["details"]}, outputs=[html_output(table(3))]))
        self.assertIn("Show details (3 rows:", tagged)

    def test_numbers_units_and_category_names_for_display(self):
        result = page(new_code_cell("x", outputs=[html_output(table(1))]))
        for expected in (">1.23<", ">Short-haul<", ">speed (km/h)<", 'class="scroll"'):
            self.assertIn(expected, result)

    def test_shortened_pandas_table_is_collapsed_and_values_get_no_units(self):
        content = table(4, value="alt_low_km") + "<p>62 rows × 2 columns</p>"
        result = page(new_code_cell("x", outputs=[html_output(content)]))
        self.assertIn("Show details (62 rows", result)
        self.assertIn(">alt_low_km<", result)

    def test_format_number_keeps_ids_and_integers(self):
        self.assertEqual(report_html.format_number("440e12"), "440e12")
        self.assertEqual(report_html.format_number("235450"), "235450")
        self.assertEqual(report_html.format_number("0.00000123"), "1.2e-06")
        self.assertEqual(report_html.format_number("1234.5678"), "1,234.6")
        self.assertEqual(report_html.format_number("376645.0"), "376645")

    def test_underflowed_p_values_and_rounded_values_are_not_distorted(self):
        self.assertEqual(report_html.format_number("0.0e+00"), "&lt;1e-300")
        self.assertEqual(report_html.format_number("0.000000e+00"), "&lt;1e-300")
        self.assertEqual(report_html.format_number("-0.95"), "-0.95")
        self.assertEqual(report_html.format_number("0.0"), "0.0")

    def test_plain_text_output_is_escaped_once(self):
        output = new_output("display_data", data={"text/plain": "['a'] <b>"})
        result = page(new_code_cell("x", outputs=[output]))
        self.assertIn("&lt;b&gt;", result)
        self.assertNotIn("&amp;", result.split("<main>")[1])

    def test_start_page_links_every_notebook(self):
        result = report_html.render_index([("01_a.html", "01 · A", "First."), ("02_b.html", "02 · B", "Second.")])
        self.assertIn('href="01_a.html"', result)
        self.assertIn("Second.", result)


if __name__ == "__main__":
    unittest.main()
