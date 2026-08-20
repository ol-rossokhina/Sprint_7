import time

from utils.http_client import session as requests
from utils.constants import (
    BASE_URL,
    COURIER_URL,
    COURIER_LOGIN_URL,
    ORDERS_TRACK_URL,
)


def login_courier(login, password):
    """Возвращает id курьера, либо None, если авторизоваться не удалось."""
    response = requests.post(BASE_URL + COURIER_LOGIN_URL, json={"login": login, "password": password})
    if response.status_code == 200 and "id" in response.json():
        return response.json()["id"]
    return None


def delete_courier_by_credentials(login, password):
    """Авторизуется под курьером и удаляет его, если он существует."""
    courier_id = login_courier(login, password)
    if courier_id is not None:
        requests.delete(f"{BASE_URL}{COURIER_URL}/{courier_id}")


def find_order_id_by_track(track, retries=5, delay=1):
    """
    Возвращает числовой id заказа по его track-номеру.
    Используется ручка GET /orders/track, которая отдаёт объект заказа
    с полем id напрямую — это надёжнее, чем постранично искать заказ
    в общем списке GET /orders (там могут быть тысячи чужих заказов).

    Сразу после создания заказ иногда ещё не проиндексирован на сервере,
    поэтому первый запрос может вернуть 404 — делаем несколько попыток
    с небольшой паузой перед тем, как сдаться.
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
