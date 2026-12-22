from common.base_enum import BaseEnum


class SpecialDateCalendarRole(BaseEnum):
    """The first form of CalendarRole, kept because migration 0003 imports it."""

    OWNER = 'owner'
    EDITOR = 'editor'
