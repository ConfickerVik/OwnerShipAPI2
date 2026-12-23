# POST /file/

Загружает CSV-файл и для каждой строки в колонке `cadastral_number` запрашивает сведения в ЛК Росреестра.

## Запрос

```
POST /file/
Content-Type: multipart/form-data
```

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `file` | файл (`UploadFile`) | да | CSV, разделитель `;`, обязательная колонка `cadastral_number` |

Пример файла `objects.csv`:

```
cadastral_number
77:01:0001001:100
50:20:0010203:45
```

## Ответ

`200 OK`, `application/json`:

```json
{
  "content": [
    {
      "uuid": "3f1a9c2e-8b1d-4b6e-9f7a-2c1e5d8a4b3f",
      "filename": "objects.csv",
      "cadastral_number": "77:01:0001001:100",
      "rr_info": {
        "elements": [
          {
            "cadNumber": "77:01:0001001:100",
            "objType": "Помещение",
            "assignationCode": "Жилое",
            "area": "54.3",
            "readableAddress": "г Москва, ул Тверская, д 1",
            "regDate": "2015-03-12",
            "rightType": "Собственность",
            "rightRegDate": "2016-08-01",
            "rightNumber": "77-77/001-77/001/123/2016-456/1",
            "part": null,
            "ownershipType": "Частная",
            "rightTypeDesc": "Собственность",
            "sharedOwnershipType": null,
            "infoUpdateDate": "2024-04-18",
            "floor": "3",
            "oksYearBuild": "1975",
            "status": "Актуальный",
            "cancelDate": null,
            "responseJson": "{...исходный JSON ответа ЛК...}"
          }
        ]
      }
    }
  ]
}
```

- `uuid` — новый `uuid4()` на каждую строку, не связан с внешними системами.
- `filename` — имя загруженного файла (`file.filename`).
- `cadastral_number` — значение из CSV. Может быть **изменено нормализацией** — см. [Кадастровый номер](../guides/cadastral-number.md).
- `rr_info` — `{"elements": [...]}` либо `null`. Описание полей — в [Поля rr_info](../guides/rr-info-fields.md).

## Ограничения

- Строки обрабатываются **последовательно**, время ответа примерно `N × (время капчи + время запроса в ЛК)`; при больших CSV запрос может идти минуты.
- Валидации CSV нет: если колонки `cadastral_number` не окажется, `pandas` выбросит `KeyError` → `500`.
- Ограничения на размер загружаемого файла нет.
- При необработанных ошибках внутри `parse_lk.py` (сеть, не распозналась капча после всех ретраев, парсинг ответа) эндпоинт возвращает `500` (см. [FAQ](../faq.md)).