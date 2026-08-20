import allure
from utils.http_client import session as requests
import pytest

from utils.constants import (
    BASE_URL,
    COURIER_URL,
    COURIER_LOGIN_URL,
    COURIER_CREATE_MISSING_FIELDS_MESSAGE,
    COURIER_LOGIN_ALREADY_USED_MESSAGE,
)
from utils.generators import get_random_courier


@allure.feature("Курьер")
@allure.story("Создание курьера")
class TestCreateCourier:
    """Тесты ручки POST /api/v1/courier — создание курьера."""

    @allure.title("Можно создать курьера")
    def test_courier_can_be_created(self):
        with allure.step("Сформировать данные курьера"):
            courier_data = get_random_courier()

        with allure.step("Отправить запрос на создание курьера"):
            response = requests.post(BASE_URL + COURIER_URL, json=courier_data)

        try:
            with allure.step("Проверить код ответа 201"):
                assert response.status_code == 201

            with allure.step("Проверить тело ответа {'ok': True}"):
                assert response.json() == {"ok": True}
        finally:
            with allure.step("Удалить созданного курьера"):
                login_response = requests.post(
                    BASE_URL + COURIER_LOGIN_URL,
                    json={"login": courier_data["login"], "password": courier_data["password"]},
                )
                if login_response.status_code == 200 and "id" in login_response.json():
                    courier_id = login_response.json()["id"]
                    requests.delete(f"{BASE_URL}{COURIER_URL}/{courier_id}")

    @allure.title("Нельзя создать двух одинаковых курьеров")
    def test_cannot_create_two_identical_couriers(self, created_courier):
        data, _ = created_courier

        with allure.step("Повторно создать курьера с теми же данными"):
            second_response = requests.post(BASE_URL + COURIER_URL, json=data)

        with allure.step("Проверить код ответа 409"):
            assert second_response.status_code == 409

        with allure.step("Проверить текст сообщения об ошибке"):
            assert second_response.json()["message"] == COURIER_LOGIN_ALREADY_USED_MESSAGE

    @allure.title("Нельзя создать курьера с уже существующим логином")
    def test_create_courier_with_existing_login(self, created_courier):
        data, _ = created_courier

        duplicate_login_data = {
            "login": data["login"],
            "password": "another_password",
            "firstName": "another_name",
        }
        with allure.step("Создать курьера с тем же логином, но другими password/firstName"):
            response = requests.post(BASE_URL + COURIER_URL, json=duplicate_login_data)

        with allure.step("Проверить код ответа 409"):
            assert response.status_code == 409

        with allure.step("Проверить текст сообщения об ошибке"):
            assert response.json()["message"] == COURIER_LOGIN_ALREADY_USED_MESSAGE

    @allure.title("Нельзя создать курьера без обязательного поля '{missing_field}'")
    @pytest.mark.parametrize("missing_field", ["login", "password"])
    def test_create_courier_without_required_field_returns_error(self, missing_field):
        """
        login и password обязательны: без них курьер не создаётся,
        поэтому чистить за собой тут нечего — запрос гарантированно падает с 400.
        """
        with allure.step("Сформировать данные курьера"):
            courier_data = get_random_courier()

        with allure.step(f"Удалить обязательное поле '{missing_field}' из тела запроса"):
            del courier_data[missing_field]

        with allure.step("Отправить запрос на создание курьера"):
            response = requests.post(BASE_URL + COURIER_URL, json=courier_data)

        with allure.step("Проверить код ответа 400"):
            assert response.status_code == 400

        with allure.step("Проверить текст сообщения об ошибке"):
            assert response.json()["message"] == COURIER_CREATE_MISSING_FIELDS_MESSAGE

    @allure.title("Курьер может быть создан без необязательного поля firstName")
    def test_courier_can_be_created_without_first_name(self):
        """
        firstName, в отличие от login/password, необязательное поле:
        сервер успешно создаёт курьера и без него.
        Курьер создаётся напрямую (без фикстуры created_courier), поэтому
        удаляем его вручную в finally, чтобы не оставить данные на сервере.
        """
        with allure.step("Сформировать данные курьера без firstName"):
            courier_data = get_random_courier()
            del courier_data["firstName"]

        with allure.step("Отправить запрос на создание курьера"):
            response = requests.post(BASE_URL + COURIER_URL, json=courier_data)
        try:
            with allure.step("Проверить код ответа 201"):
                assert response.status_code == 201
            with allure.step("Проверить тело ответа {'ok': True}"):
                assert response.json() == {"ok": True}
        finally:
            with allure.step("Удалить созданного курьера"):
                login_response = requests.post(
                    BASE_URL + COURIER_LOGIN_URL,
                    json={"login": courier_data["login"], "password": courier_data["password"]},
                )
                if login_response.status_code == 200 and "id" in login_response.json():
                    courier_id = login_response.json()["id"]
                    requests.delete(f"{BASE_URL}{COURIER_URL}/{courier_id}")
