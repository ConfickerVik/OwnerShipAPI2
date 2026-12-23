# GET /getInfoForOneCad/{cad_num}

Возвращает сведения из ЛК Росреестра по одному кадастровому номеру.

## Запрос

```
GET /getInfoForOneCad/{cad_num}
```

| Параметр | В пути | Тип | Описание |
|---|---|---|---|
| `cad_num` | да | `str` | Кадастровый номер в формате `AA:BB:CCCCCCC:DD` |

Пример:

```bash
curl "http://localhost:5005/getInfoForOneCad/77:01:0001001:100"
```

## Ответ

`200 OK`, схема — та же, что у [`POST /file/`](file.md), но `content` содержит ровно один элемент:

```json
{
  "content": [
    {
      "uuid": "3f1a9c2e-8b1d-4b6e-9f7a-2c1e5d8a4b3f",
      "filename": null,
      "cadastral_number": "77:01:0001001:100",
      "rr_info": { "elements": [ /* ... */ ] }
    }
  ]
}
```

## Особенности

- **`filename` всегда `null`** — в `search_one_cad` пишется `(uuid, None, cad_num, content)`. Это ожидаемое поведение, не путать с ошибкой.
- `cadastral_number` в ответе — значение из path, **как оно было передано** (`search_one_cad` не возвращает нормализованное значение; нормализация применяется только внутри `work()` при запросе в ЛК). См. [Кадастровый номер](../guides/cadastral-number.md).
- `rr_info` — `{"elements": [...]}` либо `null`. Описание полей — в [Поля rr_info](../guides/rr-info-fields.md).
- При необработанных ошибках внутри `parse_lk.py` эндпоинт возвращает `500` (см. [FAQ](../faq.md)).