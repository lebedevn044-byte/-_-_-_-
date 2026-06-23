# Документация структуры данных

## Схема базы данных (нотация Crow's Foot)

## Описание полей таблицы subscriptions

| Поле | Тип данных | Ограничения | Описание |
|------|-----------|-------------|----------|
| id | SERIAL | PRIMARY KEY | Уникальный идентификатор подписки |
| service_name | VARCHAR(255) | NOT NULL | Название сервиса (Netflix, Spotify и т.д.) |
| cost | DECIMAL(10,2) | NOT NULL | Стоимость подписки в рублях |
| payment_date | DATE | NOT NULL | Дата следующего списания |
| periodicity | VARCHAR(10) | NOT NULL, CHECK ('monthly','yearly') | Периодичность: ежемесячно или ежегодно |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Дата создания записи |

## Структура JSON файла (альтернативное хранилище)

Файл: `data/subscriptions.json`

```json
[
  {
    "id": 1,
    "service_name": "Netflix",
    "cost": 599.00,
    "payment_date": "2024-01-15",
    "periodicity": "monthly"
  },
  {
    "id": 2,
    "service_name": "Яндекс.Плюс",
    "cost": 2990.00,
    "payment_date": "2024-06-01",
    "periodicity": "yearly"
  }
]