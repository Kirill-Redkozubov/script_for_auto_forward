# Auto Forward Bot

Telegram-бот, который принимает сообщение в личку и одновременно рассылает его в три места:

1. **Telegram-группа**
2. **WhatsApp-группа** (через GreenAPI)
3. **MAX-группа/канал** (через официальный MAX Bot API)

Сделан для быстрой рассылки актуальных заявок / объявлений сразу во все рабочие чаты.

---

## Как это работает (простыми словами)

```
Ты пишешь боту в личку (Telegram)
              │
              ▼
        forward_bot.py
              │
    ┌─────────┼─────────┐
    ▼         ▼         ▼
 Telegram   WhatsApp    MAX
  группа     группа    группа
```

1. Бот крутится постоянно (локально или на VPS).
2. Слушает входящие сообщения через Telegram Bot API (`polling`).
3. Реагирует **только на личные сообщения** (`private`), не на сообщения из групп.
4. Если пришёл **текст**:
   - в Telegram и MAX добавляет подпись «По всем вопросам» + контакт;
   - в WhatsApp отправляет текст **без** подписи.
5. Если пришло **не текст** (фото, файл и т.п.):
   - сейчас копируется **только в Telegram-группу**;
   - в WhatsApp и MAX не уходит.

---

## Файлы проекта

| Файл | Зачем |
|------|--------|
| `forward_bot.py` | Основной бот. Всё самое важное здесь. |
| `.env` | **Секреты** (токены, id). Локальный файл, **не коммитится** в Git. |
| `.env.example` | Шаблон для `.env` без реальных ключей. Можно коммитить. |
| `.gitignore` | Исключает `.env`, `.venv` и мусор из Git. |
| `requirements.txt` | Зависимости Python (`aiogram`, `httpx`, `python-dotenv`). |
| `get_chats.py` | Старый тестовый скрипт отправки в WhatsApp через GreenAPI. Можно не трогать. |
| `get_max_chat_id.py` | Вспомогательный скрипт: один раз запрашивает апдейты MAX и показывает `chat_id`. Нужен только когда ищешь id группы. |
| `.venv/` | Локальное виртуальное окружение Python. На сервер обычно не копируется. |

---

## Стек

- **Python 3**
- **aiogram 3** — Telegram-бот
- **httpx** — HTTP-запросы в WhatsApp (GreenAPI) и MAX
- **systemd** — автозапуск на VPS (Timeweb)

---

## Конфиг (секреты в `.env`)

Все токены и id лежат в файле **`.env`** (он в `.gitignore` и не попадает на GitHub).

Первый запуск:

```bash
cp .env.example .env
# открой .env и впиши свои значения
```

### Переменные в `.env`

```bash
# Telegram
BOT_TOKEN=...                 # токен от @BotFather
GROUP_CHAT_ID=-100...         # id Telegram-группы (обычно начинается с -100)
TELEGRAM_CONTACT=@...         # что писать внизу сообщений в ТГ

# WhatsApp (GreenAPI)
WHATSAPP_URL=https://....greenapi.com/waInstance.../sendMessage/...
WHATSAPP_CHAT_ID=....@g.us    # id WhatsApp-группы

# MAX
MAX_TOKEN=...                 # токен MAX-бота
MAX_CHAT_ID=-7696...          # id группы/канала в MAX
MAX_URL=https://platform-api2.max.ru/messages
MAX_CONTACT=https://max.ru/u/...  # ссылка на профиль для подписи
```

- Один **инстанс** GreenAPI = один номер WhatsApp.
- На бесплатном тарифе обычно можно держать только **один** инстанс.
- Чтобы слать в WhatsApp-группу, номер из инстанса должен быть **участником** этой группы (и иметь право писать).
- У MAX свой сертификат Минцифры → в коде стоит `verify=False` для httpx.
- API MAX: `POST /messages?chat_id=...` с заголовком `Authorization: <token>`.

### Подпись к сообщениям

```python
def build_message(text, contact):
    return f"{text}\n\nПо всем вопросам👇👇👇\n      {contact}"
```

- Telegram → с подписью (`TELEGRAM_CONTACT`)
- MAX → с подписью (`MAX_CONTACT`)
- WhatsApp → **без** подписи (только исходный текст)

---

## Как получить нужные ID

### Telegram `GROUP_CHAT_ID`

1. Добавь бота в группу и сделай админом (с правом писать).
2. Самый простой способ: скопировать ссылку на сообщение в группе (`t.me/c/1234567890/45`).
3. Число после `/c/` → добавить префикс `-100` → получится `-1001234567890`.
4. Либо временно логировать `message.chat.id` из сообщения в группе.

### WhatsApp `WHATSAPP_CHAT_ID`

- Берётся из GreenAPI (формат `1203...@g.us`).
- Номер, привязанный к инстансу, должен быть в этой группе.

### MAX `MAX_CHAT_ID`

Когда бота добавили в группу, в апдейте `bot_added` приходит настоящий `chat_id`.

Запуск вспомогательного скрипта:

```bash
python get_max_chat_id.py
```

В ответе ищи что-то вроде:

```text
type=bot_added, chat_id=-1234567890123
```

Это и есть `MAX_CHAT_ID` — положи его в `.env`.

### MAX-контакт для подписи

В MAX у личного профиля **нет** `@username` как в Telegram.

Ссылку на себя берут так:

1. Профиль → **«Пригласить друзей»** или QR-код
2. «Скопировать ссылку»
3. Оставить только URL вида `https://max.ru/u/...`
   (MAX часто добавляет лишний текст «Я пользуюсь мессенджером MAX...» — его нужно убрать)

---

## Локальный запуск (Mac)

```bash
cd ~/Desktop/script_for_auto_forward
cp .env.example .env   # если ещё нет .env — заполни своими ключами
source .venv/bin/activate
pip install -r requirements.txt
python forward_bot.py
```

Должно появиться: `Бот запущен...`

**Важно:**
- Нельзя запускать **два** экземпляра одного и того же бота одновременно (локально + VPS) — будет `TelegramConflictError`.
- Если с Mac не открывается `api.telegram.org` — нужен VPN / другая сеть. На зарубежном VPS обычно всё ок.

Остановка локально: `Ctrl+C`.

---

## Деплой на VPS (Timeweb)

Сервер (пример Timeweb):

- Папка на сервере: `/root/bot`
- Сервис systemd: `forward-bot`
- IP смотри в панели хостинга

### Подключение

```bash
ssh root@IP_ТВОЕГО_СЕРВЕРА
```

### Первичная установка (если сервер с нуля)

На сервере:

```bash
apt update
apt install -y python3 python3-pip python3-venv
mkdir -p /root/bot
```

С Mac залить файлы (**`.env` тоже нужен на сервере**, но в git его нет):

```bash
scp forward_bot.py requirements.txt .env root@IP_ТВОЕГО_СЕРВЕРА:/root/bot/
```

На сервере поставить зависимости:

```bash
cd /root/bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### systemd (чтобы бот жил 24/7)

Файл: `/etc/systemd/system/forward-bot.service`

```ini
[Unit]
Description=Telegram Forward Bot
After=network.target

[Service]
Type=simple
WorkingDirectory=/root/bot
ExecStart=/root/bot/.venv/bin/python /root/bot/forward_bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Команды:

```bash
systemctl daemon-reload
systemctl enable forward-bot
systemctl start forward-bot
systemctl status forward-bot
```

### Полезные команды на сервере

```bash
systemctl status forward-bot     # статус
systemctl stop forward-bot       # остановить
systemctl start forward-bot      # запустить
systemctl restart forward-bot    # перезапустить после правок
journalctl -u forward-bot -f     # логи в реальном времени
```

### Обновление кода на сервере

С Mac:

```bash
scp forward_bot.py root@IP_ТВОЕГО_СЕРВЕРА:/root/bot/
# если менял секреты:
scp .env root@IP_ТВОЕГО_СЕРВЕРА:/root/bot/
```

На сервере:

```bash
systemctl restart forward-bot
```

**Не запускай бота просто через `python forward_bot.py` в SSH** для продакшена: при обрыве SSH процесс умрёт. Для 24/7 нужен `systemd`.

---

## Права ботов в группах

| Платформа | Что нужно |
|-----------|-----------|
| **Telegram** | Бот в группе, админ с правом писать |
| **WhatsApp** | Номер GreenAPI — участник группы, желательно с правом писать (если в группе «только админы») |
| **MAX** | Бот добавлен в группу/канал и сделан **админом** с правом отправлять сообщения |

---

## Частые проблемы

### `Conflict: terminated by other getUpdates request`
Уже запущен второй экземпляр того же бота. Останови лишний (`Ctrl+C` локально или `systemctl stop` на сервере).

### `chat not found` (Telegram)
Неверный `GROUP_CHAT_ID`, или бот не добавлен в группу.

### `Cannot connect to host api.telegram.org`
Сетевая проблема / блокировка. На Mac часто помогает VPN. На зарубежном VPS обычно работает.

### SSH «висит» и не просит пароль
Проблема на стороне VPS/сети. Зайди через веб-консоль Timeweb или перезагрузи сервер в панели.

### MAX SSL / certificate verify failed
Нормально для MAX. В `send_to_max` используется `verify=False`.

### GreenAPI: удалил инстанс
Можно создать новый и авторизовать другим номером, но:
- будут новые `idInstance` / `apiToken` → нужно обновить `WHATSAPP_URL` в коде;
- на free обычно нельзя держать два инстанса сразу.

---

## Что бот умеет сейчас / чего нет

### Умеет
- Принять текст в личку Telegram-бота
- Разослать в TG + WhatsApp + MAX
- Добавить контактную подпись в TG и MAX

### Не умеет (идеи на будущее)
- Запись на заявку с кнопками и счётчиком мест
- Кнопки / интерактив в WhatsApp и MAX
- Пересылка фото/файлов в WhatsApp и MAX
- Хранение токенов вне кода (`.env`)

### Заметки по будущей «записи на заявку»
Практичный путь:
1. **Запись через Telegram** (кнопки + счётчик) — основной интерфейс.
2. **WhatsApp и MAX** — только уведомления «осталось N мест / заявка закрыта».
3. Позже можно добавить запись через MAX (средний объём работы).
4. Запись через WhatsApp — заметный оверхед, не в первую очередь.

---

## Быстрый чеклист «открыл через год»

1. Есть ли VPS и жив ли сервис?
   ```bash
   ssh root@IP
   systemctl status forward-bot
   ```
2. Актуальны ли токены в `forward_bot.py`?
   - Telegram BotFather
   - GreenAPI инстанс
   - MAX-бот
3. Бот всё ещё админ в TG и MAX группах?
4. WhatsApp-номер всё ещё в нужной группе?
5. После правок:
   ```bash
   scp forward_bot.py root@IP:/root/bot/
   systemctl restart forward-bot
   ```
6. Есть ли `.env` на сервере и локально? Без него бот не стартует.

---

## Выкладка на GitHub

В репозиторий должны попасть только безопасные файлы:

- `forward_bot.py`, `requirements.txt`, `README.md`
- `.env.example`, `.gitignore`
- вспомогательные скрипты без секретов

**Не должно попасть:** `.env`, `.venv/`

Перед первым `git push` проверь:

```bash
git status
# .env в списке быть не должно
```

Если когда-то токены уже светились в чате / старом коде — лучше **перевыпустить** их (BotFather / GreenAPI / MAX) и обновить `.env`.

---

## Безопасность

- Секреты только в `.env` (локально и на VPS).
- `.env` в `.gitignore` — не коммитить.
- Репозиторий можно делать публичным, если в нём нет реальных ключей.
- Если токен утёк — сразу перевыпусти.
