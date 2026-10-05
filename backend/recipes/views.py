from django.shortcuts import redirect
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny

from recipes.models import Recipe


@api_view(('GET',))
@permission_classes((AllowAny,))
def short_link_redirect(request, pk):
    """Перенаправляет короткую ссылку на страницу рецепта."""
    if not Recipe.objects.filter(pk=pk).exists():
        raise ValidationError(f'Рецепт с id={pk} не найден.')
    return redirect(f'/recipes/{pk}/')
