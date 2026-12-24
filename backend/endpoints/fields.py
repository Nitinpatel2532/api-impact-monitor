import json

from cryptography.fernet import Fernet
from django.conf import settings
from django.db import models


class EncryptedJSONField(models.TextField):
    """Works like a normal dict in Python, but is saved as encrypted text."""

    def get_prep_value(self, value):
        # Python -> database
        if value is None:
            return None
        text = json.dumps(value)
        return Fernet(settings.FIELD_ENCRYPTION_KEY).encrypt(text.encode()).decode()

    def from_db_value(self, value, expression, connection):
        # Database -> Python
        if value is None:
            return None
        text = Fernet(settings.FIELD_ENCRYPTION_KEY).decrypt(value.encode())
        return json.loads(text)
