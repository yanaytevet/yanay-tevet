from apartment_hunt.enums.project_app import ProjectApp
from apartment_hunt.views.project_views.paginate_housing_projects_view import PaginateHousingProjectsView


class PaginateRentersProjectsView(PaginateHousingProjectsView):
    @classmethod
    def get_project_app(cls) -> ProjectApp:
        return ProjectApp.RENTERS_CRM
