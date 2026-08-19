import allure
from utils.http_client import session as requests

from utils.constants import BASE_URL, COURIER_URL


@allure.feature("Курьер")
@allure.story("Удаление курьера")
class TestDeleteCourier:
    """Тесты ручки DELETE /api/v1/courier/:id — удаление курьера."""

    @allure.title("Курьера можно удалить")
    def test_courier_can_be_deleted(self, courier_id):
        with allure.step("Убедиться, что курьер создан и авторизован"):
            assert courier_id is not None

        with allure.step("Удалить курьера по id"):
            response = requests.delete(f"{BASE_URL}{COURIER_URL}/{courier_id}")

        with allure.step("Проверить код ответа 200"):
            assert response.status_code == 200

        with allure.step("Проверить тело ответа {'ok': True}"):
            assert response.json() == {"ok": True}

    @allure.title("Нельзя удалить несуществующего курьера")
    def test_delete_nonexistent_courier_returns_error(self):
        nonexistent_id = 999999999

        with allure.step("Отправить запрос на удаление несуществующего id"):
            response = requests.delete(f"{BASE_URL}{COURIER_URL}/{nonexistent_id}")

        with allure.step("Проверить код ответа 404"):
            assert response.status_code == 404

        with allure.step("Проверить наличие сообщения об ошибке в теле ответа"):
            assert "message" in response.json()

    @allure.title("Нельзя удалить курьера без указания id")
    def test_delete_courier_without_id_returns_error(self):
        """
        id передаётся как часть пути (/courier/:id), а не отдельным полем.
        При пустом сегменте пути запрос не попадает под маршрут API,
        поэтому роутер отвечает 404 (маршрут не найден), а не 400 валидации.
        """
        with allure.step("Отправить запрос на удаление без id в пути"):
            response = requests.delete(f"{BASE_URL}{COURIER_URL}/")

        with allure.step("Проверить код ответа 404"):
            assert response.status_code == 404
