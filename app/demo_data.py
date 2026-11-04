"""Демо-данные для проверки API сразу после запуска.
Участники только в виде псевдонимов, реальных людей здесь нет."""

from datetime import date

DEMO_PROJECTS = [
    {
        # полный проект: отчёт за март 2025 набирает 100% и его можно утвердить
        "project": {
            "name": "Обучение волонтёров",
            "fpg_grant_id": "ФПГ-2025-100101",
            "start_date": date(2025, 1, 1),
            "end_date": date(2025, 12, 31),
            "org_size": 3,
            "description": "Обучение волонтёров работе с семьями в трудной жизненной ситуации",
        },
        "events": [
            {
                "key": "seminar",
                "title": "Семинар для волонтёров",
                "date": date(2025, 3, 5),
                "location": "Казань",
                "description": "Вводный семинар по этике и безопасности",
                "participants": [
                    {"pseudonym": "P-1a2b3c4d", "category": "волонтёр"},
                    {"pseudonym": "P-5e6f7a8b", "category": "волонтёр"},
                ],
                "attachments": [
                    {"file_name": "spisok_seminar.pdf", "material_type": "список участников",
                     "url": "https://storage.example.org/materials/spisok_seminar.pdf"},
                ],
            },
            {
                "key": "practice",
                "title": "Практикум по работе с семьями",
                "date": date(2025, 3, 19),
                "location": "Казань",
                "description": "Разбор реальных случаев в малых группах",
                "participants": [
                    {"pseudonym": "P-9c0d1e2f", "category": "волонтёр"},
                    {"pseudonym": "P-3a4b5c6d", "category": "специалист"},
                ],
                "attachments": [
                    {"file_name": "foto_praktikum.jpg", "material_type": "фотоотчёт",
                     "url": "https://storage.example.org/materials/foto_praktikum.jpg"},
                ],
            },
        ],
        "indicators": [
            {"event": "seminar", "name": "Обучено волонтёров", "indicator_type": "количественный",
             "value": 20.0, "target_value": 20.0, "unit": "чел", "period": "месяц"},
            {"event": "seminar", "name": "Удовлетворённость участников", "indicator_type": "качественный",
             "value": 4.5, "target_value": 4.0, "unit": "балл", "period": "месяц"},
            {"event": "practice", "name": "Проведено занятий", "indicator_type": "количественный",
             "value": 2.0, "target_value": 2.0, "unit": "шт", "period": "месяц"},
            # цели нет: в отчёте будет предупреждение, но полноту это не снижает
            {"event": "practice", "name": "Фотоотчётов", "indicator_type": "количественный",
             "value": 4.0, "target_value": None, "unit": "шт", "period": "месяц"},
        ],
    },
    {
        # проект с пропусками: полнота ниже 90%, утвердить отчёт не получится
        "project": {
            "name": "Поддержка семей с детьми",
            "fpg_grant_id": "ФПГ-2025-100234",
            "start_date": date(2025, 1, 1),
            "end_date": date(2025, 12, 31),
            "org_size": 5,
            "description": "Продуктовая и психологическая помощь семьям с детьми",
        },
        "events": [
            {
                "key": "packages",
                "title": "Выдача продуктовых наборов",
                "date": date(2025, 3, 10),
                "location": "Нижний Новгород",
                "description": "Выдача наборов многодетным семьям",
                "participants": [
                    {"pseudonym": "P-aa11bb22", "category": "семья"},
                ],
                "attachments": [],
            },
            {
                "key": "psychologist",
                "title": "Консультации психолога",
                "date": date(2025, 3, 24),
                "location": "Нижний Новгород",
                "description": None,
                "participants": [
                    {"pseudonym": "P-cc33dd44", "category": "родитель"},
                ],
                "attachments": [
                    {"file_name": "akt_konsultacii.pdf", "material_type": "акт",
                     "url": "https://storage.example.org/materials/akt_konsultacii.pdf"},
                ],
            },
            {
                "key": "club",
                "title": "Родительский клуб",
                "date": date(2025, 3, 28),
                "location": None,
                "description": None,
                "participants": [],
                "attachments": [],
            },
        ],
        "indicators": [
            # отклонение -60%, это больше порога
            {"event": "packages", "name": "Выдано наборов", "indicator_type": "количественный",
             "value": 20.0, "target_value": 50.0, "unit": "набор", "period": "месяц"},
            # нет единицы измерения
            {"event": "psychologist", "name": "Консультаций", "indicator_type": "количественный",
             "value": 7.0, "target_value": 10.0, "unit": None, "period": "месяц"},
            {"event": "club", "name": "Оценка качества", "indicator_type": "качественный",
             "value": 3.0, "target_value": 4.0, "unit": "балл", "period": "месяц"},
        ],
    },
]
