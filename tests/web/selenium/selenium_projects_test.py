import pytest

from src.web.selenium.selenium_application import SeleniumApplication
from tests.fixtures.infrastructure_handler import DEFAULT_PROJ_CLASSIC

search_project_data = [
    pytest.param(DEFAULT_PROJ_CLASSIC, id="search_project_by_full_name"),
    pytest.param("Cl", id="search_project_by_first_two_characters_upper_case"),
]


# create_multiple_projects prepares test data (via the Playwright fixtures) and removes it
# afterwards: the free plan account has no permanent projects to search for
@pytest.mark.regression
@pytest.mark.parametrize("search_value", search_project_data)
def test_project_search(
    create_multiple_projects, selenium_logged_app: SeleniumApplication, search_value
):
    (
        selenium_logged_app.projects_page.is_loaded()
        .is_project_list_loaded()
        .search_project(search_value)
        .verify_found_project_titles_correct(search_value)
    )
