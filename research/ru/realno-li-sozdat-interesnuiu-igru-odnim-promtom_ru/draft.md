# Реально ли создать интересную игру одним промтом

ИИ уже умеет собирать игровые сцены, которые запускаются, но это ещё не значит, что в них интересно играть. Бенчмарк AAAWorld предлагает оценивать качество с помощью людей и показывает: автоматические проверки часто расходятся с впечатлениями игроков, а их отзывы помогают улучшать игру эффективнее, чем отчёты программы.

## Главная мысль

**Работающая игра — только начало.** Чтобы понять, насколько созданная ИИ сцена по ощущениям похожа на игру-образец, её нужно дать людям, а не только проверить код.

🟠 Игроки оценивают не только запуск, но и управляемость, визуальное качество, устойчивость и отклик игры на действия.

🟠 Автоматическая проверка помогает отсеять сломанные версии, но плохо предсказывает впечатления игроков.

🟠 Отзывы игроков улучшают игровые версии заметнее, чем отчёты автоматического оценщика.

🟠 Оценщик, обученный на игровых записях и человеческих оценках, лучше совпадает с оценками людей, чем модели без такого обучения.

## Что такое AAAWorld

AAAWorld — бенчмарк для проверки генерации браузерных игровых сцен. В него входят задачи, основанные на 1 001 коммерческой игре, человеческие оценки созданных версий и автоматические проверки. Основной открытый набор включает 135 задач; остальные задачи образуют закрытый набор, который можно менять между проверками.

[FIGURE:2]
[CAPTION:Устройство AAAWorld: игровые задачи ведут к генерации сцен, проверке людьми и автоматической оценке.]

🎮 **Задачи по образцу.** Для каждой игры задают жанр и основные игровые механики. ИИ должен создать самостоятельную 3D- или 2,5D-сцену на Three.js, используя оригинальных персонажей, оформление и код.

👥 **Оценка игроками.** Участники сначала знакомятся с описанием и видео игры-образца, затем играют в созданную версию и выставляют общую оценку сходства с образцом — Reference Attainment, или RA. Также они оценивают устойчивость, удобство игры, визуальное качество и обратную связь.

🧪 **Автоматическая проверка.** ИИ-агент проверяет, запускается ли сцена, отображается ли игра и работают ли основные действия. Версии, прошедшие эти проверки, получают баллы по списку из 41 критерия.

🔁 **Проверка улучшений.** На отдельной группе из 15 задач сравнивают четыре способа доработки: обычные инструкции, автоматический отчёт, отзыв разработчика и отзыв игрока.

Люди оценили 979 игровых версий: для каждой собрали не менее десяти оценок. Так можно сравнивать не только модели, но и способы их запуска и доработки.

## Как это работает: от промта до оценки

Представим задачу: создать сцену по мотивам гоночной игры. Промт задаёт жанр и основные механики, но требует придумать собственные машины, трассу и оформление.

1. **ИИ создаёт сцену.** Модель пишет код для браузерной игры. Сцена может не запуститься или не дать игроку начать игру.
2. **Автоматическая проверка отсекает ошибки запуска.** Она проверяет, загружается ли страница, видна ли сцена, реагируют ли органы управления и нет ли блокирующей ошибки. Если игра не проходит обязательную проверку, её оценка становится нулевой. Однако успешный запуск ещё не гарантирует, что гонка понятна или увлекательна.
3. **Игрок сравнивает версию с образцом.** Он изучает описание и видео исходной игры, пробует созданную сцену и оценивает, насколько та передаёт игровой опыт. Автоматический список критериев может пропустить проблему, которую человек сразу заметит: например, машина движется, но плохо слушается управления в поворотах.
4. **Разработчик получает отзыв и меняет игру.** В повторных раундах модели передают один из видов обратной связи. Отзыв игрока может указать на конкретную проблему с управлением или неясный отклик. Автоматический отчёт, напротив, может похвалить сцену за прохождение проверок, даже если играть в неё неудобно.

Отзывы проверяют на одной и той же группе задач и на версиях, продолжающих общий исходный вариант. Это помогает отделить влияние обратной связи от различий между задачами.

## Как проверяют

В исследовании сравнивают человеческую оценку RA с баллами автоматической проверки, а также оценивают, насколько разные модели и способы запуска позволяют создавать качественные сцены. Для сравнения задачи делят на три уровня сложности: лёгкий, средний и сложный. Кроме того, отдельное испытание сравнивает пять программных обвязок для моделей на 15 задачах.

Люди ставят RA от 0 до 100 и отдельно оценивают четыре качества: устойчивость, удобство игры, визуальный уровень и обратную связь. Автоматический оценщик начисляет баллы по 41 критерию, а шесть обязательных проверок решают, считать ли версию пригодной к игре.

Сравнение доработок проводят на 15 задачах в четырёх раундах. Для каждой стратегии используют общий стартовый вариант, а итог оценивают игроки, не знающие, какая модель и какой способ обратной связи создали сцену. Чтобы проверить автоматического игрового рецензента, отдельно измеряют среднюю ошибку его оценок и точность сравнений игровых версий внутри одной задачи.

[FIGURE:6]
[CAPTION:Как часто разные способы доработки исправляют слабые места игры и сохраняют уже удачные качества.]

## Цифры

[NUMBERS]
- 1 001 | столько игр-образцов вошло в пул задач AAAWorld.
- 11 794 | столько проверенных человеческих оценок собрали для 979 игровых версий.
- 8,92 балла | на столько отзыв игрока опередил автоматический отчёт по RA в четвёртом раунде доработки под одной из проверенных обвязок.
- 7,45 балла | такова средняя ошибка обученного игрового рецензента на отложенных задачах при оценке записей чужой игры.
[/NUMBERS]

Цифры показывают разрыв между проверкой того, что игра работает, и оценкой того, насколько хорошо в неё играть. Автоматический список полезен для поиска технических сбоев, но для улучшения игрового опыта нужна человеческая оценка или рецензент, обученный на ней.

## Что это значит

В коротких браузерных сценах люди замечают качества, которые почти не улавливают автоматические критерии. В основных сравнениях модель GPT-6 Astra получила самые высокие оценки RA среди моделей в обвязке OpenCode на всех трёх уровнях сложности, хотя на лёгких задачах Opus 5.5 получила более высокий автоматический балл. На отдельном наборе из 15 задач лидировала уже Opus 5.5: результаты зависят от набора задач и обвязки.

**Отзывы игроков помогали улучшать сцены, а автоматические отчёты могли вводить разработчиков в заблуждение.** В среднем после такой доработки человеческая оценка снижалась, хотя балл автоматической проверки рос. Однако эксперимент с обратной связью охватывал только 15 задач, а сами игры были ограниченными сценами, а не полноценными коммерческими проектами.

Обученный игровой рецензент точнее оценивал качество, чем модели без специального обучения. Однако его проверяли на ограниченном наборе задач, а совпадение оценок ещё не означает, что он сможет надёжно играть в разные игры и замечать все проблемы. Следующий шаг — проверить его на более длинных играх, других игровых движках и более широком наборе задач.

## На практике

Командам, которые создают ИИ-игры или оценивают кодовые модели, AAAWorld поможет проверять не только запуск игры, но и то, насколько в неё приятно играть. На практике можно сравнивать модели и способы доработки прототипа по отзывам игроков: в этих испытаниях обратная связь игроков улучшала оценки опыта, а автоматические чек-листы иногда росли одновременно с падением человеческой оценки. Попробовать подход можно на открытом наборе из 135 заданий и инструментах проекта; для полной оценки нужны игровые сборки, записи прохождений и человеческие оценки. Это пока исследовательский бенчмарк для браузерных игр на Three.js, а не готовый способ автоматически выпускать игры уровня AAA.

[PRACTICE]
кто: Команда разработки ИИ-игр
было: Сравнивает прототипы по запуску и чек-листу, не зная, насколько они нравятся игрокам.
шаг: Выбирает задание и собирает игровую сцену
шаг: Просит игроков пройти её и оценить опыт
шаг: Передаёт отзывы модели для доработки прототипа
стало: Команда видит, что мешает игре, и проверяет, помогла ли доработка игрокам.
[/PRACTICE]

## Похожие работы

В отличие от [GameXpert-Bench](https://arxiv.org/abs/2608.21833), который оценивает и готовую игру, и процесс разработки, AAAWorld делает акцент на человеческой оценке игрового опыта относительно референса и сравнивает её с автоматическими проверками. От [A2Z GameSpec-Bench](https://arxiv.org/abs/2609.39564) его отличает проверка не только соблюдения требований длинного дизайн-документа, но и того, как сгенерированная игра ощущается в реальном прохождении.

<!-- Доступные иллюстрации (вставляются маркером [FIGURE:N]) -->
<!-- [FIGURE:0]  -->
<!-- [FIGURE:2] Figure 2 : Overview of AAAWorld . Reference tasks lead to generated browser scenes, version-aligned human playtesting, and automated evaluation. After generating initial builds across the 1,001-game pool with Gemini 3.7 Flash and scoring them via Auto (Codex with GPT-6 Astra), we randomly sample 120 tasks across the three OpenCode tiers plus 15 challenge tasks to form the 135-task open set, while the dynamically rotated closed set reserves the remaining pool. Displayed screenshot scores are instance-level RA means; multi-round gains show Astra under OpenCode. The main study retained 11,794 qualified ratings across 979 playable versions. EC sums the four 0–25 human dimension scores and the GRA-35B panel reports DEV agreement on shared human replays. -->
<!-- [FIGURE:3] Figure 3 : R1 on 15 Challenge tasks. (a) Five OpenCode generators, three added in follow-up (45 candidates, 44 playable, 640 qualified ratings). (b) Two generators across five harnesses. DeepSeek denotes its CLI. Dots count gate failures. Metrics follow Table 2 . -->
<!-- [FIGURE:4] Figure 4 : OpenCode Elo across 135 tasks. (a) Bradley–Terry Elo fits RA win probabilities on shared tasks, weighting observed model pairs equally. Ridges and bars show 4,000 within-tier task bootstraps and 95% intervals. Squares mark tier coverage. (b) Cells show the row model’s estimated RA win rate on shared tasks. Hatched pairs never met. -->
<!-- [FIGURE:5] Figure 5 : Human RA ratings across four development rounds on 15 paired tasks. R1 is shared across strategies within each harness. -->
<!-- [FIGURE:6] Figure 6 : Demonstration of experience deficits and revision outcomes. (a) Task- and harness-balanced R1 tiers from 330 qualified ratings.
(b) R4 recovery means a task–harness–dimension unit with R1 median below B reaches B or above; retention means a baseline B-or-above unit remains there.
Bars and labels show percentages; n n denotes eligible units, and error bars are 95% task-cluster bootstrap intervals.
(c,d) Two illustrative high-gain Astra/Codex player-feedback cases compare R1 with R2, with RA, Visual (Vi), and Inter. (In) scores (see Appendix C.1 ). -->
<!-- [FIGURE:7] Figure 7 : AAA-referenced versus other tasks. Average summarizes the eight main-study models. For each task, we average versions within each evaluated model (gate failures score zero), then average those models equally. Each task has equal weight within its group. n n counts tasks and Δ \Delta gives Other − - AAA in points. -->
<!-- [FIGURE:8] Figure 8 : Auto and Experience Composite ( EC \mathrm{EC} ) trajectories across R1–R4 on the 15 challenge tasks (solid: Codex; dashed: OpenCode). -->
<!-- [FIGURE:9] Figure 9 : Illustrative R1 scenes for COCOON (top) and Need for Speed Unbound (bottom) generated by Astra under Codex, OpenCode, and Prime (left to right), labeled with qualified human RA means. -->
<!-- [FIGURE:10] Figure 10 : Two generators at the same opening countdown in Gang Beasts . Both Hard R1 builds use OpenCode. At the count of two, GPT-6 Astra shows the entire rooftop inside a control interface, while Opus 5.5 places the camera close to the fighters. Playtesters rated Astra higher, but Auto scored Opus 5.5 higher. -->
<!-- [FIGURE:11] Figure 11 : Two starting parks in Planet Zoo . Given the same Hard R1 prompt under OpenCode, GPT-6 Astra opens on populated enclosures with a management panel. Opus 5.5 starts the player on an open plot with a path and construction tools. Playtesters gave the latter version the higher RA. -->
<!-- [FIGURE:12] Figure 12 : Two harnesses render the same strategy prompt. For the Total War: THREE KINGDOMS challenge, GPT-6 Astra with Codex places settlements and faction banners on a continuous hex map. With Prime, labeled territories sit on separate tiles. Both R1 builds pass the functional gates. -->
<!-- [FIGURE:13] Figure 13 : Two feedback revisions of the opening course in Thumper . The shared Astra/Codex R1 build scored 31.8% RA. After developer feedback, a four-step tutorial waits for a timed keypress at the hit line (47.3% RA). After player feedback, a timing gauge and a bright impact ring make successful hits easier to see (41.4% RA). -->
<!-- [FIGURE:14] Figure 14 : What the player can see before attacking in Persona 5 Royal . Four R4 feedback strategies branch from one Astra/Codex build. Each frame shows the first combat turn. The boxed interface details are enlarged below each frame. Obj-RSI has the highest Auto score here, while HITL-Player has the highest RA. -->
