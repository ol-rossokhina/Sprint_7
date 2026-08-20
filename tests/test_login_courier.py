import allure
from utils.http_client import session as requests
import pytest

from utils.constants import BASE_URL, COURIER_LOGIN_URL
from utils.generators import get_random_courier


@allure.feature("Курьер")
@allure.story("Логин курьера")
class TestLoginCourier:
    """Тесты ручки POST /api/v1/courier/login — авторизация курьера."""

    @allure.title("Курьер может авторизоваться")
    def test_courier_can_login(self, created_courier):
        data, create_response = created_courier
        with allure.step("Убедиться, что курьер создан"):
            assert create_response.status_code == 201

        with allure.step("Авторизоваться с валидными логином и паролем"):
            response = requests.post(
                BASE_URL + COURIER_LOGIN_URL,
                json={"login": data["login"], "password": data["password"]},
            )

        with allure.step("Проверить код ответа 200"):
            assert response.status_code == 200

        with allure.step("Проверить наличие id в теле ответа"):
            assert "id" in response.json()

    @allure.title("Нельзя авторизоваться без поля login")
    def test_login_without_login_returns_error(self, created_courier):
        data, create_response = created_courier
        with allure.step("Убедиться, что курьер создан"):
            assert create_response.status_code == 201

        credentials = {"password": data["password"]}

        with allure.step("Отправить запрос на авторизацию без поля login"):
            response = requests.post(BASE_URL + COURIER_LOGIN_URL, json=credentials)

        with allure.step("Проверить код ответа 400"):
            assert response.status_code == 400

        with allure.step("Проверить наличие сообщения об ошибке в теле ответа"):
            assert "message" in response.json()

    @allure.title("Нельзя авторизоваться без поля password")
    @pytest.mark.xfail(
        reason=(
            "Баг сервера: при логине без поля password сервер "
            "вместо валидационного 400 стабильно отвечает 504 Gateway Timeout "
            "Тест зафиксирован в ожидаемом (по документации) виде, чтобы бага была видна "
            "и тест сразу пожелтел бы, если поведение сервера исправят."
        ),
        strict=False,
    )
    def test_login_without_password_returns_error(self, created_courier):
        data, create_response = created_courier
        with allure.step("Убедиться, что курьер создан"):
            assert create_response.status_code == 201

        credentials = {"login": data["login"]}

        with allure.step("Отправить запрос на авторизацию без поля password"):
            response = requests.post(BASE_URL + COURIER_LOGIN_URL, json=credentials)

        with allure.step("Проверить код ответа 400"):
            assert response.status_code == 400

        with allure.step("Проверить наличие сообщения об ошибке в теле ответа"):
            assert "message" in response.json()

    @allure.title("Нельзя авторизоваться с неверным паролем")
    def test_login_with_wrong_password(self, created_courier):
        data, create_response = created_courier
        with allure.step("Убедиться, что курьер создан"):
            assert create_response.status_code == 201

        with allure.step("Отправить запрос на авторизацию с неверным паролем"):
            response = requests.post(
                BASE_URL + COURIER_LOGIN_URL,
                json={"login": data["login"], "password": "wrong_password"},
            )

        with allure.step("Проверить код ответа 404"):
            assert response.status_code == 404

        with allure.step("Проверить наличие сообщения об ошибке в теле ответа"):
            assert "message" in response.json()

    @allure.title("Нельзя авторизоваться с неверным логином")
    def test_login_with_wrong_login(self, created_courier):
        data, create_response = created_courier
        with allure.step("Убедиться, что курьер создан"):
            assert create_response.status_code == 201

        with allure.step("Отправить запрос на авторизацию с неверным логином"):
            response = requests.post(
                BASE_URL + COURIER_LOGIN_URL,
                json={"login": "wrong_login", "password": data["password"]},
            )

        with allure.step("Проверить код ответа 404"):
            assert response.status_code == 404

        with allure.step("Проверить наличие сообщения об ошибке в теле ответа"):
            assert "message" in response.json()

    @allure.title("Нельзя авторизоваться под несуществующим пользователем")
    def test_login_with_nonexistent_courier(self):
        with allure.step("Сформировать данные незарегистрированного курьера"):
            courier_data = get_random_courier()

        with allure.step("Отправить запрос на авторизацию незарегистрированным курьером"):
            response = requests.post(
                BASE_URL + COURIER_LOGIN_URL,
                json={"login": courier_data["login"], "password": courier_data["password"]},
            )

        with allure.step("Проверить код ответа 404"):
            assert response.status_code == 404

        with allure.step("Проверить наличие сообщения об ошибке в теле ответа"):
            assert "message" in response.json()
