import requests
from requests.adapters import HTTPAdapter

try:
    from urllib3.util.retry import Retry
except ImportError:  # pragma: no cover - fallback for older environments
    from requests.packages.urllib3.util.retry import Retry


def _build_session():
    """
    Общая сессия requests с ретраями на нестабильных ответах стенда.

    """
    session = requests.Session()

    retry_kwargs = dict(
        total=3,
        backoff_factor=1,  # пауза между попытками: 1s, 2s, 4s
        status_forcelist=[500, 502, 503, 504],
        raise_on_status=False,
    )

    try:
        # urllib3 >= 2.0
        retry_strategy = Retry(allowed_methods=["GET", "POST", "PUT", "DELETE"], **retry_kwargs)
    except TypeError:
        # urllib3 < 2.0
        retry_strategy = Retry(method_whitelist=["GET", "POST", "PUT", "DELETE"], **retry_kwargs)

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    return session


session = _build_session()
