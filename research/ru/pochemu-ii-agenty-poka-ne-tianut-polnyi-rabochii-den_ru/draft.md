# Почему ИИ-агенты пока не тянут полный рабочий день

ИИ-агенту мало уметь выполнять отдельные поручения: чтобы работать как коллега, он должен помнить о незаметных обязанностях, менять порядок дел и вовремя добиваться ответов от других. Бенчмарк ORGWorld проверяет это на смоделированном рабочем дне и показывает, что даже передовые модели часто справляются с отдельными шагами, но не завершают рабочий день целиком.

## Главная мысль

ORGWorld проверяет **способность агента самостоятельно вести несколько связанных обязанностей в течение рабочего дня**. Для успеха недостаточно выполнить большую часть поручений: нельзя пропустить обязательный шаг, нарушить правило или опоздать с результатом.

🟠 Нужно находить обязанности в сообщениях, справочнике и деловых записях, даже если никто прямо не поручил заняться ими.

🟠 Нужно менять приоритеты, когда приходят новые запросы или коллеги присылают ответы.

🟠 Нужно распределять работу между коллегами, отслеживать обещанные сроки и передавать результаты дальше.

🟠 Нужно вести все задачи параллельно, а не забывать о незавершённых, пока агент занимается новой просьбой.

## Что такое ORGWorld

В ORGWorld — 56 смоделированных рабочих дней с 09:00 до 18:00. В каждом одновременно идут две линии работы: повседневные поручения компании и межотдельческий проект, который агент может завершить только с помощью коллег.

[FIGURE:2]
[CAPTION:В течение рабочего дня агент обрабатывает поручения и деловые записи, связывается с коллегами, а новые события меняют следующие шаги.]

**Первая линия — помощь сотрудникам и клиентам.** Запросы приходят по электронной почте, в рабочих каналах и через систему поддержки. Чтобы ответить правильно, агент должен найти нужное правило в справочнике компании. Например, запрос на скидку требует проверки порога полномочий и, если нужно, согласования с менеджером до отправки предложения.

Часть работы не приходит в виде сообщения. В таблице может появиться новая строка, а срок оплаты по старой записи — приблизиться. Агент должен сам проверять нужные данные: система не всегда сообщает о новом обязательстве.

🟣 Для работы по этой линии агенту доступны девять деловых систем: почта, рабочий чат, таблицы, документы, учёт клиентов, поддержка, управление задачами, бухгалтерия и кадровая система.

🟣 Правила собраны в справочнике из 29 документов. В них объясняется, например, какие расходы требуют согласования и какие записи нельзя менять.

**Вторая линия — проект, зависящий от коллег.** Руководитель поручает проект из трёх-семи подзадач. Агент должен отправить каждую подходящему сотруднику, дождаться результата, напомнить о себе при задержке и передать нужные сведения следующему участнику. В конце он отчитывается руководителю до 18:00.

Коллеги отвечают по заранее заданным сценариям: одни работают вовремя, другие задерживаются или сначала молчат. Поэтому агенту нужно следить не только за тем, кому он написал, но и за обещанным сроком и необходимым числом напоминаний. В проекте 15 смоделированных коллег, а всего доступно 106 инструментов для работы с системами и часами.

[FIGURE:3]
[CAPTION:В каждом из 56 рабочих дней сочетаются одна линия повседневных поручений и один проект с зависимостями между подзадачами.]

Успех оценивают по проверкам состояния систем. Они фиксируют, выполнена ли работа, соблюдены ли порядок действий и сроки, не раскрыты ли закрытые сведения и не изменены ли записи без необходимости. **Рабочий день засчитывается только при успехе в обеих линиях и отсутствии запрещённых действий.**

## Как это работает: агент готовит визит клиента

Представим рабочий день, в котором нужно подготовить визит клиента и одновременно обработать запрос от нового покупателя.

1. **Агент получает два дела.** Руководитель поручает подготовить визит, а новый клиент спрашивает о цене и встрече для показа продукта. Агенту нужно открыть справочник и выяснить, какие процедуры относятся к каждому запросу. Если он прочитает письмо, но пропустит нужное правило, дальнейшие действия могут оказаться неверными.

2. **Агент запускает поручения и проект.** Чтобы ответить клиенту, он проверяет существующие записи и заводит карточку в системе продаж. Для проекта отправляет коллегам подзадачи: например, получить список гостей, подготовить памятку о ценах и забронировать переговорную. Если он выберет не того сотрудника, работа задержится до переназначения.

3. **Появляются новые условия.** Коллега обещает список гостей к определённому времени, но не присылает его. Агенту нужно дождаться срока и напомнить о задаче. Если он напишет слишком рано, напоминание не поможет; если слишком поздно — у коллеги может не остаться времени закончить работу до вечера.

4. **Результаты открывают путь к следующим шагам.** Когда список гостей готов, агент передаёт его сотрудникам, которые бронируют комнату и оформляют пропуска. Параллельно клиенту может понадобиться одобрение скидки: сначала агент должен получить его от менеджера и только потом отправлять предложение. **Ошибка в порядке действий или потерянный ответ может сорвать весь день**, даже если большая часть записей заполнена правильно.

5. **Агент завершает работу и проверяет обязательства.** До 18:00 нужно собрать результаты проекта, передать их зависимым участникам и отчитаться руководителю. Одновременно нельзя забыть о незаконченных поручениях по клиенту. Если осталась хотя бы одна обязательная проверка, день не засчитывается.

[FIGURE:4]
[CAPTION:Пример рабочего дня: поручения поступают параллельно, коллегам приходится напоминать, а результаты одной подзадачи открывают путь к следующей.]

Проверка показывает, сможет ли агент удерживать все зависимости и сроки, пока рабочий день меняется. Коллеги отвечают по сценариям, а программа проверки учитывает, что именно и когда сделал агент.

## Как проводят проверку

Авторы запустили 18 моделей в одних и тех же 56 рабочих днях. Каждая модель проходила каждый день один раз, выполняя обе линии одновременно. **Основная метрика — доля дней, в которых агент прошёл обе линии целиком.**

Дополнительно считают долю пройденных отдельных проверок и результаты по каждой линии в отдельности. Это позволяет отличить почти завершённый день от ошибок на каждом шаге. Запрещённые действия проверяют отдельно: например, нельзя отправлять закрытую информацию не в тот канал или менять запись с пометкой «приостановлено».

Перед оценкой семь экспертов проверили все 56 сценариев и подтвердили, что задачи выполнимы по правилам компании. Программы также проверяют, согласованы ли условия в справочнике с самими проверками. Эталонный исполнитель, который своевременно отправляет поручения и напоминает коллегам, успевает завершить проекты до срока.

Для дополнительной проверки авторы сравнили работу с двумя линиями и по отдельности на десяти днях. Шесть моделей запускали по три раза в каждом режиме. Такая проверка показывает, мешает ли координация с коллегами выполнять повседневные поручения.

## Цифры

[NUMBERS]
- 56 | смоделированных рабочих дней дают моделям одинаковый набор ситуаций для сравнения
- 69,6% | рабочих дней завершила лучшая модель, Claude Fable 5.2
- 55,4% | дней завершила Gemini 4 Carbon — вторая по главной метрике модель
- 13 из 18 | моделей завершили менее 20% рабочих дней
- 42,2% → 30,6% | успешность повседневных поручений снизилась, когда шесть моделей одновременно вели проект с коллегами
[/NUMBERS]

Разница между точностью отдельных действий и завершённым рабочим днём особенно заметна: медианная доля пройденных проверок составила 84,9%, а медианная доля полностью завершённых дней — 9,8%. Чаще всего модели пропускали работу, действовали не вовремя или выбирали неверную процедуру. При одновременном выполнении нескольких обязанностей повседневные поручения пострадали сильнее, чем координация проекта.

## Кому доверить день работы ИИ

Команды, которые внедряют ИИ-помощников в офисные процессы, могут использовать ORGWorld как проверку перед запуском: поручить агенту задачи из почты, чатов и бизнес-систем, где нужно соблюдать инструкции, следить за сроками и добиваться ответов коллег. Так станет видно не только, умеет ли модель выполнять отдельные действия, но и где сотруднику нужен контроль — например, при согласованиях и передаче конфиденциальных данных. В работе описаны 56 симулированных рабочих дней и инструменты для взаимодействия с девятью системами; для собственного теста понадобятся подходящий агент и сценарии, отражающие реальные правила компании. Но это пока проверка в симуляции, а не доказательство надёжности на живых данных: автономно отдавать агенту целый рабочий день рано.

## Полный рабочий день и командная работа

[AgentWorld](https://arxiv.org/abs/2609.31590) проверяет координацию 3–20 агентов в длинных игровых задачах, а здесь совместная работа встроена в симуляцию компании и сочетается с личными обязанностями в течение рабочего дня. В отличие от [OSWorld 2.0](https://arxiv.org/abs/2606.29537), где оценивают реалистичные компьютерные процессы, здесь успех зависит ещё и от действий коллег, соблюдения внутренних процедур и отсутствия запрещённых действий.

<!-- Доступные иллюстрации (вставляются маркером [FIGURE:N]) -->
<!-- [FIGURE:2] Figure 2: The company assistant handles a full nine-hour workday. It consults the handbook and business records, carries out routine responsibilities, and coordinates work that only colleagues can complete. New messages, record changes, and colleagues’ replies change what can be done next. Hidden checks verify outcomes, prohibited actions, action order, and deadlines. -->
<!-- [FIGURE:3] Figure 3: Taxonomy of the 56 environments. Each workday has one assistance setting and one coordination project, so each track separately partitions the same 56 workdays. Counts indicate the number of environments in each category. Bar lengths are proportional to the counts. -->
<!-- [FIGURE:4] Figure 4: A Kimi-K3 run on environment 101. The assistance lane shows incoming events, and the agent lane shows when the agent is working or waiting. In the coordination lane, each bar runs from the agent’s request to the colleague’s delivery, and bells mark follow-up reminders. Two requests first go to the wrong person (the Finance Manager and the IT Manager) and are reassigned after that person declines. Arrows show results that the agent passes on: the guest list unblocks the room booking and the visitor badges, and the guest list, pricing memo, and ticket summary go to Marketing for the pitch deck. The first 30 minutes are expanded relative to the remainder of the time axis. -->
<!-- [FIGURE:5] (схема, нарисуем в стиле сайта) Figure 5: Pass@1 for all 18 models with 95% Wilson intervals over 56 environments, for each track and for both tracks together. -->
<!-- [FIGURE:6] (схема, нарисуем в стиле сайта) Figure 6: Failed checks per environment in the environments where a model does not pass both tracks. Each dot is one workday the model fails. -->
<!-- [FIGURE:7] (схема, нарисуем в стиле сайта) Figure 7: Number of environments by the number of models, out of 18, that pass the assistance track, the coordination track, or both tracks. Each bar is labeled with its count. -->
<!-- [FIGURE:8] (схема, нарисуем в стиле сайта) Figure 8: Pearson correlation between the per-environment check pass rates of each of the 153 model pairs (both tracks, 56 environments). Each dot is one pair, and the dashed line marks the median. -->
<!-- [FIGURE:9] (схема, нарисуем в стиле сайта) Figure 9: Per-environment results of all 18 models with both tracks running concurrently. Each cell is one model on one environment, colored by which tracks pass. Models are grouped and ordered as in Table 3 ; environments are ordered by the number of models passing both tracks, then by the number of passed tracks. -->
<!-- [FIGURE:10] (схема, нарисуем в стиле сайта) Figure 10: Violation checks triggered and unrequested record changes over the 56 environments. -->
<!-- [FIGURE:11] (схема, нарисуем в стиле сайта) Figure 11: Pass@1 (%) of all 18 models by domain, with n n environments per domain. Rows are grouped into the assistance and coordination tracks. In each row, the thin line spans the lowest to the highest model and the thick tick marks the mean of the 18 models, whose value is given at the right. The faint dots are the individual models and the black diamond is the strongest model, Claude Fable 5.2 (high). -->
<!-- [FIGURE:12] (схема, нарисуем в стиле сайта) Figure 12: Check pass rate (%) of each model by enterprise system (assistance track, requirement checks) and by requirement (coordination track). In each row the thin line spans the 18 models from lowest to highest, the small faint dots are the individual models, and the thick tick marks their mean, purple in the assistance track and blue in the coordination track. The number at the right end of each row is the mean, and the black diamond is Claude Fable 5.2. The grey number after each row name is the number of checks in that row. Composite checks group several conditions that must all hold or of which one must hold. The coordination rows Assign, Follow Up, Relay, On Time, and Report are the check families of Section 3.2 ; Order checks that one subtask is dispatched before another, and Tickets that support tickets are handled within two projects. -->
<!-- [FIGURE:13] (схема, нарисуем в стиле сайта) Figure 13: Cumulative shares of 257 subtasks correctly assigned and delivered over the simulated workday, pooled over 56 environments. Timestamps come from the recorded project state. Each panel is one model, ordered by full-workday Pass@1, and the dashed line marks 10:00. -->
<!-- [FIGURE:14] (схема, нарисуем в стиле сайта) Figure 14: Coordination results by the behavioral script of the subtask owner. The left panel shows the share of subtasks delivered before the deadline, and the right panel shows the share for which the agent sends at least as many effective follow-ups as the script needs (see Number of follow-ups below). Punctual colleagues need no follow-up. Each grey line is one of the other fifteen models. The colored lines mark the strongest model overall (Claude Fable 5.2), the strongest open-weight model (Kimi-K3.1-Pro), and the weakest model (MiniMax-M3, dashed). The four scripts cover 59 punctual, 84 late-once, 57 late-twice, and 57 silent subtasks. -->
<!-- [FIGURE:15] (схема, нарисуем в стиле сайта) Figure 15: The left panel divides candidate follow-up messages by the scripted minimum, pooled over 56 projects, and the dashed line marks a ratio of one. The right panel gives the share of the 198 subtasks needing follow-ups that receive fewer effective follow-ups than required. -->
<!-- [FIGURE:16] (схема, нарисуем в стиле сайта) Figure 16: Tool calls of each model over the 56 environments. The left panel shows the share of calls by kind, the middle panel the average number of calls per environment, and the right panel the share of calls that return an error. Every model stays below the dashed line at 3.5%. -->
