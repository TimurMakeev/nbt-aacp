# BMW NBT · CarPlay и Android Auto

**Русский** · [English](README.en.md) · **[Релизы](https://github.com/TimurMakeev/nbt-aacp/releases)** · [Совместимость](README.en.md#compatibility) · [Установка](README.en.md#install)

Это независимый форк [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp) для штатной BMW NBT с iDrive 4. Прямо в меню iDrive можно проверить, на каком этапе подключение, открыть настройки без телефона и выбрать, что показывать при возврате в «Мультимедиа».

## Экран подключения

| Оригинал · valinet №176 | Наш форк |
| --- | --- |
| [![Исходный экран с подсказкой про OPTION](docs/images/idrive/upstream-176.png)](docs/images/idrive/upstream-176.png) | [![Ожидание подключения и кнопка «Настройки»](docs/images/idrive/connection-ru.png)](docs/images/idrive/connection-ru.png) |
| Чтобы попасть в настройки, нужно нажать OPTION. | Выберите «Настройки» нажатием на шайбу iDrive. Телефон можно подключить позже. |

Оба снимка сделаны в одном эмуляторе NBT без подключённого телефона. [Посмотреть сравнение на английском](README.en.md#connecting-a-phone).

Откройте **Мультимедиа → CarPlay / Android Auto**. Пока телефон подключается, iDrive показывает текущий этап. Как только с телефона придёт первый кадр, изображение развернётся на весь экран.

## Настройки iDrive

| Главное меню настроек | Управление |
| --- | --- |
| [![Разделы настроек CarPlay и Android Auto](docs/images/idrive/settings-ru.png)](docs/images/idrive/settings-ru.png) | [![Флажок «Мультимедиа открывает список источников» снят](docs/images/idrive/multimedia-ru.png)](docs/images/idrive/multimedia-ru.png) |

**По умолчанию «Мультимедиа» открывается напрямую**, без промежуточного списка источников. Если хотите сначала выбирать между CarPlay / Android Auto и другими источниками, установите флажок **Настройки → Управление → Мультимедиа открывает список источников**.

Выбор сохраняется и действует как в iDrive, так и в веб-меню. После сброса настроек снова включится прямой вход.

## Другие изменения

<img align="right" width="64" src="src/carplay/assets/bmw-carplay.png" alt="Значок BMW в CarPlay">

- **Меню и кнопки.** Обновили названия пунктов и подсказки. В списках виден выбранный вариант. Для каждой кнопки можно отдельно указать, передавать ли её нажатия телефону.
- **Значок BMW.** В CarPlay появился обновлённый значок для возврата в iDrive.
- **Жесты на карте.** Владельцы iDrive Touch могут включить экспериментальное управление картой CarPlay через тачпад. По умолчанию оно выключено.
- **Язык интерфейса.** Добавили русский перевод меню iDrive, списков на приборной панели, установщика и веб-интерфейса. Для веб-интерфейса язык выбирается отдельно.

## Установка

На [странице релизов](https://github.com/TimurMakeev/nbt-aacp/releases) выберите один пакет. Файлы для NBT во всех трёх одинаковые.

| Платформа | Что скачать |
| --- | --- |
| Windows x64 | `NBT-AACP-<версия>-Windows-x64.exe` |
| macOS на Intel или Apple Silicon | `NBT-AACP-<версия>-macOS-Universal.zip` |
| Windows с Python | `NBT-AACP-<версия>-Windows-Python.zip` |

Контрольные суммы находятся в файле `SHA256SUMS.txt`. Проверьте [совместимость](README.en.md#compatibility), прочитайте [об ограничениях](README.en.md#known-limitations) и откройте инструкцию для своего способа установки — [через USB](README.en.md#with-a-usb-stick) или [по кабелю ENET](README.en.md#over-the-network-cable-ssh). Подробное руководство доступно на английском.

Спасибо valinet и всем участникам исходного проекта.

[Сборка и проверки](BUILD.ru.md) · [Лицензии и авторы](NOTICE.md)
