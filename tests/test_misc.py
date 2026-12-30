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


def test_titled_records_round_trip():
    sheet = p.Sheet([[1, 2], [3, 4]], colnames=['a', 'b'], name='sales')
    book = p.get_book(file_type='json', file_content=sheet.json)
    eq_(book.to_dict(), {'sales': [['a', 'b'], [1, 2], [3, 4]]})


def test_titled_records_keep_fields_missing_in_first_row():
    content = '{"sales": [{"a": 1}, {"a": 2, "b": 3}]}'
    book = p.get_book(file_type='json', file_content=content)
    eq_(book.to_dict(), {'sales': [['a', 'b'], [1, ''], [2, 3]]})


def test_titled_records_custom_headers():
    content = '{"sales": [{"a": 1, "b": 2}]}'
    book = p.get_book(file_type='json', file_content=content,
                      custom_headers=['b', 'a'])
    eq_(book.to_dict(), {'sales': [['b', 'a'], [2, 1]]})


def test_book_with_empty_sheets_round_trip():
    for sheets in [
        {'Blank': [], 'Stock': [['part', 'qty'], ['Bolt', 5]]},
        {'Blank': [], 'Empty': [], 'Stock': [['part', 'qty']]},
    ]:
        book = p.get_book(bookdict=sheets)
        again = p.get_book(file_type='json', file_content=book.json)
        eq_(again.to_dict(), sheets)


def test_empty_first_column():
    content = '{"a": [], "b": [1, 2]}'
    sheet = p.get_sheet(file_type='json', file_content=content)
    eq_(sheet.to_array(), [['a', 'b'], ['', 1], ['', 2]])
