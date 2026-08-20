from utils.http_client import session as requests
import pytest

from utils.constants import (
    BASE_URL,
    COURIER_URL,
    ORDERS_URL,
    ORDERS_CANCEL_URL,
)
from utils.generators import get_random_courier, get_random_order
from utils.api_helpers import (
    login_courier,
    delete_courier_by_credentials,
    find_order_id_by_track,
)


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
    delete_courier_by_credentials(courier_data["login"], courier_data["password"])


@pytest.fixture
def courier_id(created_courier):
    """Создаёт курьера и возвращает его id (курьер уже авторизован)."""
    data, _ = created_courier
    return login_courier(data["login"], data["password"])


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
    order_id = find_order_id_by_track(track)

    if order_id is None:
        requests.put(BASE_URL + ORDERS_CANCEL_URL, json={"track": track})
        pytest.fail(
            f"Не удалось получить числовой id заказа по track={track} "
            f"через GET /orders/track — сервер не вернул поле order.id"
        )

    yield order_data, track, order_id

    requests.put(BASE_URL + ORDERS_CANCEL_URL, json={"track": track})
