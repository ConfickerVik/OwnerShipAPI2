# GET /searchObjectCadastrByAddress/{address}

Поиск объектов по строке адреса через `lk.rosreestr.ru/account-back/address/search`.

## Запрос

```
GET /searchObjectCadastrByAddress/{address}
```

| Параметр | В пути | Тип | Описание |
|---|---|---|---|
| `address` | да | `str` | Строка адреса. Клиент должен URL-encode'ить значение |

Пример:

```bash
curl "http://localhost:5005/searchObjectCadastrByAddress/%D0%9C%D0%BE%D1%81%D0%BA%D0%B2%D0%B0%20%D0%A2%D0%B2%D0%B5%D1%80%D1%81%D0%BA%D0%B0%D1%8F%201"
```

(`Москва Тверская 1` в URL-encoded виде.)

## Ответ

**Сырой JSON от ЛК, без обёртки `content`.** Структура — массив подсказок, его формат определяется Росреестром. Пример (сокращённый):

```json
[
  {
    "id": "77:01:0001001:100",
    "label": "г Москва, ул Тверская, д 1",
    "type": "Помещение"
  }
]
```

## Особенности

- Наружу отдаётся `JSONResponse(result)` напрямую, где `result` — уже распарсенный ответ ЛК.
- При ошибке сети или `json.JSONDecodeError` функция бросает исключение → `500`.
- В коде выставляется `objType=all`; других фильтров нет.
- Используется случайный `User-Agent` на каждый запрос (`fake_useragent`).