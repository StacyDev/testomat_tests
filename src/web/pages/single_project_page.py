from __future__ import annotations

import allure
from playwright.sync_api import Locator, Page, expect

from src.web.components.side_bar import SideBar
from src.web.pages.projects_page import ProjectsPage


class SingleProjectPage:
    def __init__(self, page: Page):
        self.page = page
        self.side_bar = SideBar(page)
        self._loc_empty_proj_title_lbl = self.page.locator(".getting-started-title")
        self._loc_proj_settings_menu = self.page.locator(".md-icon-cog")
        self._loc_admin_btn = self.page.locator(".red-btn", has_text="Administration")
        self._loc_delete_proj_btn = self.page.locator(".red-btn", has_text="Delete Project")
        # in-app confirmation modals (they replaced native browser dialogs)
        self._loc_modal_confirm_btn = self.page.get_by_role("button", name="Confirm", exact=True)
        self._loc_modal_delete_btn = self.page.get_by_role("button", name="Delete", exact=True)
        self._loc_expand_menu_btn = self.page.locator("button.btn-open")
        self._loc_logo_img = self.page.locator(".logo-full")
        self._loc_new_test_suite_inp = self.page.locator("input[placeholder='First Suite']")
        self._loc_new_test_suite_btn = self.page.get_by_role("button", name="Suite")
        self._loc_non_empty_project_title_lbl = self.page.locator(".breadcrumbs-page>.ember-view")

    @allure.step
    def open_by_id(self, project_id: int) -> SingleProjectPage:  # noqa: F821
        self.page.goto(f"/projects/{project_id}")
        return self

    @allure.step
    def is_loaded(self) -> SingleProjectPage:  # noqa: F821
        # self.page.pause()
        self.side_bar.is_loaded()
        expect(self._loc_expand_menu_btn).to_be_visible()
        return self

    @allure.step
    def open_project_settings(self) -> SingleProjectPage:  # noqa: F821
        (self.side_bar.expand_menu().click_settings())
        return self

    @allure.step
    def trigger_and_confirm_project_delete(self) -> ProjectsPage:
        # Administration -> "Unlock the danger zone?" Confirm -> Delete Project -> Delete
        self._loc_admin_btn.click()
        self._loc_modal_confirm_btn.click()
        self._loc_delete_proj_btn.click()
        self._loc_modal_delete_btn.click()
        # the app redirects to the projects list after deletion
        return ProjectsPage(self.page).is_loaded()

    @allure.step
    def return_to_projects_list(self) -> ProjectsPage:
        (self.side_bar.expand_menu().click_testomat_logo())
        return ProjectsPage(self.page)

    @allure.step
    def get_empty_project_title_locator(self) -> Locator:
        return self._loc_empty_proj_title_lbl

    @allure.step
    def get_project_title_locator(self) -> Locator:
        return self._loc_non_empty_project_title_lbl
