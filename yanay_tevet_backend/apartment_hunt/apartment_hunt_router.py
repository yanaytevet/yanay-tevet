from apartment_hunt.permissions_checkers.apartment_hunt_permission_checker import ApartmentHuntPermissionChecker
from apartment_hunt.views.project_views.create_housing_project_view import CreateHousingProjectView
from apartment_hunt.views.project_views.delete_housing_project_view import DeleteHousingProjectView
from apartment_hunt.views.project_views.get_housing_project_view import GetHousingProjectView
from apartment_hunt.views.project_views.list_project_members_view import ListProjectMembersView
from apartment_hunt.views.project_views.paginate_housing_projects_view import PaginateHousingProjectsView
from apartment_hunt.views.project_views.set_housing_project_status_view import (
    FinishHousingProjectView,
    ReopenHousingProjectView,
)
from apartment_hunt.views.project_views.share_housing_project_view import ShareHousingProjectView
from apartment_hunt.views.project_views.unshare_housing_project_view import UnshareHousingProjectView
from apartment_hunt.views.project_views.update_housing_project_view import UpdateHousingProjectView
from apartment_hunt.views.apartment_views.create_apartment_view import CreateApartmentView
from apartment_hunt.views.apartment_views.delete_apartment_image_view import DeleteApartmentImageView
from apartment_hunt.views.apartment_views.delete_apartment_view import DeleteApartmentView
from apartment_hunt.views.apartment_views.get_apartment_view import GetApartmentView
from apartment_hunt.views.apartment_views.paginate_apartments_view import PaginateApartmentsView
from apartment_hunt.views.apartment_views.update_apartment_view import UpdateApartmentView
from apartment_hunt.views.apartment_views.upload_apartment_image_view import UploadApartmentImageView
from common.django_utils.api_router_creator import ApiRouterCreator

api, router = ApiRouterCreator.create_api_and_router('apartment-hunt', ApartmentHuntPermissionChecker())

# --- Projects ---
PaginateHousingProjectsView.register_get(router, 'projects/')
CreateHousingProjectView.register_post(router, 'projects/')
GetHousingProjectView.register_get(router, 'projects/{int:object_id}/')
UpdateHousingProjectView.register_patch_by_id(router, prefix='projects')
DeleteHousingProjectView.register_delete_by_id(router, prefix='projects')
ShareHousingProjectView.register_post(router, 'projects/{int:object_id}/share/')
UnshareHousingProjectView.register_post(router, 'projects/{int:object_id}/unshare/')
ListProjectMembersView.register_get(router, 'projects/{int:object_id}/members/')
FinishHousingProjectView.register_post(router, 'projects/{int:object_id}/finish/')
ReopenHousingProjectView.register_post(router, 'projects/{int:object_id}/reopen/')

# --- Apartments ---
PaginateApartmentsView.register_get(router, 'projects/{int:project_id}/prospects/')
CreateApartmentView.register_post(router, 'prospects/')
GetApartmentView.register_get(router, 'prospects/{int:object_id}/')
UpdateApartmentView.register_patch_by_id(router, prefix='prospects')
DeleteApartmentView.register_delete_by_id(router, prefix='prospects')
UploadApartmentImageView.register_post(router, 'prospects/{int:object_id}/upload-image/')

# --- Images ---
DeleteApartmentImageView.register_delete_by_id(router, prefix='images')
