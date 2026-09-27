import json

from django.conf import settings
from django.core.management.base import BaseCommand

from recipes.models import Ingredient


class Command(BaseCommand):
    help = 'Загружает ингредиенты из data/ingredients.json'

    def handle(self, *args, **options):
        path = settings.BASE_DIR / 'data' / 'ingredients.json'
        with open(path, encoding='utf-8') as file:
            data = json.load(file)
        before = Ingredient.objects.count()
        Ingredient.objects.bulk_create(
            (Ingredient(**item) for item in data),
            ignore_conflicts=True,
        )
        added = Ingredient.objects.count() - before
        self.stdout.write(
            self.style.SUCCESS(f'Добавлено ингредиентов: {added}')
        )
