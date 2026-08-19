import allure
from utils.http_client import session as requests

from utils.constants import BASE_URL, ORDERS_URL


@allure.feature("Заказ")
@allure.story("Получение списка заказов")
class TestGetOrdersList:
    """Тесты ручки GET /api/v1/orders — получение списка заказов."""

    @allure.title("В ответе возвращается список заказов")
    def test_orders_list_is_returned(self, created_order):
        data, create_response = created_order
        with allure.step("Убедиться, что заказ создан"):
            assert create_response.status_code == 201

        with allure.step("Запросить список заказов"):
            response = requests.get(BASE_URL + ORDERS_URL)

        with allure.step("Проверить код ответа 200"):
            assert response.status_code == 200

        with allure.step("Проверить, что тело ответа содержит непустой список orders"):
            body = response.json()
            assert "orders" in body
            assert isinstance(body["orders"], list)
            assert len(body["orders"]) > 0
