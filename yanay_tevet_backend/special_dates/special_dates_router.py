from common.django_utils.api_router_creator import ApiRouterCreator
from common.simple_api.permissions_checkers.login_permission_checker import LoginPermissionChecker
from special_dates.views.calendar_views.create_calendar_view import CreateCalendarView
from special_dates.views.calendar_views.delete_calendar_view import DeleteCalendarView
from special_dates.views.calendar_views.join_calendar_view import JoinCalendarView
from special_dates.views.calendar_views.leave_calendar_view import LeaveCalendarView
from special_dates.views.calendar_views.list_calendar_members_view import ListCalendarMembersView
from special_dates.views.calendar_views.list_calendars_view import ListCalendarsView
from special_dates.views.calendar_views.remove_calendar_member_view import RemoveCalendarMemberView
from special_dates.views.calendar_views.rename_calendar_view import RenameCalendarView
from special_dates.views.calendar_views.reset_calendar_link_view import ResetCalendarLinkView
from special_dates.views.calendar_views.share_calendar_view import ShareCalendarView
from special_dates.views.calendar_views.update_calendar_preferences_view import (
    UpdateCalendarPreferencesView,
)
from special_dates.views.event_views.convert_date_view import ConvertDateView
from special_dates.views.event_views.create_event_view import CreateEventView
from special_dates.views.event_views.delete_event_view import DeleteEventView
from special_dates.views.event_views.get_hebrew_year_view import GetHebrewYearView
from special_dates.views.event_views.get_upcoming_events_view import GetUpcomingEventsView
from special_dates.views.event_views.move_events_view import MoveEventsView
from special_dates.views.event_views.paginate_events_view import PaginateEventsView
from special_dates.views.event_views.update_event_view import UpdateEventView

api, router = ApiRouterCreator.create_api_and_router('special-dates', LoginPermissionChecker())

# --- Events ---
PaginateEventsView.register_get(router, 'dates/')
CreateEventView.register_post(router, 'dates/')
MoveEventsView.register_post(router, 'dates/move/')
UpdateEventView.register_patch_by_id(router, prefix='dates')
DeleteEventView.register_delete_by_id(router, prefix='dates')
GetUpcomingEventsView.register_get(router, 'upcoming/')
ConvertDateView.register_get(router, 'convert/')
GetHebrewYearView.register_get(router, 'hebrew-year/')

# --- Calendars ---
ListCalendarsView.register_get(router, 'calendars/')
CreateCalendarView.register_post(router, 'calendars/')
JoinCalendarView.register_post(router, 'calendars/join/')
DeleteCalendarView.register_delete_by_id(router, prefix='calendars')
RenameCalendarView.register_post(router, 'calendars/{int:object_id}/rename/')
ShareCalendarView.register_post(router, 'calendars/{int:object_id}/share/')
RemoveCalendarMemberView.register_post(router, 'calendars/{int:object_id}/remove-member/')
LeaveCalendarView.register_post(router, 'calendars/{int:object_id}/leave/')
ResetCalendarLinkView.register_post(router, 'calendars/{int:object_id}/reset-link/')
UpdateCalendarPreferencesView.register_post(router, 'calendars/{int:object_id}/preferences/')
ListCalendarMembersView.register_get(router, 'calendars/{int:object_id}/members/')
