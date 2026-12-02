"""Изолированный запуск тестов без PostgreSQL, SMTP, RabbitMQ и CV-сервисов."""

import os
import tempfile
from .settings import *

SECRET_KEY = "test-only-key-for-local-checks"
DEBUG = False
ALLOWED_HOSTS = ["testserver", "localhost"]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_BROKER_URL = "memory://"
_test_media = tempfile.TemporaryDirectory(prefix="platform-tests-")
MEDIA_ROOT = _test_media.name
os.environ.setdefault("SKIP_API_TESTS", "1")
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
