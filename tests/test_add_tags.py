""""Tags: add, don't replace": nothing is removed."""
import sys
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'calibre_stub'))
sys.path.insert(0, str(HERE.parent))
from extract_epub_metadata.calibre_fields import (  # noqa: E402
    apply_standard_fields, missing_tags, plan_standard_fields, split_unchanged_standard,
)


class FakeDB:
    def __init__(self, tags):
        self.values = {'tags': tuple(tags)}
        self.case_change = []

    def field_for(self, field, book_id, default_value=None):
        return self.values.get(field, default_value)

    def set_field(self, field, mapping, allow_case_change=True):
        self.case_change.append(allow_case_change)
        self.values[field] = tuple(mapping[1])
        return {1}


class MissingTagsTest(unittest.TestCase):

    def test_capitals_spaces_and_repeats_are_not_new_tags(self):
        self.assertEqual(missing_tags(('romance', 'Slow Burn'),
                                      ['Romance', 'Slow  Burn', 'Angst', 'angst']), ['Angst'])
        self.assertEqual(missing_tags(None, ['Angst']), ['Angst'])
        self.assertEqual(missing_tags(('One; two',), ['One, two']), [])


class PlanTest(unittest.TestCase):

    def plan(self, db, tags, overwrite=False):
        pending, skipped = plan_standard_fields(db, 1, {'tags': tags}, overwrite, True)
        self.assertEqual(skipped, {})
        return split_unchanged_standard(db, 1, pending, True)

    def test_adds_without_overwrite(self):
        self.assertEqual(self.plan(FakeDB(['Favourite']), ['Angst']), ({'tags': ['Angst']}, {}))

    def test_up_to_date_when_the_book_has_them_all(self):
        db = FakeDB(['Favourite', 'angst'])
        for overwrite in (False, True):
            self.assertEqual(self.plan(db, ['Angst'], overwrite), ({}, {'tags': ['Angst']}))

    def test_off_keeps_the_old_rules(self):
        db = FakeDB(['Favourite'])
        self.assertEqual(plan_standard_fields(db, 1, {'tags': ['Angst']}, False),
                         ({}, {'tags': ['Angst']}))
        self.assertEqual(split_unchanged_standard(db, 1, {'tags': ['Angst']}),
                         ({'tags': ['Angst']}, {}))


class WriteTest(unittest.TestCase):

    def setUp(self):
        comments = types.ModuleType('calibre.library.comments')
        comments.sanitize_comments_html = lambda html: html
        self.saved = {name: sys.modules.get(name)
                      for name in ('calibre.library', 'calibre.library.comments')}
        sys.modules['calibre.library'] = types.ModuleType('calibre.library')
        sys.modules['calibre.library.comments'] = comments

    def tearDown(self):
        for name, module in self.saved.items():
            if module is None:
                del sys.modules[name]
            else:
                sys.modules[name] = module

    def test_appends_to_the_tags_there_at_write_time(self):
        db = FakeDB(['Favourite', 'Added after the preview'])
        written = apply_standard_fields(db, 1, {'tags': ['Angst', 'favourite']}, True, add_tags=True)
        self.assertEqual(written, ['tags'])
        self.assertEqual(db.values['tags'], ('Favourite', 'Added after the preview', 'Angst'))
        self.assertEqual(db.case_change, [False])

    def test_nothing_missing_writes_nothing(self):
        db = FakeDB(['Angst'])
        self.assertEqual(apply_standard_fields(db, 1, {'tags': ['angst']}, True, add_tags=True), [])
        self.assertEqual(db.case_change, [])


if __name__ == '__main__':
    unittest.main()
