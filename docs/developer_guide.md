# Руководство разработчика

## Архитектура
Проект разделён на понятные слои:
- `src/app/core/` - константы и конфигурация;
- `src/app/database/` - база данных и сессии;
- `src/app/models/` - ORM-модели;
- `src/app/services/` - бизнес-логика и CRUD;
- `src/app/ui/` - окна, стили и переиспользуемые виджеты.

## Стек
- Python 3.11+
- PySide6
- SQLAlchemy
- pytest

## Схема данных
Основная таблица `tasks`:
- `id`
- `title`
- `description`
- `due_date`
- `status`
- `priority`
- `category`
- `is_completed`

## Запуск разработки
```bash
python -m venv venv
venv\\Scripts\\activate
pip install -e .[dev]
pytest
```

## Расширение проекта
- новые поля сначала добавляйте в модель;
- затем обновляйте сервис;
- после этого меняйте UI и тесты;
- не забывайте синхронизировать документацию.
