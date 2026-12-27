from nose.tools import eq_
import pyexcel as p
from textwrap import dedent
from pyexcel_text.jsonr import jsonify


def test_sheet_stream():
    test_data = [[1, 2]]
    stream = p.isave_as(array=test_data, dest_file_type='rst')
    expected = dedent("""
    pyexcel_sheet1:
    =  =
    1  2
    =  =""").strip('\n')
    eq_(stream.getvalue(), expected)


def test_simple_sheet():
    sheet = p.Sheet([[1, 2]])
    eq_(sheet.json, '{"pyexcel sheet": [[1, 2]]}')


def test_json_named_records_from_list_or_iterator():
    class Sheet:
        name = 'sheet'

        def __init__(self, colnames, rownames, records):
            self.colnames = colnames
            self.rownames = rownames
            self.records = records

        def to_array(self):
            return []

        def to_records(self):
            return self.records

    for colnames, rownames in [(['name'], []), ([], ['name'])]:
        cases = [
            ([{'name': 1}], '[{"name": 1}]'),
            (iter([{'name': 1}]), '[{"name": 1}]'),
            (iter([]), '[]')
        ]
        for records, expected in cases:
            sheet = Sheet(colnames, rownames, records)
            eq_(jsonify(sheet, 'json', False), expected)
