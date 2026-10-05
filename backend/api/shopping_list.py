from django.utils import timezone

PRODUCT_LINE = '{number}. {name} — {amount} {unit}'
RECIPE_LINE = '{number}. {name} (автор: {author}, теги: {tags})'


def render_shopping_list(products, recipes):
    """Формирует текст списка покупок."""
    return '\n'.join([
        f'Список покупок от {timezone.localdate():%d.%m.%Y}',
        '',
        'Продукты:',
        *[
            PRODUCT_LINE.format(
                number=number,
                name=product['ingredient__name'].capitalize(),
                amount=product['total'],
                unit=product['ingredient__measurement_unit'],
            )
            for number, product in enumerate(products, start=1)
        ],
        '',
        'Для рецептов:',
        *[
            RECIPE_LINE.format(
                number=number,
                name=recipe.name,
                author=recipe.author.username,
                tags=', '.join(tag.name for tag in recipe.tags.all()),
            )
            for number, recipe in enumerate(recipes, start=1)
        ],
    ])
