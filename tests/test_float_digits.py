from unittest import TestCase

import pyexcel as pe


class TestFloatDigits(TestCase):
    """tabulate rounds floats to 6 digits unless it is told otherwise"""

    data = [
        ["price", "rate"],
        [1234567.89, 0.1234567],
        [100000.25, 0.1 + 0.2],
        [1250, 2.5],
    ]

    def test_all_digits_are_written(self):
        for file_type in ("simple", "plain", "grid", "pipe", "orgtbl",
                          "rst", "mediawiki", "html", "latex",
                          "latex_booktabs"):
            sheet = pe.get_sheet(array=self.data, name_columns_by_row=0)
            text = getattr(sheet, file_type)
            for number in ("1234567.89", "100000.25", "0.1234567"):
                self.assertIn(number, text, file_type)

    def test_short_numbers_stay_short(self):
        sheet = pe.get_sheet(array=self.data, name_columns_by_row=0)
        rows = sheet.get_plain(write_title=False).splitlines()
        self.assertEqual([row.split() for row in rows], [
            ["price", "rate"],
            ["1234567.89", "0.1234567"],
            ["100000.25", "0.3"],
            ["1250", "2.5"],
        ])
