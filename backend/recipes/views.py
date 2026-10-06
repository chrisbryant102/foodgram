from django.core.exceptions import BadRequest
from django.shortcuts import redirect

from recipes.models import Recipe


def short_link_redirect(request, pk):
    """Перенаправляет короткую ссылку на страницу рецепта."""
    if not Recipe.objects.filter(pk=pk).exists():
        raise BadRequest(f'Рецепт с id={pk} не найден.')
    return redirect(f'/recipes/{pk}/')
