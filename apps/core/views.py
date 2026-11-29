import logging

from django.db import connection
from django.db.utils import DatabaseError
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

logger = logging.getLogger(__name__)


def database_is_available() -> bool:
    """Проверяет, что база отвечает на простой запрос."""
    try:
        connection.ensure_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        logger.warning("Проверка состояния: база данных недоступна", exc_info=True)
        # Закрываем испорченное соединение, чтобы следующий запрос открыл новое.
        try:
            connection.close()
        except DatabaseError:
            pass
        return False
    return True


@require_GET
def home(request):
    return render(request, "core/home.html")


@never_cache
@require_GET
def health(request):
    """Проверка состояния сервера: 200, если база доступна, иначе 503."""
    db_ok = database_is_available()
    payload = {
        "status": "ok" if db_ok else "error",
        "database": "ok" if db_ok else "unavailable",
    }
    return JsonResponse(payload, status=200 if db_ok else 503)
