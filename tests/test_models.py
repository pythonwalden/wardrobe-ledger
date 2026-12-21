from datetime import date
import unittest

from models import (
    CATEGORIES,
    COLORS,
    STATUSES,
    ClothingItem,
    is_due_for_washing,
    mark_clean,
)


class ClothingModelTest(unittest.TestCase):
    def item(self, **kwargs):
        values = dict(name="黑色T恤", category="衣服", color_group="dark",
                      location="衣柜左侧", status="clean", last_washed_at=None,
                      wear_count=0, reminder_type="wear_count",
                      reminder_threshold=2)
        values.update(kwargs)
        return ClothingItem(**values)

    def test_constants_cover_supported_values(self):
        self.assertEqual(CATEGORIES, ("衣服", "裤子", "内裤", "袜子", "球衣", "毛巾"))
        self.assertEqual(COLORS, ("dark", "light"))
        self.assertEqual(STATUSES, ("clean", "worn", "washing"))

    def test_rejects_blank_fields_and_non_positive_threshold(self):
        for field in ("name", "location"):
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    self.item(**{field: "  "})
        with self.assertRaises(ValueError):
            self.item(reminder_threshold=0)

    def test_wear_count_rule_is_due_at_threshold(self):
        self.assertTrue(is_due_for_washing(self.item(status="worn", wear_count=2)))
        self.assertTrue(is_due_for_washing(self.item(status="worn", wear_count=1)))
        self.assertTrue(is_due_for_washing(self.item(status="worn", wear_count=0)))
        self.assertFalse(is_due_for_washing(self.item(status="clean", wear_count=2)))
        self.assertFalse(is_due_for_washing(self.item(status="washing", wear_count=2)))

    def test_day_rule_is_due_at_threshold_and_missing_date_is_not_due(self):
        item = self.item(status="worn", reminder_type="days_since_wash", reminder_threshold=7,
                         last_washed_at=date(2026, 8, 16))
        self.assertTrue(is_due_for_washing(item, today=date(2026, 8, 23)))
        self.assertTrue(is_due_for_washing(self.item(status="worn", reminder_type="days_since_wash",
                                                     reminder_threshold=7)))

    def test_clean_status_is_not_due_even_when_old_date_passes_threshold(self):
        item = self.item(status="clean", reminder_type="days_since_wash", reminder_threshold=1,
                         last_washed_at=date(2026, 8, 16))
        self.assertFalse(is_due_for_washing(item, today=date(2026, 8, 23)))

    def test_mark_clean_resets_wear_count_and_sets_date(self):
        item = self.item(status="worn", wear_count=3)
        mark_clean(item, washed_at=date(2026, 8, 23))
        self.assertEqual((item.status, item.wear_count, item.last_washed_at),
                         ("clean", 0, date(2026, 8, 23)))


if __name__ == "__main__":
    unittest.main()
