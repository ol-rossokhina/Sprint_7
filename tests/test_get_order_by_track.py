import allure
from utils.http_client import session as requests

from utils.constants import BASE_URL, ORDERS_TRACK_URL


@allure.feature("Заказ")
@allure.story("Получение заказа по трек-номеру")
class TestGetOrderByTrack:
    """Тесты ручки GET /api/v1/orders/track — получение заказа по трек-номеру."""

    @allure.title("Заказ можно найти по трек-номеру")
    def test_order_can_be_found_by_track(self, created_order):
        data, create_response = created_order
        with allure.step("Убедиться, что заказ создан"):
            track = create_response.json()["track"]

        with allure.step("Запросить заказ по track"):
            response = requests.get(BASE_URL + ORDERS_TRACK_URL, params={"t": track})

        with allure.step("Проверить код ответа 200"):
            assert response.status_code == 200

        with allure.step("Проверить, что тело ответа содержит объект заказа с нужным track"):
            body = response.json()
            assert "order" in body
            assert body["order"]["track"] == track

    @allure.title("Нельзя получить заказ без указания track")
    def test_get_order_without_track_returns_error(self):
        with allure.step("Отправить запрос без параметра t"):
            response = requests.get(BASE_URL + ORDERS_TRACK_URL)

        with allure.step("Проверить код ответа 400"):
            assert response.status_code == 400

        with allure.step("Проверить наличие сообщения об ошибке в теле ответа"):
            assert "message" in response.json()

    @allure.title("Нельзя получить заказ с несуществующим track")
    def test_get_order_with_nonexistent_track_returns_error(self):
        nonexistent_track = 999999999

        with allure.step("Отправить запрос с несуществующим track"):
            response = requests.get(BASE_URL + ORDERS_TRACK_URL, params={"t": nonexistent_track})

        with allure.step("Проверить код ответа 404"):
            assert response.status_code == 404

        with allure.step("Проверить наличие сообщения об ошибке в теле ответа"):
            assert "message" in response.json()
