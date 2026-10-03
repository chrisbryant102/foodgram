from recipes.management.base_import import BaseImportCommand
from recipes.models import Ingredient


class Command(BaseImportCommand):
    help = 'Загружает продукты из data/ingredients.json'
    model = Ingredient
    file_name = 'ingredients.json'
