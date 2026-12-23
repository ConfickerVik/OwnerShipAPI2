# GET /getInfoNspd/{cadastral}

Поиск в НСПД по кадастровому номеру (`nspd.gov.ru/api/geoportal/v2/search/cadastralPrice`).

## Запрос

```
GET /getInfoNspd/{cadastral}
```

| Параметр | В пути | Тип | Описание |
|---|---|---|---|
| `cadastral` | да | `str` | Кадастровый номер |

Пример:

```bash
curl "http://localhost:5005/getInfoNspd/77:01:0001001:100"
```

## Ответ

`200 OK`:

```json
{
  "content": {
    "features": [
      {
        "properties": {
          "id": "...",
          "cadastralNumber": "77:01:0001001:100",
          "...": "..."
        }
      }
    ]
  }
}
```

Поля внутри `content` — «как есть» из НСПД (`cadastralPrice`), сервис их не переупаковывает.

## Особенности

- **`content: null`** возвращается, если внутри `nspd.py` перехвачено исключение (сеть, TLS, парсинг). HTTP-код при этом — `200`, отличить ошибку от «нет данных» по ответу нельзя.
- **Нет таймаута** (`httpx.Client(verify=False, timeout=None)`) и **отключена проверка TLS** (`verify=False`) — так задано в `nspd.py`.
- Каждый вызов `requests()` делает `time.sleep(0.5)` **внутри event loop** — параллельные запросы внутри одного worker'а сериализуются.