# Задание 4: REST API на FastAPI для данных Binance

Высокопроизводительное веб-API на базе FastAPI и Uvicorn для получения, фильтрации и пагинации собранных котировок криптовалют.

## Эндпоинты API

- **`GET /`** — Приветствие и ссылки на документацию.
- **`GET /docs`** — Интерактивная документация Swagger / OpenAPI.
- **`GET /prices`** — Получение записей цен с пагинацией и фильтрами:
  - `symbol` (str): Фильтр по тикеру (например, `BTCUSDT`).
  - `min_price` (float): Нижний порог цены.
  - `max_price` (float): Верхний порог цены.
  - `limit` (int, 1-100): Ограничение количества элементов (защита от перегрузки трафика).
  - `offset` (int): Смещение страницы.
  - `sort_order` (str): Сортировка (`asc` или `desc`).
- **`GET /stats`** — Сводная статистика по ценам (`min_price`, `max_price`, `avg_price`, `count`).

## Установка и запуск

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Запуск REST API сервера

```bash
python3 api.py
```

Или через Uvicorn:

```bash
uvicorn api:app --reload
```

Документация OpenAPI доступна по адресу: `http://127.0.0.1:8000/docs`