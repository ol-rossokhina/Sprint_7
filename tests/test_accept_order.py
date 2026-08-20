import allure
from utils.http_client import session as requests

from utils.constants import (
    BASE_URL,
    ORDERS_ACCEPT_URL,
    ORDERS_ACCEPT_MISSING_FIELDS_MESSAGE,
    ORDERS_ACCEPT_ORDER_NOT_FOUND_MESSAGE,
    ORDERS_ACCEPT_COURIER_NOT_FOUND_MESSAGE,
)


@allure.feature("Заказ")
@allure.story("Принятие заказа курьером")
class TestAcceptOrder:
    """Тесты ручки PUT /api/v1/orders/accept/:id — принятие заказа курьером."""

    @allure.title("Курьер может принять заказ")
    def test_order_can_be_accepted(self, courier_id, created_order_with_id):
        _, _, order_id = created_order_with_id

        with allure.step("Принять заказ курьером"):
            response = requests.put(
                f"{BASE_URL}{ORDERS_ACCEPT_URL}/{order_id}",
                params={"courierId": courier_id},
            )

        with allure.step("Проверить код ответа 200"):
            assert response.status_code == 200

        with allure.step("Проверить тело ответа {'ok': True}"):
            assert response.json() == {"ok": True}

    @allure.title("Нельзя принять заказ без id курьера")
    def test_accept_order_without_courier_id_returns_error(self, created_order_with_id):
        _, _, order_id = created_order_with_id

        with allure.step("Отправить запрос на принятие заказа без courierId"):
            response = requests.put(f"{BASE_URL}{ORDERS_ACCEPT_URL}/{order_id}")

        with allure.step("Проверить код ответа 400"):
            assert response.status_code == 400

        with allure.step("Проверить текст сообщения об ошибке"):
            assert response.json()["message"] == ORDERS_ACCEPT_MISSING_FIELDS_MESSAGE

    @allure.title("Нельзя принять заказ с несуществующим id курьера")
    def test_accept_order_with_invalid_courier_id_returns_error(self, created_order_with_id):
        _, _, order_id = created_order_with_id
        invalid_courier_id = 999999999

        with allure.step("Отправить запрос на принятие заказа с несуществующим courierId"):
            response = requests.put(
                f"{BASE_URL}{ORDERS_ACCEPT_URL}/{order_id}",
                params={"courierId": invalid_courier_id},
            )

        with allure.step("Проверить код ответа 404"):
            assert response.status_code == 404

        with allure.step("Проверить текст сообщения об ошибке"):
            assert response.json()["message"] == ORDERS_ACCEPT_COURIER_NOT_FOUND_MESSAGE

    @allure.title("Нельзя принять заказ без id заказа")
    def test_accept_order_without_order_id_returns_error(self, courier_id):
        """
        id заказа передаётся как часть пути (/orders/accept/:id), а не отдельным полем.
        При пустом сегменте пути запрос не попадает под маршрут API и роутер
        отвечает 404 (маршрут не найден), а не 400 валидации на уровне бизнес-логики.
        """
        with allure.step("Отправить запрос на принятие заказа без id в пути"):
            response = requests.put(
                f"{BASE_URL}{ORDERS_ACCEPT_URL}/",
                params={"courierId": courier_id},
            )

        with allure.step("Проверить код ответа 404"):
            assert response.status_code == 404

    @allure.title("Нельзя принять заказ с несуществующим id заказа")
    def test_accept_order_with_invalid_order_id_returns_error(self, courier_id):
        invalid_order_id = 999999999

        with allure.step("Отправить запрос на принятие несуществующего заказа"):
            response = requests.put(
                f"{BASE_URL}{ORDERS_ACCEPT_URL}/{invalid_order_id}",
                params={"courierId": courier_id},
            )

        with allure.step("Проверить код ответа 404"):
            assert response.status_code == 404

        with allure.step("Проверить текст сообщения об ошибке"):
            assert response.json()["message"] == ORDERS_ACCEPT_ORDER_NOT_FOUND_MESSAGE
