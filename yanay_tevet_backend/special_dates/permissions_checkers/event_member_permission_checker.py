from common.simple_api.enums.status_code import StatusCode
from common.simple_api.exceptions.rest_api_exception import RestAPIException
from common.simple_api.permissions_checkers.permissions_checker import PermissionsChecker
from special_dates.models.event import Event
from special_dates.models.calendar_membership import CalendarMembership
from users.models import User


class EventMemberPermissionChecker(PermissionsChecker):
    """Any member of the event's calendar may view and edit it."""

    def __init__(self, event: Event) -> None:
        self.event = event

    async def async_raise_exception_if_not_valid(self, user: User | None) -> None:
        if self.event.calendar_id is None:
            allowed = self.event.created_by_id == user.id
        else:
            allowed = await CalendarMembership.objects.filter(
                calendar_id=self.event.calendar_id, user_id=user.id
            ).aexists()
        if not allowed:
            raise RestAPIException(
                status_code=StatusCode.HTTP_403_FORBIDDEN,
                message='האירוע הזה לא שייך ללוח שלך.',
                error_code='not_calendar_member',
            )
