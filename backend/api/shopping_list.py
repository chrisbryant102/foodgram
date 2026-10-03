from django.utils import timezone


def render_shopping_list(products, recipes):
    """Формирует текст списка покупок."""
    return '\n'.join([
        f'Список покупок от {timezone.localdate():%d.%m.%Y}',
        '',
        'Продукты:',
        *[
            f'{number}. {product["ingredient__name"].capitalize()} — '
            f'{product["total"]} {product["ingredient__measurement_unit"]}'
            for number, product in enumerate(products, start=1)
        ],
        '',
        'Для рецептов:',
        *[
            f'{number}. {recipe.name} (автор: {recipe.author.username})'
            for number, recipe in enumerate(recipes, start=1)
        ],
    ])
