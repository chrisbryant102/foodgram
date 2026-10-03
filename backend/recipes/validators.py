import re

from django.core.exceptions import ValidationError

USERNAME_ALLOWED_PATTERN = r'[\w.@+-]'


def validate_username(username):
    """Проверяет ник по регулярке из спецификации."""
    wrong_symbols = sorted(set(re.sub(USERNAME_ALLOWED_PATTERN, '', username)))
    if wrong_symbols:
        raise ValidationError(
            f'Недопустимые символы в нике: {"".join(wrong_symbols)}'
        )
    return username
