BASE_URL = "https://qa-scooter.education-services.ru"

COURIER_URL = "/api/v1/courier"
COURIER_LOGIN_URL = "/api/v1/courier/login"

ORDERS_URL = "/api/v1/orders"
ORDERS_TRACK_URL = "/api/v1/orders/track"
ORDERS_ACCEPT_URL = "/api/v1/orders/accept"
ORDERS_CANCEL_URL = "/api/v1/orders/cancel"

# Тексты ошибок (из документации API) — используются для точных проверок сообщений
COURIER_LOGIN_MISSING_FIELDS_MESSAGE = "Недостаточно данных для входа"
COURIER_LOGIN_NOT_FOUND_MESSAGE = "Учетная запись не найдена"
COURIER_CREATE_MISSING_FIELDS_MESSAGE = "Недостаточно данных для создания учетной записи"
COURIER_LOGIN_ALREADY_USED_MESSAGE = "Этот логин уже используется"
COURIER_DELETE_NOT_FOUND_MESSAGE = "Курьера с таким id нет."
ORDERS_ACCEPT_MISSING_FIELDS_MESSAGE = "Недостаточно данных для поиска"
ORDERS_ACCEPT_ORDER_NOT_FOUND_MESSAGE = "Заказа с таким id не существует"
ORDERS_ACCEPT_COURIER_NOT_FOUND_MESSAGE = "Курьера с таким id не существует"
ORDERS_TRACK_MISSING_FIELD_MESSAGE = "Недостаточно данных для поиска"
ORDERS_TRACK_NOT_FOUND_MESSAGE = "Заказ не найден"
