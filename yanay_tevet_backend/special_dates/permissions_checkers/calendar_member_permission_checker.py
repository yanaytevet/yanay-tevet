from common.simple_api.enums.status_code import StatusCode
from common.simple_api.exceptions.rest_api_exception import RestAPIException
from common.simple_api.permissions_checkers.permissions_checker import PermissionsChecker
from special_dates.enums.calendar_role import CalendarRole
from special_dates.models.calendar import Calendar
from special_dates.models.calendar_membership import CalendarMembership
from users.models import User


class CalendarMemberPermissionChecker(PermissionsChecker):
    def __init__(self, calendar: Calendar, require_owner: bool = False) -> None:
        self.calendar = calendar
        self.require_owner = require_owner

    async def async_raise_exception_if_not_valid(self, user: User | None) -> None:
        membership = await CalendarMembership.objects.filter(
            calendar_id=self.calendar.id, user_id=user.id
        ).afirst()
        if membership is None:
            raise RestAPIException(
                status_code=StatusCode.HTTP_403_FORBIDDEN,
                message='אינך חבר/ה בלוח הזה.',
                error_code='not_calendar_member',
            )
        if self.require_owner and membership.role != CalendarRole.OWNER:
            raise RestAPIException(
                status_code=StatusCode.HTTP_403_FORBIDDEN,
                message='רק הבעלים של הלוח יכול/ה לעשות את זה.',
                error_code='not_calendar_owner',
            )
