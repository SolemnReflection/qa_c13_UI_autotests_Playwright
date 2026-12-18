import importlib.util
from pathlib import Path

import pytest
from playwright.sync_api import Page

# Настройки берём из playwright.config.py. Имя файла содержит точку,
# поэтому загружаем его явно.
_config_path = Path(__file__).parent / "playwright.config.py"
_spec = importlib.util.spec_from_file_location("playwright_config", _config_path)
playwright_config = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(playwright_config)

SCREENSHOT_DIR = Path("screenshots")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, **playwright_config.pytest_playwright_context_args()}


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {**browser_type_launch_args, **playwright_config.pytest_playwright_browser_launch_args()}


@pytest.fixture
def page(context, request) -> Page:
    page = context.new_page()

    yield page

    # Скриншот сохраняем только если тест упал на этапе выполнения
    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        SCREENSHOT_DIR.mkdir(exist_ok=True)
        page.screenshot(path=SCREENSHOT_DIR / f"{request.node.name}.png", full_page=True)

    page.close()


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
