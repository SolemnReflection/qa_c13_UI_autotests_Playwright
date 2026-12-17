import os

import pytest
from dotenv import load_dotenv
from playwright.sync_api import Page, expect

load_dotenv()

ORDER_URL = os.getenv("BASE_URL", "https://qa-scooter.praktikum-services.ru").rstrip("/") + "/order"

VALID_NAME = "Иван"
VALID_SURNAME = "Петров"
VALID_ADDRESS = "ул. Лесная, 10"
VALID_METRO = "Лубянка"
VALID_PHONE = "+79990000000"
INVALID_PHONE = "123"

NAME_ERROR = "Введите корректное имя"
PHONE_ERROR = "Введите корректный номер"
SUCCESS_MESSAGE = "Заказ оформлен"


def fill_first_step(page: Page, name=VALID_NAME, surname=VALID_SURNAME,
                    address=VALID_ADDRESS, metro=VALID_METRO, phone=VALID_PHONE):
    """Заполняет первый шаг формы «Для кого самокат» и переходит ко второму."""
    page.goto(ORDER_URL)
    if name:
        page.get_by_role("textbox", name="* Имя").fill(name)
    if surname:
        page.get_by_role("textbox", name="* Фамилия").fill(surname)
    if address:
        page.get_by_role("textbox", name="* Адрес: куда привезти заказ").fill(address)
    if metro:
        # Список станций подгружается с сервера после ввода, ждём этот ответ явно
        station_input = page.get_by_role("textbox", name="* Станция метро")
        with page.expect_response(lambda r: "stations/search" in r.url):
            station_input.fill(metro)
        page.get_by_role("button", name=metro, exact=True).click()
    if phone:
        page.get_by_role("textbox", name="* Телефон: на него позвонит курьер").fill(phone)
    page.get_by_role("button", name="Далее").click()


def fill_second_step(page: Page):
    """Заполняет второй шаг «Про аренду» минимально необходимыми данными."""
    page.get_by_role("textbox", name="* Когда привезти самокат").click()
    page.locator(".react-datepicker__day--018:not(.react-datepicker__day--outside-month)").first.click()
    page.locator(".Dropdown-control").first.click()
    page.locator(".Dropdown-option").first.click()
    page.locator("#black").check()


@pytest.mark.xfail(
    reason="Известный дефект: сайт не отправляет заказ после нажатия «Да», окно подтверждения остаётся открытым",
    strict=True,
)
def test_successful_order(page: Page):
    fill_first_step(page)
    fill_second_step(page)

    # На странице две кнопки «Заказать»: в шапке и в форме. Нужна кнопка формы.
    page.get_by_role("button", name="Заказать", exact=True).last.click()
    page.get_by_role("button", name="Да", exact=True).click()

    expect(page.get_by_text(SUCCESS_MESSAGE)).to_be_visible()


def test_empty_required_field_shows_error(page: Page):
    # Станция метро здесь не нужна: проверяем ошибку поля «Имя»
    fill_first_step(page, name="", metro=None)

    expect(page.get_by_text(NAME_ERROR)).to_be_visible()


def test_invalid_phone_format_shows_error(page: Page):
    # Станция метро здесь не нужна: проверяем ошибку поля «Телефон»
    fill_first_step(page, phone=INVALID_PHONE, metro=None)

    expect(page.get_by_text(PHONE_ERROR)).to_be_visible()
