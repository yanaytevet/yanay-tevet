from common.base_enum import BaseEnum


class InvitationMembershipType(BaseEnum):
    """Which per-app membership model an invitation should create on acceptance.

    Keyed by the membership model, not the app — Apartment Hunt and Renters
    CRM both use the same ``apartment_hunt.ProjectMembership``.
    """

    # The values are saved with each invitation, so two keep their first names.
    HOUSING_PROJECT = 'rental_project'
    TASK_PROJECT = 'task_project'
    SHOPPING_LIST = 'shopping_list'
    CALENDAR = 'special_date_calendar'
    WORKOUT_PLAN = 'workout_plan'
