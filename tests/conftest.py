import time

from utils.http_client import session as requests
import pytest

from utils.constants import (
    BASE_URL,
    COURIER_URL,
    COURIER_LOGIN_URL,
    ORDERS_URL,
    ORDERS_CANCEL_URL,
    ORDERS_TRACK_URL,
)
from utils.generators import get_random_courier, get_random_order


def _login_courier(login, password):
    """Возвращает id курьера, либо None, если авторизоваться не удалось."""
    response = requests.post(BASE_URL + COURIER_LOGIN_URL, json={"login": login, "password": password})
    if response.status_code == 200 and "id" in response.json():
        return response.json()["id"]
    return None


def _delete_courier_by_credentials(login, password):
    courier_id = _login_courier(login, password)
    if courier_id is not None:
        requests.delete(f"{BASE_URL}{COURIER_URL}/{courier_id}")


@pytest.fixture
def courier_data():
    """Данные нового курьера (без регистрации на сервере)."""
    return get_random_courier()


@pytest.fixture
def created_courier(courier_data):
    """
    Создаёт курьера на сервере перед тестом.
    После теста курьер удаляется (если ещё существует).
    Возвращает (courier_data, response создания).
    """
    response = requests.post(BASE_URL + COURIER_URL, json=courier_data)
    yield courier_data, response
    _delete_courier_by_credentials(courier_data["login"], courier_data["password"])


@pytest.fixture
def courier_id(created_courier):
    """Создаёт курьера и возвращает его id (курьер уже авторизован)."""
    data, _ = created_courier
    courier_id = _login_courier(data["login"], data["password"])
    return courier_id


@pytest.fixture
def order_data():
    """Данные нового заказа со случайным цветом по умолчанию."""
    return get_random_order(color=["BLACK"])


@pytest.fixture
def created_order(order_data):
    """
    Создаёт заказ перед тестом.
    После теста заказ отменяется, чтобы не засорять базу активными заказами.
    Возвращает (order_data, response создания).
    """
    response = requests.post(BASE_URL + ORDERS_URL, json=order_data)
    yield order_data, response
    if response.status_code == 201 and "track" in response.json():
        track = response.json()["track"]
        requests.put(BASE_URL + ORDERS_CANCEL_URL, json={"track": track})


def _find_order_id_by_track(track, retries=5, delay=1):
    """
    Возвращает числовой id заказа по его track-номеру.
    Используется ручка GET /orders/track, которая отдаёт объект заказа
    с полем id напрямую.

    Сразу после создания заказ иногда ещё не проиндексирован на сервере,
    поэтому первый запрос может вернуть 404 — делаем несколько попыток
    с небольшой паузой.
    """
    for attempt in range(retries):
        response = requests.get(BASE_URL + ORDERS_TRACK_URL, params={"t": track})
        if response.status_code == 200:
            order_id = response.json().get("order", {}).get("id")
            if order_id is not None:
                return order_id
        if attempt < retries - 1:
            time.sleep(delay)
    return None


@pytest.fixture
def created_order_with_id(order_data):
    """
    Создаёт заказ и находит его числовой id (нужен для принятия заказа).
    После теста заказ отменяется по track.
    Возвращает (order_data, track, order_id).
    """
    response = requests.post(BASE_URL + ORDERS_URL, json=order_data)
    assert response.status_code == 201
    track = response.json()["track"]
    order_id = _find_order_id_by_track(track)

    if order_id is None:
        requests.put(BASE_URL + ORDERS_CANCEL_URL, json={"track": track})
        pytest.fail(
            f"Не удалось получить числовой id заказа по track={track} "
            f"через GET {ORDERS_TRACK_URL} — сервер не вернул поле order.id"
        )

    yield order_data, track, order_id

    requests.put(BASE_URL + ORDERS_CANCEL_URL, json={"track": track})
