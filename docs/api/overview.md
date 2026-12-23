# Общие соглашения API

Базовый URL локального запуска: `http://localhost:5005`. Аутентификации нет — сервис рассчитан на внутренний контур.

## Формат ответов

Все эндпоинты, кроме `GET /searchObjectCadastrByAddress/{address}`, возвращают JSON вида:

```json
{ "content": <значение> }
```

| Эндпоинт | Что в `content` |
|---|---|
| `POST /file/` | массив объектов `{uuid, filename, cadastral_number, rr_info}` |
| `GET /getInfoForOneCad/{cad_num}` | массив из одного объекта с той же схемой (`filename = null`) |
| `GET /getInfoNspd/{cadastral}` | ответ НСПД `search/cadastralPrice` либо `null` |
| `GET /getPomNspd/{object_id}` | ответ НСПД `tab-group-data` либо `null` |
| `GET /searchObjectCadastrByAddress/{address}` | **сырой JSON-массив** (без обёртки `content`) |

## Коды ответов

- `200` — запрос обработан. Значение `content: null` **не** означает ошибку: это может быть «в НСПД нет данных» или перехваченное внутри `nspd.py` исключение (см. [FAQ](../faq.md)).
- `500` — необработанное исключение (`parse_lk.py`, отсутствие `models/pred.keras`, отсутствие колонки `cadastral_number` в CSV и т.п.). Тело ответа не документировано, зависит от Starlette.
- `422` — стандартный `FastAPI`/`pydantic` при несоответствии типа path-параметра (практически недостижим: все path-параметры — `str`).

## Авторизация и CORS

Нет ни того, ни другого. Все эндпоинты доступны без ключей; middleware CORS не подключён.

## Ограничения

- **Таймаутов нет** ни в `parse_lk.py` (`httpx.Client(verify=False)`, без `timeout`), ни в `nspd.py` (`httpx.Client(verify=False, timeout=None)`). Зависание внешнего API = зависание запроса к сервису.
- **TLS-проверка отключена** для обоих клиентов (`verify=False`).
- **Синхронный `httpx.Client` вызывается из `async`-функций** — event loop блокируется на время сетевых запросов. Увеличение `--workers` даёт параллелизм между процессами, но не внутри процесса.
- Сервис **не хранит данные**: повторный запрос с тем же кадастровым номером пойдёт во внешний источник заново.