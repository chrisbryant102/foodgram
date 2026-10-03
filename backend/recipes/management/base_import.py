import json

from django.conf import settings
from django.core.management.base import BaseCommand


class BaseImportCommand(BaseCommand):
    """Общая логика загрузки записей модели из JSON-файла в папке data."""

    model = None
    file_name = None

    def handle(self, *args, **options):
        path = settings.BASE_DIR / 'data' / self.file_name
        try:
            with open(path, encoding='utf-8') as file:
                created = self.model.objects.bulk_create(
                    (self.model(**item) for item in json.load(file)),
                    ignore_conflicts=True,
                )
        except Exception as error:
            self.stderr.write(
                self.style.ERROR(f'Ошибка импорта из {path}: {error}')
            )
            return
        self.stdout.write(self.style.SUCCESS(
            f'{self.model._meta.verbose_name_plural}: '
            f'обработано записей из файла {self.file_name} — {len(created)}'
        ))
