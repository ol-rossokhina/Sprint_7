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
def courier_cleanup():
    """
    Постусловие для тестов, которые сами создают курьера в теле теста
    (например, тестируют саму ручку создания).
    Тест регистрирует логин/пароль созданного курьера через возвращаемую
    функцию, а фикстура удаляет его после теста — без try/finally в тесте.
    """
    credentials = {}

    def register(login, password):
        credentials["login"] = login
        credentials["password"] = password

    yield register

    if credentials:
        delete_courier_by_credentials(credentials["login"], credentials["password"])


@pytest.fixture
def created_courier():
    """
    Создаёт курьера на сервере перед тестом.
    После теста курьер удаляется (если ещё существует).
    Возвращает (courier_data, response создания).
    """
    courier_data = get_random_courier()
    response = requests.post(BASE_URL + COURIER_URL, json=courier_data)
    if response.status_code != 201:
        pytest.fail(
            f"Не удалось создать курьера для теста: "
            f"код {response.status_code}, тело {response.text}"
        )
    yield courier_data, response

    delete_courier_by_credentials(courier_data["login"], courier_data["password"])


@pytest.fixture
def courier_id(created_courier):
    """Создаёт курьера и возвращает его id (курьер уже авторизован)."""
    data, _ = created_courier
    courier_id = login_courier(data["login"], data["password"])
    if courier_id is None:
        pytest.fail(f"Не удалось авторизовать курьера '{data['login']}' для получения id")
    return login_courier(data["login"], data["password"])


@pytest.fixture
def order_cleanup():
    """
    Постусловие для тестов, которые сами создают заказ в теле теста
    (например, тестируют саму ручку создания).
    Тест регистрирует track созданного заказа через возвращаемую функцию,
    а фикстура отменяет заказ после теста — без try/finally в тесте.
    """
    tracks = []

    def register(track):
        if track is not None:
            tracks.append(track)

    yield register

    for track in tracks:
        requests.put(BASE_URL + ORDERS_CANCEL_URL, json={"track": track})


@pytest.fixture
def created_order():
    """
    Создаёт заказ перед тестом.
    После теста заказ отменяется, чтобы не засорять базу активными заказами.
    Возвращает (order_data, response создания).
    """
    order_data = get_random_order(color=["BLACK"])
    response = requests.post(BASE_URL + ORDERS_URL, json=order_data)
    if response.status_code != 201:
        pytest.fail(
            f"Не удалось создать заказ для теста: "
            f"код {response.status_code}, тело {response.text}"
        )
    yield order_data, response

    track = response.json().get("track")
    if track is not None:
        requests.put(BASE_URL + ORDERS_CANCEL_URL, json={"track": track})


@pytest.fixture
def created_order_with_id():
    """
    Создаёт заказ и находит его числовой id (нужен для принятия заказа).
    После теста заказ отменяется по track.
    Возвращает (order_data, track, order_id).
    """
    order_data = get_random_order(color=["BLACK"])
    response = requests.post(BASE_URL + ORDERS_URL, json=order_data)
    if response.status_code != 201:
        pytest.fail(
            f"Не удалось создать заказ для фикстуры created_order_with_id: "
            f"код {response.status_code}, тело {response.text}"
        )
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
