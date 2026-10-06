import re

from django.core.exceptions import ValidationError

USERNAME_ALLOWED_PATTERN = r'[\w.@+-]'
WRONG_SYMBOLS_MESSAGE = 'Недопустимые символы в нике: {}'


def validate_username(username):
    """Проверяет ник по регулярке из спецификации."""
    wrong_symbols = re.sub(USERNAME_ALLOWED_PATTERN, '', username)
    if wrong_symbols:
        raise ValidationError(
            WRONG_SYMBOLS_MESSAGE.format(''.join(set(wrong_symbols)))
        )
    return username
