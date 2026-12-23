# OwnershipApi

HTTP-сервис на FastAPI, который вытаскивает сведения о правах и характеристиках объектов недвижимости из двух внешних источников:

- **ЛК Росреестра** (`lk.rosreestr.ru`) — по кадастровому номеру возвращает сведения об объекте и зарегистрированных правах; капчу распознаёт локальная Keras-модель.
- **НСПД** (`nspd.gov.ru`) — поиск по кадастровому номеру и карточка объекта по `geomId`.

Сервис не хранит данные: каждый запрос идёт во внешний источник, ответ нормализуется и возвращается клиенту.

## Быстрый старт

```bash
git clone https://code.groupstp.ru/dataminer/OwnershipApi.git
cd OwnershipApi
pip install -r requirements.txt
uvicorn API:app --host 0.0.0.0 --port 5005 --workers 4
```

Перед запуском должны существовать файлы:

- `models/pred.keras` — модель распознавания капчи;
- `user-agents.csv` — справочник User-Agent'ов (разделитель `;`, без заголовка).

Подробнее — в разделе [FAQ](faq.md).

## Быстрый пример

```bash
curl -X POST "http://localhost:5005/file/" \
  -F "file=@objects.csv"
```

Формат `objects.csv`: `;`-разделитель, обязательная колонка `cadastral_number`:

```
cadastral_number
77:01:0001001:100
50:20:0010203:45
```

Ответ:

```json
{
  "content": [
    {
      "uuid": "3f1a9c2e-8b1d-4b6e-9f7a-2c1e5d8a4b3f",
      "filename": "objects.csv",
      "cadastral_number": "77:01:0001001:100",
      "rr_info": { "elements": [ /* ... */ ] }
    }
  ]
}
```

Полное описание эндпоинтов — в разделе [API](api/overview.md), поток данных — в [Архитектуре](architecture.md).