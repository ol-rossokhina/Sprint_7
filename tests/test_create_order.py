import allure
from utils.http_client import session as requests
import pytest

from utils.constants import BASE_URL, ORDERS_URL, ORDERS_CANCEL_URL
from utils.generators import get_random_order


@allure.feature("Заказ")
@allure.story("Создание заказа")
class TestCreateOrder:
    """Тесты ручки POST /api/v1/orders — создание заказа."""

    @allure.title("Заказ создаётся с цветом: {color}")
    @pytest.mark.parametrize(
        "color",
        [
            ["BLACK"],
            ["GREY"],
            ["BLACK", "GREY"],
            None,
        ],
        ids=["color_black", "color_grey", "color_black_and_grey", "color_not_specified"],
    )
    def test_order_can_be_created_with_any_color_combination(self, color):
        with allure.step(f"Сформировать данные заказа с цветом: {color}"):
            order_data = get_random_order(color=color)

        with allure.step("Отправить запрос на создание заказа"):
            response = requests.post(BASE_URL + ORDERS_URL, json=order_data)

        try:
            with allure.step("Проверить код ответа 201"):
                assert response.status_code == 201
            with allure.step("Проверить наличие track в теле ответа"):
                assert "track" in response.json()
        finally:
            if response.status_code == 201 and "track" in response.json():
                with allure.step("Отменить созданный заказ"):
                    track = response.json()["track"]
                    requests.put(BASE_URL + ORDERS_CANCEL_URL, json={"track": track})
