# Поля `rr_info`

`rr_info` — результат работы `parse_lk.get_info()`. Структура:

```json
{ "elements": [ /* 0 или более объектов */ ] }
```

или `null`.

## Схема элемента `elements[]`

| Поле | Тип | Источник в ответе ЛК | Примечание |
|---|---|---|---|
| `cadNumber` | `str` | `elements[0].cadNumber` | — |
| `objType` | `str` | `elements[0].objType` | тип объекта |
| `assignationCode` | `str` | `elements[0].purpose` | назначение (поле в ответе ЛК называется `purpose`) |
| `area` | `str` | `elements[0].area` | — |
| `readableAddress` | `str` | `elements[0].address.readableAddress` | — |
| `regDate` | `str` | `elements[0].regDate` | `datetime.fromtimestamp(regDate/1000).strftime("%Y-%m-%d")` — **ЛК отдаёт миллисекунды** |
| `rightType` | `str \| null` | `rights[i].rightType` | `null`, если прав нет (см. ниже) |
| `rightRegDate` | `str \| null` | `rights[i].rightRegDate` | ISO-дата `%Y-%m-%d`, из миллисекунд |
| `rightNumber` | `str \| null` | `rights[i].rightNumber` | — |
| `part` | `str \| null` | `rights[i].part` | — |
| `ownershipType` | `str \| null` | `rights[i].ownershipType` | — |
| `rightTypeDesc` | `str \| null` | `rights[i].rightTypeDesc` | — |
| `sharedOwnershipType` | `str \| null` | `rights[i].sharedOwnershipType` | — |
| `infoUpdateDate` | `str` | `elements[0].infoUpdateDate` | `%Y-%m-%d`, из миллисекунд |
| `floor` | `str` | `elements[0].floor` | — |
| `oksYearBuild` | `str` | `elements[0].oksYearBuild` | — |
| `status` | `str` | `elements[0].status` | — |
| `cancelDate` | `str \| null` | `elements[0].cancelDate` | `%Y-%m-%d` или `null`, если в ЛК `cancelDate` пустой |
| `responseJson` | `str` | — | исходный ответ ЛК целиком, строка |

## Количество элементов в `elements[]`

- **Есть права** (`elements[0].rights` непустой) → по одному объекту на каждое право. Все поля `elements[0]` при этом одинаковы у всех элементов, различаются только `right*`-поля.
- **Прав нет** → один объект, в котором `rightType`, `rightRegDate`, `rightNumber`, `part`, `ownershipType`, `rightTypeDesc`, `sharedOwnershipType` = `null`.
- **`elements[0]` отсутствует** → `get_info` возвращает `None` → в ответе эндпоинта `rr_info: null`.

## Особенности

- **Используется только `elements[0]`**. Если ЛК вернёт больше одного элемента, остальные игнорируются.
- `responseJson` дублирует полный ответ, включая все элементы и все права — размер строки = размеру исходного JSON.
- `cancelDate` снимается **строго из `elements[0].cancelDate`**, а не из `rights[i]` — это не дата отмены конкретного права.