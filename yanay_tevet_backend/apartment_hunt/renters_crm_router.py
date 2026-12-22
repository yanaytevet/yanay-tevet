from apartment_hunt.permissions_checkers.renters_crm_permission_checker import RentersCrmPermissionChecker
from apartment_hunt.views.project_views.create_renters_project_view import CreateRentersProjectView
from apartment_hunt.views.project_views.delete_housing_project_view import DeleteHousingProjectView
from apartment_hunt.views.project_views.get_housing_project_view import GetHousingProjectView
from apartment_hunt.views.project_views.list_project_members_view import ListProjectMembersView
from apartment_hunt.views.project_views.paginate_renters_projects_view import PaginateRentersProjectsView
from apartment_hunt.views.project_views.set_housing_project_status_view import (
    FinishHousingProjectView,
    ReopenHousingProjectView,
)
from apartment_hunt.views.project_views.share_housing_project_view import ShareHousingProjectView
from apartment_hunt.views.project_views.unshare_housing_project_view import UnshareHousingProjectView
from apartment_hunt.views.project_views.update_housing_project_view import UpdateHousingProjectView
from apartment_hunt.views.renter_views.create_renter_view import CreateRenterView
from apartment_hunt.views.renter_views.delete_renter_view import DeleteRenterView
from apartment_hunt.views.renter_views.get_renter_view import GetRenterView
from apartment_hunt.views.renter_views.paginate_renters_view import PaginateRentersView
from apartment_hunt.views.renter_views.update_renter_view import UpdateRenterView
from common.django_utils.api_router_creator import ApiRouterCreator

# Renters CRM sub-app of Home Sweet Home. Shares the apartment_hunt app but has
# its own permission; projects reuse the HousingProject machinery (app=renters_crm).
api, router = ApiRouterCreator.create_api_and_router('renters-crm', RentersCrmPermissionChecker())

# --- Projects ---
PaginateRentersProjectsView.register_get(router, 'projects/')
CreateRentersProjectView.register_post(router, 'projects/')
GetHousingProjectView.register_get(router, 'projects/{int:object_id}/')
UpdateHousingProjectView.register_patch_by_id(router, prefix='projects')
DeleteHousingProjectView.register_delete_by_id(router, prefix='projects')
ShareHousingProjectView.register_post(router, 'projects/{int:object_id}/share/')
UnshareHousingProjectView.register_post(router, 'projects/{int:object_id}/unshare/')
ListProjectMembersView.register_get(router, 'projects/{int:object_id}/members/')
FinishHousingProjectView.register_post(router, 'projects/{int:object_id}/finish/')
ReopenHousingProjectView.register_post(router, 'projects/{int:object_id}/reopen/')

# --- Renters ---
PaginateRentersView.register_get(router, 'projects/{int:project_id}/renters/')
CreateRenterView.register_post(router, 'renters/')
GetRenterView.register_get(router, 'renters/{int:object_id}/')
UpdateRenterView.register_patch_by_id(router, prefix='renters')
DeleteRenterView.register_delete_by_id(router, prefix='renters')
