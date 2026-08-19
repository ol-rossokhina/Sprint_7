import random
import string

import requests

from utils.constants import BASE_URL, COURIER_URL


def generate_random_string(length=10):
    """Генерирует строку, состоящую только из букв нижнего регистра."""
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for _ in range(length))


def get_random_courier():
    """Возвращает словарь с данными нового уникального курьера (login/password/firstName)."""
    return {
        "login": generate_random_string(10),
        "password": generate_random_string(10),
        "firstName": generate_random_string(10),
    }


def get_random_order(color=None):
    """
    Возвращает словарь с данными нового заказа.
    color: None - поле color не добавляется в тело запроса;
           [] или список цветов - будет добавлен как есть.
    """
    order = {
        "firstName": generate_random_string(8),
        "lastName": generate_random_string(8),
        "address": f"Москва, ул. Тестовая, {random.randint(1, 200)}",
        "metroStation": str(random.randint(1, 50)),
        "phone": "+7" + ''.join(random.choice(string.digits) for _ in range(10)),
        "rentTime": random.randint(1, 7),
        "deliveryDate": "2026-09-01",
        "comment": "Комментарий для автотеста",
    }
    if color is not None:
        order["color"] = color
    return order


def register_new_courier_and_return_login_password():
    """
    Метод регистрации нового курьера, возвращает список из [login, password, firstName].
    Если регистрация не удалась, возвращает пустой список.
    """

    def generate_random_string(length):
        letters = string.ascii_lowercase
        random_string = ''.join(random.choice(letters) for i in range(length))
        return random_string

    login_pass = []

    login = generate_random_string(10)
    password = generate_random_string(10)
    first_name = generate_random_string(10)

    payload = {
        "login": login,
        "password": password,
        "firstName": first_name
    }

    response = requests.post(BASE_URL + COURIER_URL, data=payload)

    if response.status_code == 201:
        login_pass.append(login)
        login_pass.append(password)
        login_pass.append(first_name)

    return login_pass
