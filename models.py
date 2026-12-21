"""Domain models and washing rules for the clothing manager."""

from dataclasses import asdict, dataclass
from datetime import date
from typing import Optional


CATEGORIES = ("衣服", "裤子", "内裤", "袜子", "球衣", "毛巾")
COLORS = ("dark", "light")
STATUSES = ("clean", "worn", "washing")
REMINDER_TYPES = ("wear_count", "days_since_wash")


@dataclass
class ClothingItem:
    name: str
    category: str
    color_group: str
    location: str
    status: str = "clean"
    last_washed_at: Optional[date] = None
    wear_count: int = 0
    reminder_type: str = "wear_count"
    reminder_threshold: int = 1
    photo_path: Optional[str] = None
    id: Optional[int] = None
    item_type: str = ""

    def __post_init__(self):
        errors = self.validation_errors()
        if errors:
            raise ValueError(errors[0])

    def validation_errors(self):
        errors = []
        if not isinstance(self.name, str) or not self.name.strip():
            errors.append("name must not be blank")
        if not isinstance(self.category, str) or not self.category.strip():
            errors.append("category must not be blank")
        if self.color_group not in COLORS:
            errors.append("color_group is invalid")
        if not isinstance(self.location, str) or not self.location.strip():
            errors.append("location must not be blank")
        if self.status not in STATUSES:
            errors.append("status is invalid")
        if self.reminder_type not in REMINDER_TYPES:
            errors.append("reminder_type is invalid")
        if not isinstance(self.reminder_threshold, int) or isinstance(self.reminder_threshold, bool) or self.reminder_threshold <= 0:
            errors.append("reminder_threshold must be positive")
        if not isinstance(self.wear_count, int) or isinstance(self.wear_count, bool) or self.wear_count < 0:
            errors.append("wear_count must not be negative")
        if self.last_washed_at is not None and not isinstance(self.last_washed_at, date):
            errors.append("last_washed_at must be a date")
        return errors

    def validate(self):
        errors = self.validation_errors()
        if errors:
            raise ValueError("; ".join(errors))
        return True

    def to_dict(self):
        values = asdict(self)
        if isinstance(self.last_washed_at, date):
            values["last_washed_at"] = self.last_washed_at.isoformat()
        return values

    def increment_wear(self):
        self.wear_count += 1
        self.status = "worn"
        return self


def is_due_for_washing(item: ClothingItem, today: Optional[date] = None) -> bool:
    today = today or date.today()
    # Once an item is marked as worn, it belongs in the processing queue
    # immediately. Reminder thresholds still describe when a clean item would
    # become due after future workflow extensions, but must not hide worn items.
    if item.status != "worn":
        return False
    return True


def mark_clean(item: ClothingItem, washed_at: Optional[date] = None):
    item.status = "clean"
    item.wear_count = 0
    item.last_washed_at = washed_at or date.today()
    return item
