# GET /getPomNspd/{object_id}

Возвращает карточку объекта НСПД (`tab-group-data`) по `object_id`.

## Запрос

```
GET /getPomNspd/{object_id}
```

| Параметр | В пути | Тип | Описание |
|---|---|---|---|
| `object_id` | да | `str` | Идентификатор объекта (`geomId` в терминах НСПД), **не кадастровый номер** |

Пример:

```bash
curl "http://localhost:5005/getPomNspd/1234567"
```

## Ответ

`200 OK`:

```json
{
  "content": {
    "tabs": [
      /* ... */
    ]
  }
}
```

Поля внутри `content` — «как есть» из `tab-group-data`.

## Особенности

- **Не путать с [`/getInfoNspd/`](get-info-nspd.md)**: тот принимает кадастровый номер, этот — `object_id` (он же `geomId`).
- В `NSPD.get_pom` устанавливается `self.payload_group["geomId"] = object_id`, выполняется запрос, затем `geomId` сбрасывается в `""`. **`payload_group` — общее мутабельное поле инстанса `NSPD`**, а инстанс создаётся один раз на импорте `API.py`. Значит, при одновременных запросах `/getInfoNspd/` и `/getPomNspd/` возможна «перекрёстная» порча параметров — см. [FAQ](../faq.md).
- **`content: null`** при перехваченном исключении (HTTP-код остаётся `200`).
- `verify=False`, `timeout=None` — как и в остальных вызовах `nspd.py`.