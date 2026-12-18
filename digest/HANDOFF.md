# Передача: еженедельный дайджест Датаиста (письмо + веб-газета + ролики)

Ветка: `claude/dataist-html-onepager-l46jiz` (всё запушено). PR в `main` не создавался — только по просьбе владельца.
Владелец пишет по-русски, коротко; любит «вау»-анимации, но **без тормозов**; мелкий текст в роликах запрещён; одна кнопка на рекламу.

## Что где
- `digest/build.py` — собирает выпуск: `email.html` (письмо), `index.html` (веб-газета через `magazine.py`), `meta.json`; ведёт архив `digest/issues.json`.
- `digest/magazine.py` — вёрстка, CSS и JS веб-газеты (все анимации разделов тут).
- `digest/top-news.txt` — какие новости в «Топ новостей» (отмечает владелец каждую неделю).
- `digest/explainers/` — рекламные ролики: `record.js` (запись сайтов andre.technology / neuronium.ai, мелкий текст прячет `hide-text.js`, значки остаются), `frames.py`, `scenes.py` (тексты сцен), `render.js` + `compose.html` (16:9) / `compose-vertical.html` (4:5), `make.sh`. Результат — `digest/assets/*`.
- `digest/preview/{ru,en}/` — превью выпуска № 1 (27.11.2026).
- `digest/bundle.py` — один файл с RU и EN газетами (переключатель RU | EN работает в файле, через iframe + postMessage).
- `about/index.html` — визитка (one-pager).

## Как собрать
```
python3 digest/build.py --lang ru --date 2026-11-27 --fill --preview --record --outdir digest/preview/ru --web-url https://dataist.ai/digest/preview/ru/ --base-url https://dataist.ai/digest/preview/ru/
python3 digest/build.py --lang ru --date 2026-11-27 --fill --inline --preview --no-embed --outdir /tmp/x-ru   # самодостаточный файл для показа (то же для en)
python3 digest/bundle.py /tmp/x-ru/index.html /tmp/x-en/index.html out.html
cd digest/explainers && ./make.sh --no-rec   # ролики после правки текстов в scenes.py (с записью сайтов — без --no-rec)
```
Сеть: YouTube RSS, t.me/s, dataist.ai, andre.technology, neuronium.ai. Telegram иногда рвёт ответ — пересобрать.

## Состояние газеты (всё сделано и проверено Playwright: 11 ширин, светлая/тёмная, RU/EN, reduced-motion)
- Первая полоса: новости | видеожурнал (сам листается) | реклама ИИ-трансформации (вертикальный ролик 4:5); на телефоне — новости → видео → реклама. Блока «В этом выпуске» нет, шапка не липкая.
- Анимации: Колонка — печатная машинка; Лаборатория — салатовый лазер + расшифровка заголовка + строка «обработки» по абзацам; Академия — «набросок → цвет» (карточки раздаются, ч/б копия `.sk` уезжает косым краем, маркер по заголовку); новости — вспышки; Нейроний — шторы, свет фона градиентами (без blur!).
- Производительность: держать только transform/opacity; не анимировать filter, blur, mix-blend, 3D-перевороты, по-буквенные эффекты (владелец жаловался «тормозит»).

## Не сделано (следующие шаги)
1. Выкладка на сайт: dataist.ai/digest/* и issues.json сейчас 404 → PR в main (с разрешения).
2. Kit (ConvertKit): формы подписки и отправка письма — нужен ключ API владельца (через защищённую форму окружения, не в чат).
3. Автовыпуск по пятницам (GitHub Action/расписание): сборка → сайт → рассылка.
4. Тест письма в Gmail / Apple Mail / Outlook.
5. EN: нет YouTube-канала для видеожурнала и авторской колонки.
6. Пример ротатора рекламы для dataist.ai (`dataist-ad-example.html`) собирался скриптом во временной папке — скрипт утерян; при необходимости сделать заново (владелец просил сайт не менять, только пример).
