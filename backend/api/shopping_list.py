from django.utils import dateformat, timezone

HEADER = 'Список покупок от {date}'
PRODUCT_LINE = '{number}. {name} ({unit}) — {amount}'
RECIPE_LINE = '{number}. {name} (автор: {author}, теги: {tags})'


def render_shopping_list(products, recipes):
    """Формирует текст списка покупок."""
    return '\n'.join([
        HEADER.format(
            date=dateformat.format(timezone.localdate(), 'd E Y')
        ),
        '',
        'Продукты:',
        *[
            PRODUCT_LINE.format(
                number=number,
                name=product['ingredient__name'].capitalize(),
                unit=product['ingredient__measurement_unit'],
                amount=product['total'],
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
