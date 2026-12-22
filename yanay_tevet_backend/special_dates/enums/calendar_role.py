from common.base_enum import BaseEnum


class CalendarRole(BaseEnum):
    OWNER = 'owner'
    # Saved and sent under its first name.
    COLLABORATOR = 'editor'
