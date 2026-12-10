# Как редактировать видео прямо во время трансляции

Vidu S3 сводит интерактивное видео к трём задачам: вести цифрового персонажа, редактировать ролик на ходу и превращать описание игры в управляемый мир. Общий принцип — выдавать видео небольшими фрагментами и сразу учитывать новые команды, вместо того чтобы сначала целиком генерировать ролик. Авторы заявляют, что система работает в разрешении 1080p в реальном времени на потребительских видеокартах.

## Главная мысль

Vidu S3 — семейство моделей для видео, которыми можно управлять во время просмотра. В основе подхода — потоковая генерация: каждый новый фрагмент строится с учётом предыдущих кадров и текущих условий.

🟠 **Аватар** говорит под заданную речь, выполняет действия и меняет одежду или обстановку по команде.  
🟠 **Редактор** меняет входящее видео, стараясь сохранить исходные движения и синхронизацию.  
🟠 **Игровая система** поручает ИИ-агентам создавать и обновлять правила игры, а видеомоделям — оформлять игровой мир.  
🟠 Для всех трёх задач авторы используют общий подход: выпускать видео по фрагментам, не теряя связь с историей.

## Из чего состоит Vidu S3

В каждой из трёх моделей есть большая нейросеть, которая выдаёт видео небольшими частями. Но вокруг неё устроены разные обвязки: аватару нужны речь и план действий, редактору — исходный ролик и указание на правку, игре — работающий игровой движок.

[FIGURE:4]
[CAPTION:Аватар получает отдельные потоки видео, речи и текста, объединяет их с историей предыдущих фрагментов и по очереди создаёт продолжение.]

В главной схеме показана архитектура аватара. Её части объясняют общий принцип потоковой работы Vidu S3:

🟣 **Отдельные входы для видео, речи и текста.** Каждый тип данных сначала переводится в последовательность элементов, с которой работает нейросеть. Для речи учитываются и звучание, и смысл, чтобы аватар мог двигать губами в такт и передавать нужную интонацию.  
🟣 **Общий блок внимания.** Он сопоставляет речь, текст, видео и историю предыдущих фрагментов. Благодаря этому новый кадр может зависеть от того, что персонаж уже сделал и что ему сказали.  
🟣 **Потоковая память.** Модель хранит недавнюю историю, а не заново обрабатывает весь ролик при каждом шаге. Это помогает продолжать действие и экономить вычисления.  
🟣 **Разреженная смесь экспертов в видеопотоке.** Смесь экспертов — набор специализированных частей модели, из которых для каждого шага выбирается нужная. Речь и текст обрабатываются более простыми плотными блоками.  
🟣 **Ускорение на видеокартах.** Авторы сокращают объём вычислений, сжимают веса модели, объединяют операции и распределяют работу между несколькими видеокартами. Это нужно, чтобы большая модель могла выдавать видео без долгой паузы.

У редактора та же основа, но он получает исходное видео и связывает каждый выходной кадр с кадром-источником в тот же момент времени. Это помогает изменить одежду, фон или стиль, сохранив движение. В игровой версии вместо исходного видео подаются кадры от движка: они задают расположение объектов, цвета и движение, а отдельная картинка — общий стиль. Код игры определяет, что происходит; видеомодель — как это выглядит.

## Как это работает: персонаж берёт предмет

Представим, что персонаж говорит, а пользователь просит его взять чашку со стола. Система должна создать правдоподобные кадры и увязать речь, действие и предмет между собой.

1. **Система разбирает просьбу.** Модель, которая анализирует видео и язык, определяет, что нужно сделать персонажу, а не камере. Она проверяет исходную сцену: где чашка, что персонаж держит и какая рука свободна. Если начальное состояние распознано неверно, план может назначить действие занятой руке или направить персонажа не к тому предмету.
2. **План превращается в шаги.** Если действие требует нескольких движений, система задаёт их порядок и длительность: потянуться к чашке, взять её, поднять. Отдельная модель готовит реплику персонажа. Если она не согласуется с планом по времени, речь и жест могут разойтись.
3. **Система сохраняет состояние сцены.** Внешняя управляющая программа хранит, что персонаж собирался сделать, где находятся предметы и какие изменения должны сохраниться в следующих фрагментах. Если после действия чашка должна остаться в руке, это состояние попадёт в следующий запрос модели.
4. **Видеомодель выдаёт фрагмент.** Она учитывает первый кадр, описание действия, речь и недавнюю историю. Новый фрагмент должен продолжить сцену, а не начинать её заново. Если в истории появилась ошибка — например, чашка пропала, — следующие фрагменты могут её закрепить.
5. **Проверяется переход к следующему шагу.** Система обновляет состояние и передаёт его планировщику. В статье описан механизм, который не принимает смену визуальной ссылки, пока не получит подтверждение ожидаемого обновления. Но запланированное состояние не всегда совпадает с тем, что действительно видно в видео: авторы отдельно отмечают, что команда движку сама по себе не доказывает, что действие визуально завершено.

[FIGURE:8]
[CAPTION:Планировщик предлагает действия, программа состояния хранит изменения сцены, а видеомодель получает нужную речь, первый кадр и активные визуальные ссылки.]

Для обучения аватара авторы используют собственные сгенерированные фрагменты: модель делает пробный поток, затем часть его истории повторно подаётся на обучение. Это помогает приблизить обучение к реальной работе, где следующий фрагмент зависит от уже созданного. Отдельный модуль за один проход повышает разрешение и использует последний уточнённый кадр как ориентир для следующего.

[FIGURE:5]
[CAPTION:При обучении модель сначала создаёт видеофрагменты сама, а затем повторно обрабатывает часть получившейся истории, чтобы научиться продолжать собственные результаты.]

## Как это проверяют

Авторы собрали внутренний бенчмарк на 500 случаев: 147 для аватара, 229 для редактирования и 124 для игр. В заданиях проверяют разные свойства: выполнение команды, сохранение личности и деталей сцены, стабильность кадров во времени и качество видео. Для части задач результаты оценивают автоматические метрики и модели-судьи; в сравнениях игровых систем и отдельных задач аватара люди попарно выбирают лучший вариант или ничью.

Чтобы сравнение было честнее, исследователи показывают оценщикам обезличенные результаты, меняют порядок предъявления и проверяют качество оценок. В тестах редакторов некоторым соперникам, которые не принимают несколько визуальных ссылок, передают их в виде одной составной картинки. Это позволяет создать для систем сопоставимые условия, хотя входные форматы всё же различаются.

Кроме внутреннего набора авторы используют публичные бенчмарки для аватаров и видеоредактирования. Эти измерения не следует смешивать: высокие оценки за качество и следование команде не доказывают, что игровой код правильно обновляется или что состояние мира сохраняется на длинном промежутке. Авторы оговаривают, что игровые сравнения проверяют видеорезультаты, а не корректность обновления кода и правил взаимодействия.

[FIGURE:16]
[CAPTION:Внутренний бенчмарк охватывает три направления: аватары, редактирование видео и игровые сцены; длительность заданий зависит от направления.]

## Цифры

[NUMBERS]
- 500 | число случаев во внутреннем бенчмарке: 147 для аватаров, 229 для редактирования и 124 для игр
- 3,53 | общая оценка редактора на полном внутреннем бенчмарке из 229 случаев, выше, чем у сравниваемых систем
- 0,9429 | предпочтение Vidu S3-Game с учётом ничьих против LingBot World 2.0 на коротких игровых роликах
[/NUMBERS]

Эти результаты показывают, что система справляется с рядом задач генерации и редактирования: аватар получил лучшие общие оценки на всех семи внутренних заданиях, а редактор — на полном наборе и его короткой части. Игровая модель также чаще выигрывала попарные сравнения, но тесты длились всего пять или десять секунд и не проверяли, правильно ли агенты меняют код и сохраняют состояние игры. Заявление о работе в реальном времени относится к скорости генерации; приведённые оценки отдельно измеряют качество результата.

## Кому пригодится потоковое видео

Команды стриминговых сервисов, разработчики игровых прототипов и создатели VR-приложений могут использовать Vidu S3 для интерактивных персонажей, редактирования видео на лету и генерации игровых миров по описанию. Это меняет привычный сценарий: зритель или игрок не ждёт готовый ролик, а управляет тем, что происходит дальше; для проверки можно будет взять веса с Hugging Face и код с GitHub — начиная с 7 декабря 2026 года. Но модели исследовательские: прежде чем встраивать их в продукт, нужно проверить качество, задержки и работу на своём оборудовании, особенно в игровых сценариях с низкодетализированным рендерингом. Пока это скорее основа для прототипов интерактивного видео, чем готовая замена игровым движкам или монтажным системам.

<!-- Доступные иллюстрации (вставляются маркером [FIGURE:N]) -->
<!-- [FIGURE:2] Figure 2 : Avatar data selection. We sample screened clips for continued training (CT).
Reviewers assess a subset alongside commissioned performances and
synthesized interactions. Only accepted examples enter supervised fine-
tuning (SFT). Gray branches show rejections during screening and human
review. Ribbon widths are illustrative. -->
<!-- [FIGURE:3] Figure 3 : Avatar interaction synthesis. Each pair shows the performance
before (left) and after (right) the requested change. The avatar brings
a bouquet into view by hand in (a) and carries a tote out of frame in (b).
A reference image specifies the new outfit in (c) or the new setting
in (d) while the gesture continues. -->
<!-- [FIGURE:4] Figure 4 : Streaming architecture of Vidu S3-Avatar . Video, speech, and text
use separate token projections. The DiT mixes the streams with
block-causal joint attention and receives the diffusion timestep and
cached history. The video stream uses a dense FFN in the initial
block and sparse MoE thereafter. Audio and text use dense FFNs
throughout. -->
<!-- [FIGURE:5] Figure 5 : Self-Replay Forcing (SRF) training pipeline. (1) After a
gradient-free autoregressive rollout, we detach the preceding context 𝐡 < a \mathbf{h}_{<a} and re-noise a sampled chunk window [ a , b ] [a,b] . (2) The
block-causal DiT f θ ar f_{\theta}^{\mathrm{ar}} replays [ a , b ] [a,b] in a single
differentiable pass, where each chunk attends to 𝐡 < a \mathbf{h}_{<a} and to
current and earlier chunks in [ a , b ] [a,b] . (3) Recovered clean latents 𝐱 ^ 0 a : b \hat{\mathbf{x}}_{0}^{a:b} are concatenated with the detached preceding
latents 𝐱 ^ 0 0 : a \hat{\mathbf{x}}_{0}^{0:a} into a complete clean sequence 𝐱 ^ 0 \hat{\mathbf{x}}_{0} and supervised by ℒ DMD \mathcal{L}_{\mathrm{DMD}} and ℒ perc \mathcal{L}_{\mathrm{perc}} (Equation 4 ), with
gradients propagating unidirectionally from later to earlier chunks within [ a , b ] [a,b] without entering 𝐡 < a \mathbf{h}_{<a} . -->
<!-- [FIGURE:6] Figure 6 : FastVS 2 R-Avatar at inference. Each chunk uses
a single bidirectional DiT pass conditioned on aligned speech. The VAE
encoder re-encodes the last refined RGB frame of chunk i i as the clean
HR reference for chunk i + 1 i{+}1 . The decoder cache is dedicated to
streaming VAE decoding. Solid arrows show the data flow within a chunk.
Dashed arrows show context carried across chunks. -->
<!-- [FIGURE:7] Figure 7 : Inference infrastructure for Vidu S3-Avatar . The system combines efficient attention,
linear-layer quantization, kernel fusion and launch optimization, and multi-GPU
parallelism to enable real-time 1080p inference with a 130B+ MoE model on consumer GPUs. -->
<!-- [FIGURE:8] Figure 8 : Agentic system for Vidu S3-Avatar . The VLM agent sends its plan to the state
machine and receives the current state in return. The video generator combines
the visual prompt from the state machine with the speech generated by the Omni
dialogue model, the first frame, and the active reference images. -->
<!-- [FIGURE:9] Figure 9 : State and scene awareness and long-horizon task planning. The Vidu S3-Avatar video frames on the left show the character holding a bouquet in one hand and
waving with the other. The generated storyboards show the actions for a fan
dance (center) and the route of a walk along a sidewalk (right). -->
<!-- [FIGURE:10] Figure 10 : Synthesis of video pairs for five editing tasks. Each edited frame is
directly below its source frame at the same instant. In (a), the
subject and scene references are derived from the edited clip.
Reference images guide subject replacement (b), local object editing
(c) and style transfer (e). A text instruction specifies the wireframe
effect in (d). -->
<!-- [FIGURE:11] Figure 11 : Streaming architecture of Vidu S3-Editing . The source video, optional
reference images, and noisy target latents enter the video projection.
The editing instruction follows a separate text pathway. The DiT
combines the video and text streams through block-causal joint
attention and receives the diffusion timestep and cached history. -->
<!-- [FIGURE:12] Figure 12 : Data preparation for Vidu S3-Game .
Route 1 reconstructs coarse 3D proxies from (a) real 3D games and (b) live-action film via vision experts and a coding agent;
Route 2 (c) captures synthetic worlds offline and restyles them via image and V2V models;
(d) each pair conditions on a visually filtered, different-scene style reference. -->
<!-- [FIGURE:13] Figure 13 : Overview of Vidu S3-Game .
The coding agent creates and updates the game logic.
The engine renders low-fidelity RGB frames, which guide the streaming
renderer together with a separate style reference image. -->
<!-- [FIGURE:14] Figure 14 : Low-fidelity RGB gameplay proxies ( Game ) paired with
stylized renders ( Render ) in Vidu S3-Game . In each pair, the left frame
shows the native game output and the right frame shows the rendered
result. -->
<!-- [FIGURE:15] Figure 15 : Stereoscopic gameplay in Vidu S3-Game . Each scene occupies two
columns, one per eye. The top row shows low-fidelity RGB frames from the
game engine. The streaming neural renderer processes each stereo pair
jointly to produce the views in the bottom row. From left to right, the player
accepts a bowl, travels by boat through a cloud harbor, and practices
with a sword in a courtyard. -->
<!-- [FIGURE:16] Figure 16 : Overview and input statistics of S3-Bench. (a) Task hierarchy for 500 cases: Avatar (147), Editing (229), and Game (124; 89 rendering and 35 world-model cases, shown as Interactive control). Editing outer sectors show task-tag frequencies. (b) Task-duration distributions, normalized within each track; rendering and world-model tasks last 5 s and 10 s, respectively. (c) Available optional reference-image counts for Avatar and Editing, excluding the initial Avatar character image; bar heights are normalized within each suite. Annotations in (b,c) are case counts. -->
<!-- [FIGURE:17] Figure 17 : Human pairwise preference for camera motion on S3-Bench-Avatar (21 cases). Overall and six criteria are rated separately. Bars report direct case percentages: S3 preferred ( B / N B/N ), tied ( S / N S/N ), and baseline preferred ( G / N G/N ). -->
<!-- [FIGURE:18] Figure 18 : Human pairwise preference for mid-sequence changes on S3-Bench-Avatar (63 cases). Overall and nine criteria are rated separately. Bars report direct case percentages: S3 preferred ( B / N B/N ), tied ( S / N S/N ), and baseline preferred ( G / N G/N ). -->
<!-- [FIGURE:19] Figure 19 : Human pairwise preference for instantaneous changes on S3-Bench-Avatar (42 cases). Overall and nine criteria are rated separately. Bars report direct case percentages: S3 preferred ( B / N B/N ), tied ( S / N S/N ), and baseline preferred ( G / N G/N ). -->
<!-- [FIGURE:20] Figure 20 : Human pairwise preference for Speech-Driven Generation on S3-Bench-Avatar across 21 cases per baseline, with Overall and six individual criteria rated separately. Within each baseline column, triplets report direct case percentages for S3 preferred ( B / N B/N ), tied ( S / N S/N ), and baseline preferred ( G / N G/N ), from left to right. -->
<!-- [FIGURE:29] Figure 29 : Editing Overview (Local and Replacement Tasks). Representative editing examples showing reference inputs, source video frames, and edited outputs: (a) Hat Addition and Subject Replacement (add the veiled hat and use the reference dancer) and (b) Tie Removal and Background Replacement (remove the tie and use a night city street). -->
<!-- [FIGURE:30] Figure 30 : Human pairwise preference on S3-Bench-Editing for Overall and six individual criteria. Decart Lucy 2.6 uses 161 available cases; each other baseline comparison uses 229 cases. Within each baseline column, triplets report direct case percentages for S3 preferred ( B / N B/N ), tied ( S / N S/N ), and baseline preferred ( G / N G/N ), from left to right. -->
<!-- [FIGURE:31] Figure 31 : Editing Overview (Combined Tasks). Multi-aspect editing examples on source videos: (a) Cap Addition and Visual Effects (add the pink cap and white feathered wings), (b) Subject and Background Replacement (use the reference woman and a sandy beach), (c) Subject Replacement and Visual Effects (use the reference man and add the puppy filter), and (d) Background Replacement and Visual Effects (use the reference room and add pink hearts). -->
<!-- [FIGURE:32] Figure 32 : Editing Overview (Style and Replacement Tasks). Style transfer and replacement examples on source videos: (a) Ink Wash style transfer, (b) Warm Cream color restyling, (c) 3D Character Replacement and Visual Effects (replace the dancer with the reference 3D character and add a soft glow), and (d) Hoodie Replacement and Neon Night Restyling (swap in the hoodie in a Hong Kong neon night look). -->
<!-- [FIGURE:41] Figure 41 : City (Rendering Track). -->
<!-- [FIGURE:42] Figure 42 : Battlefield (Rendering Track). -->
<!-- [FIGURE:43] Figure 43 : Island (Rendering Track). -->
<!-- [FIGURE:44] Figure 44 : Papercut (World-Model Track). -->
<!-- [FIGURE:47] Figure 47 : Knitted Textile (World-Model Track). -->
<!-- [FIGURE:48] Figure 48 : Ink Wash (World-Model Track). -->
