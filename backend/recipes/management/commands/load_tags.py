from recipes.management.base_import import BaseImportCommand
from recipes.models import Tag


class Command(BaseImportCommand):
    help = 'Загружает теги из data/tags.json'
    model = Tag
    file_name = 'tags.json'
