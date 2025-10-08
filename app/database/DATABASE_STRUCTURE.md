# База данных для чат-бота менеджера подрядчиков

## Описание структуры

Эта база данных предназначена для управления заказами и подрядчиками через Telegram бот.

## Таблицы

### 1. `users` - Пользователи системы
Хранит информацию об администраторах и менеджерах.

**Поля:**
- `id` - первичный ключ
- `telegram_id` - уникальный ID пользователя в Telegram
- `role` - роль пользователя (`admin` или `manager`)
- `first_name`, `last_name` - имя и фамилия
- `phone_number` - контактный телефон
- `is_active` - активен ли пользователь

### 2. `contractors` - Организации-подрядчики
Хранит информацию об организациях, которые могут выполнять заказы.

**Поля:**
- `id` - первичный ключ
- `name` - название организации
- `inn` - уникальный ИНН организации
- `work_types` - массив идентификаторов типов работ (например: [1, 2, 3] для backend, frontend, fullstack)
- `description` - описание деятельности
- `contact_email`, `contact_phone` - контактные данные
- `is_active` - активна ли организация

**Типы работ (work_types):**
- 1 - Backend
- 2 - Frontend
- 3 - Fullstack
- 4 - Design
- 5 - App Development

### 3. `managers` - Менеджеры организаций
Связывает пользователей с организациями. Один пользователь может быть менеджером нескольких организаций.

**Поля:**
- `id` - первичный ключ
- `user_id` - ссылка на пользователя (FK users.id)
- `contractor_id` - ссылка на организацию (FK contractors.id)
- `position` - должность менеджера
- `is_active` - активен ли менеджер

**Ограничение:** Уникальная пара `(user_id, contractor_id)` - один пользователь не может быть дважды привязан к одной организации.

### 4. `order_announcements` - Объявления о заказах
Хранит информацию об анонсах заказов, созданных администраторами.

**Поля:**
- `id` - первичный ключ
- `created_by` - администратор, создавший анонс (FK users.id)
- `title` - название заказа
- `description` - подробное описание работы
- `budget` - бюджет заказа
- `work_types` - массив идентификаторов типов работ для фильтрации
- `document_file_id` - File ID документа в Telegram (опционально)
- `document_file_name` - имя файла документа
- `status` - статус анонса:
  - `draft` - черновик
  - `active` - активный (идет сбор заявок)
  - `in_progress` - в работе (заявки не принимаются)
  - `completed` - завершен
  - `cancelled` - отменен
- `published_at` - дата публикации

### 5. `announcement_responses` - Отклики на объявления
Хранит информацию о том, какие организации готовы рассмотреть проект.

**Поля:**
- `id` - первичный ключ
- `announcement_id` - ID объявления (FK order_announcements.id)
- `contractor_id` - ID организации (FK contractors.id)
- `manager_id` - ID менеджера, откликнувшегося на заказ (FK managers.id)
- `created_at` - дата отклика

**Ограничение:** Уникальная пара `(announcement_id, contractor_id)` - одна организация не может дважды откликнуться на один анонс.

## Рабочий процесс

### 1. Создание анонса заказа
Администратор создает анонс:
- Заполняет название, описание, бюджет
- Выбирает типы работ (например: [1, 2] для backend и frontend)
- Может прикрепить документ
- Статус устанавливается в `active`

### 2. Автоматическая рассылка
Система находит все организации, у которых `work_types` содержат хотя бы один тип из `work_types` анонса.
Находит всех активных менеджеров этих организаций и отправляет им уведомление.

### 3. Отклик на анонс
Когда менеджер нажимает "Готов рассмотреть":
- Получаем `telegram_id` пользователя
- Находим `user_id` в таблице `users`
- Находим `manager_id` и `contractor_id` в таблице `managers`
- Добавляем запись в `announcement_responses`
- Благодаря ограничению `uq_announcement_responses_announcement_contractor` одна организация не сможет дважды откликнуться

### 4. Просмотр откликов
Администратор видит:
- Количество организаций: `COUNT(DISTINCT contractor_id)` из `announcement_responses`
- При нажатии "Предложения" генерируется CSV с данными:
  - Название организации (из `contractors`)
  - ИНН (из `contractors`)
  - Виды деятельности (из `contractors.work_types`)
  - Имя менеджера (из `users` через `managers.user_id`)
  - Контакты менеджера (из `users`)

### 5. Изменение статуса
Когда статус анонса меняется на `in_progress`:
- Проверяется условие: `status != 'in_progress'`
- Если статус уже `in_progress`, новые отклики не принимаются

## Примеры SQL-запросов

### Найти организации для рассылки анонса
```sql
SELECT DISTINCT c.id, c.name
FROM contractors c
WHERE c.is_active = true
  AND c.work_types && ARRAY[1, 2]::integer[]  -- пересечение массивов
```

### Найти менеджеров для рассылки
```sql
SELECT u.telegram_id, u.first_name, c.name as contractor_name
FROM users u
JOIN managers m ON m.user_id = u.id
JOIN contractors c ON c.id = m.contractor_id
WHERE c.is_active = true
  AND m.is_active = true
  AND u.is_active = true
  AND c.work_types && ARRAY[1, 2]::integer[]
```

### Получить количество откликов на анонс
```sql
SELECT COUNT(DISTINCT contractor_id) as responses_count
FROM announcement_responses
WHERE announcement_id = 123
```

### Получить данные для CSV экспорта
```sql
SELECT 
    c.name as contractor_name,
    c.inn,
    c.work_types,
    c.description as activity_type,
    u.first_name || ' ' || COALESCE(u.last_name, '') as manager_name,
    u.phone_number,
    u.telegram_id
FROM announcement_responses ar
JOIN contractors c ON c.id = ar.contractor_id
JOIN managers m ON m.id = ar.manager_id
JOIN users u ON u.id = m.user_id
WHERE ar.announcement_id = 123
ORDER BY ar.created_at
```

## Индексы

Все таблицы имеют индексы для оптимизации частых запросов:
- По `telegram_id` в `users` (для быстрого поиска пользователя)
- По `contractor_id` в `managers` (для поиска менеджеров организации)
- По `announcement_id` в `announcement_responses` (для подсчета откликов)
- По `status` и датам в `order_announcements` (для фильтрации)

## Установка зависимостей

```bash
pip install sqlalchemy psycopg2-binary alembic
```

## Создание миграций с Alembic

```bash
# Инициализация Alembic
alembic init alembic

# Создание миграции
alembic revision --autogenerate -m "Initial tables"

# Применение миграции
alembic upgrade head
```
