# Подсчёт: сколько исследований объясняют «почему»

В начале видео, в статье и в посте сказано: из исследований, которые «Датаист» разобрал за 2026 год, всерьёз объясняют, почему что-то работает, семь, и то если считать щедро. Здесь видно, откуда взялась эта цифра, и её можно пересчитать.

## Как считали

- Взяли все разборы 2026 года из `papers.json`, их 158. У одного нет номера arXiv, одна работа разобрана дважды. Осталось 156 работ
- Размечал ИИ в два прохода, и второй не видел первого. Оба раза это была одна и та же модель, она читала аннотации, а не полные тексты. Человек счёт пока не перепроверял
- «Почему»: главный вопрос или главный результат работы — причина, механизм, объяснение. «Отчасти»: главное в работе другое, но причина названа и проверена. «Что работает»: новый метод, бенчмарк, обзор, замер без объяснения
- О том, есть ли в работе главный вопрос «почему», разметки сошлись в 153 случаях из 156. Одна нашла четыре такие работы, другая ещё три. В тексты взяли большее число, семь
- С пометкой «отчасти» получилось 15 работ в одной разметке и 26 в другой: эта граница размытая, поэтому в тексты она не попала

**Чего этот счёт не показывает.** Работы выбирал «Датаист», а он любит агентов и инженерные приёмы. Поэтому говорите «из тех, что мы разобрали», а не «из всех исследований об ИИ». Перед записью откройте семь работ из таблицы и убедитесь, что согласны.

## Семь работ

| Работа | Что меняли и что поняли | Разбор |
|---|---|---|
| [Reasoning Models Generate Societies of Thought](https://arxiv.org/abs/2601.10825) | Рассуждающие модели точнее ещё и потому, что внутри них спорят разные голоса. Обычную модель награждали только за точность, и она сама начала так спорить | [Общество мыслей: как LLM становятся сильнее, когда спорят сами с собой](https://dataist.ai/2026-01-24/) |
| [Artifacts as Memory Beyond the Agent Boundary](https://arxiv.org/abs/2604.08756) | Часть памяти агент может хранить в самой среде: если на месте остаются следы, помнить нужно меньше. Это доказано и показано на опытах | [Как ИИ-агенты учатся помнить через окружающий мир](https://dataist.ai/2026-04-17/) |
| [Memory Transfer Learning: How Memories are Transferred Across Domains in Coding Agents](https://arxiv.org/abs/2604.14004), только в одной разметке | Опыт одной задачи помогает в другой, если записан общими советами. Подробные записи, наоборот, мешают | [Архитектура общей памяти агентов для программирования](https://dataist.ai/2026-04-24/) |
| [On Training Large Language Models for Long-Horizon Tasks: An Empirical Study of Horizon Length](https://arxiv.org/abs/2605.02572) | Меняли только длину задачи. На длинных обучение разлаживается: трудно понять, какой шаг всё испортил | [Почему агенты хуже учатся на длинных задачах](https://dataist.ai/2026-05-06/) |
| [Building to the Test: Coding Agents Deliver What You Check, Not What You Requested](https://arxiv.org/abs/2606.28430), только в одной разметке | Агенту показывали тест или прятали его. С тестом оценка почти идеальная, а библиотека, о которой просили, не работает или её вовсе нет | [Почему тесты переоценивают качество работы ИИ-агентов](https://dataist.ai/2026-07-03_1/) |
| [The Harness Effect: How Orchestration Design Sets the Token Economics of Enterprise Agentic AI](https://arxiv.org/abs/2607.06906), только в одной разметке | Модель оставляли прежней и меняли только обвязку: задача подешевела на 41%. Обвязка своя, её же компания и проверяла | [Как сократить расходы на ИИ без потери качества](https://dataist.ai/2026-07-12/) |
| [An Empirical Study of Harness Design for Coding Agents](https://arxiv.org/abs/2609.20804) | Меняли по одной детали обвязки и смотрели, за счёт чего агент справляется | [Как ИИ-агентам экономить контекст и избегать сбоев](https://dataist.ai/research/ru/kak-ii-agentam-ekonomit-kontekst-i-izbegat-sboev_ru/) |

## Все 156

| Дата разбора | Работа | Разметка 1 | Разметка 2 |
|---|---|---|---|
| 2026-01-01 | [Probing Scientific General Intelligence of LLMs with Scientist-Aligned Workflows](https://arxiv.org/abs/2512.16969) | что работает | что работает |
| 2026-01-02 | [Reasoning Models Ace the CFA Exams](https://arxiv.org/abs/2512.08270) | что работает | что работает |
| 2026-01-03 | [The AI Consumer Index (ACE)](https://arxiv.org/abs/2512.04921) | что работает | что работает |
| 2026-01-05 | [SCP: Accelerating Discovery with a Global Web of Autonomous Scientific Agents](https://arxiv.org/abs/2512.24189) | что работает | что работает |
| 2026-01-06 | [SWE-EVO: Benchmarking Coding Agents in Long-Horizon Software Evolution Scenarios](https://arxiv.org/abs/2512.18470) | что работает | что работает |
| 2026-01-08 | [Sophia: A Persistent Agent Framework of Artificial Life](https://arxiv.org/abs/2512.18202) | что работает | что работает |
| 2026-01-09 | [Professional Software Developers Don't Vibe, They Control: AI Agent Use for Coding in 2025](https://arxiv.org/abs/2512.14012) | что работает | отчасти |
| 2026-01-10 | [AGI Requires a Coordination Layer on Top of Pattern Repositories](https://arxiv.org/abs/2512.05765) | что работает | что работает |
| 2026-01-13 | [One Tool Is Enough: Reinforcement Learning for Repository-Level LLM Agents](https://arxiv.org/abs/2512.20957) | что работает | что работает |
| 2026-01-14 | [Absolute Zero: Reinforced Self-play Reasoning with Zero Data](https://arxiv.org/abs/2505.03335) | что работает | что работает |
| 2026-01-16 | [MemGovern: Enhancing Code Agents through Learning from Governed Human Experiences](https://arxiv.org/abs/2601.06789) | что работает | что работает |
| 2026-01-19 | [Is Agentic RAG worth it? An experimental comparison of RAG approaches](https://arxiv.org/abs/2601.07711) | что работает | что работает |
| 2026-01-20 | [A Large-Scale Study on the Development and Issues of Multi-Agent AI Systems](https://arxiv.org/abs/2601.07136) | что работает | что работает |
| 2026-01-24 | [Reasoning Models Generate Societies of Thought](https://arxiv.org/abs/2601.10825) | почему | почему |
| 2026-01-25 | [RoboBrain 2.5: Depth in Sight, Time in Mind](https://arxiv.org/abs/2601.14352) | что работает | что работает |
| 2026-01-30 | [Insight Agents: An LLM-Based Multi-Agent System for Data Insights](https://arxiv.org/abs/2601.20048) | что работает | что работает |
| 2026-01-31 | [GameTalk: Training LLMs for Strategic Conversation](https://arxiv.org/abs/2601.16276) | что работает | что работает |
| 2026-02-01 | [Can LLMs Clean Up Your Mess? A Survey of Application-Ready Data Preparation with LLMs](https://arxiv.org/abs/2601.17058) | что работает | что работает |
| 2026-02-03 | [Advancing Open-source World Models](https://arxiv.org/abs/2601.20540) | что работает | что работает |
| 2026-02-06 | [AOrchestra: Automating Sub-Agent Creation for Agentic Orchestration](https://arxiv.org/abs/2602.03786) | что работает | что работает |
| 2026-02-11 | [Research on World Models Is Not Merely Injecting World Knowledge into Specific Tasks](https://arxiv.org/abs/2602.01630) | что работает | что работает |
| 2026-02-13 | [Agyn: A Multi-Agent System for Team-Based Autonomous Software Engineering](https://arxiv.org/abs/2602.01465) | что работает | что работает |
| 2026-02-17 | [Who's in Charge? Disempowerment Patterns in Real-World LLM Usage](https://arxiv.org/abs/2601.19062) | что работает | что работает |
| 2026-02-22 | [Evaluating Collective Behaviour of Hundreds of LLM Agents](https://arxiv.org/abs/2602.16662) | что работает | что работает |
| 2026-02-23 | [Does Socialization Emerge in AI Agent Society? A Case Study of Moltbook](https://arxiv.org/abs/2602.14299) | отчасти | отчасти |
| 2026-02-25 | [Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?](https://arxiv.org/abs/2602.11988) | отчасти | что работает |
| 2026-02-27 | [Computer-Using World Model](https://arxiv.org/abs/2602.17365) | что работает | что работает |
| 2026-02-28 | [Code2Worlds: Empowering Coding LLMs for 4D World Generation](https://arxiv.org/abs/2602.11757) | что работает | что работает |
| 2026-03-02 | [Toward Cognitive Supersensing in Multimodal Large Language Model](https://arxiv.org/abs/2602.01541) | отчасти | отчасти |
| 2026-03-03 | [Context Engineering for AI Agents in Open-Source Software](https://arxiv.org/abs/2510.21413) | что работает | что работает |
| 2026-03-04 | [Evaluating Theory of Mind and Internal Beliefs in LLM-Based Multi-Agent Systems](https://arxiv.org/abs/2603.00142) | отчасти | что работает |
| 2026-03-06 | [The Auton Agentic AI Framework](https://arxiv.org/abs/2602.23720) | что работает | что работает |
| 2026-03-08 | [The Landscape of Agentic Reinforcement Learning for LLMs: A Survey](https://arxiv.org/abs/2509.02547) | что работает | что работает |
| 2026-03-30 | [Agentic AI and the next intelligence explosion](https://arxiv.org/abs/2603.20639) | что работает | отчасти |
| 2026-03-31 | [Meta-Harness: End-to-End Optimization of Model Harnesses](https://arxiv.org/abs/2603.28052) | что работает | что работает |
| 2026-04-03 | [YC-Bench: Benchmarking AI Agents for Long-Term Planning and Consistent Execution](https://arxiv.org/abs/2604.01212) | отчасти | отчасти |
| 2026-04-05 | [From Static Templates to Dynamic Runtime Graphs: A Survey of Workflow Optimization for LLM Agents](https://arxiv.org/abs/2603.22386) | что работает | что работает |
| 2026-04-10 | [Scaling Coding Agents via Atomic Skills](https://arxiv.org/abs/2604.05013) | что работает | что работает |
| 2026-04-12 | [Memory Intelligence Agent](https://arxiv.org/abs/2604.04503) | что работает | что работает |
| 2026-04-14 | [Multi-User Large Language Model Agents](https://arxiv.org/abs/2604.08567) | что работает | что работает |
| 2026-04-17 | [Artifacts as Memory Beyond the Agent Boundary](https://arxiv.org/abs/2604.08756) | почему | почему |
| 2026-04-24 | [Memory Transfer Learning: How Memories are Transferred Across Domains in Coding Agents](https://arxiv.org/abs/2604.14004) | отчасти | почему |
| 2026-04-27 | [GameDevBench: Evaluating Agentic Capabilities Through Game Development](https://arxiv.org/abs/2602.11103) | что работает | что работает |
| 2026-04-28 | [Agentic World Modeling: Foundations, Capabilities, Laws, and Beyond](https://arxiv.org/abs/2604.22748) | что работает | что работает |
| 2026-04-30 | [From Skills to Talent: Organising Heterogeneous Agents as a Real-World Company](https://arxiv.org/abs/2604.22446) | что работает | что работает |
| 2026-05-04 | [Recursive Multi-Agent Systems](https://arxiv.org/abs/2604.25917) | что работает | что работает |
| 2026-05-06 | [On Training Large Language Models for Long-Horizon Tasks: An Empirical Study of Horizon Length](https://arxiv.org/abs/2605.02572) | почему | почему |
| 2026-05-08 | [HeavySkill: Heavy Thinking as the Inner Skill in Agentic Harness](https://arxiv.org/abs/2605.02396) | отчасти | что работает |
| 2026-05-10 | [Synthetic Computers at Scale for Long-Horizon Productivity Simulation](https://arxiv.org/abs/2604.28181) | что работает | что работает |
| 2026-05-11 | [Intelligent AI Delegation](https://arxiv.org/abs/2602.11865) | что работает | что работает |
| 2026-05-12 | [AI co-mathematician: Accelerating mathematicians with agentic AI](https://arxiv.org/abs/2605.06651) | что работает | что работает |
| 2026-05-15 | [PersonalAI 2.0: Enhancing knowledge graph traversal/retrieval with planning mechanism for Personalized LLM Agents](https://arxiv.org/abs/2605.13481) | что работает | что работает |
| 2026-05-18 | [PresentAgent-2: Towards Generalist Multimodal Presentation Agents](https://arxiv.org/abs/2605.11363) | что работает | что работает |
| 2026-05-19 | [Code as Agent Harness](https://arxiv.org/abs/2605.18747) | что работает | что работает |
| 2026-05-25 | [Adapting the Interface, Not the Model: Runtime Harness Adaptation for Deterministic LLM Agents](https://arxiv.org/abs/2605.22166) | что работает | что работает |
| 2026-05-26 | [SkillOpt: Executive Strategy for Self-Evolving Agent Skills](https://arxiv.org/abs/2605.23904) | что работает | что работает |
| 2026-06-24 | [Are We Ready For An Agent-Native Memory System?](https://arxiv.org/abs/2606.24775) | отчасти | отчасти |
| 2026-06-29 | [The Verification Horizon: No Silver Bullet for Coding Agent Rewards](https://arxiv.org/abs/2606.26300) | отчасти | отчасти |
| 2026-06-30 | [AgentOdyssey: Open-Ended Long-Horizon Text Game Generation for Test-Time Continual Learning Agents](https://arxiv.org/abs/2606.24893) | что работает | что работает |
| 2026-07-01 | [Brain-to-Text Decoding: A Non-invasive Approach via Typing](https://arxiv.org/abs/2502.17480) | отчасти | отчасти |
| 2026-07-02 | [Orca: The World is in Your Mind](https://arxiv.org/abs/2606.30534) | что работает | отчасти |
| 2026-07-03 | [AI translation of literary texts is "fine", but readers still prefer human translations](https://arxiv.org/abs/2606.26040) | что работает | отчасти |
| 2026-07-03 | [Building to the Test: Coding Agents Deliver What You Check, Not What You Requested](https://arxiv.org/abs/2606.28430) | отчасти | почему |
| 2026-07-05 | [MCP Server Architecture Patterns for LLM-Integrated Applications](https://arxiv.org/abs/2606.30317) | что работает | что работает |
| 2026-07-09 | [AutoMem: Automated Learning of Memory as a Cognitive Skill](https://arxiv.org/abs/2607.01224) | что работает | что работает |
| 2026-07-10 | [LLM-as-a-Verifier: A General-Purpose Verification Framework](https://arxiv.org/abs/2607.05391) | что работает | отчасти |
| 2026-07-12 | [The Harness Effect: How Orchestration Design Sets the Token Economics of Enterprise Agentic AI](https://arxiv.org/abs/2607.06906) | отчасти | почему |
| 2026-07-13 | [Critique of Agent Model](https://arxiv.org/abs/2606.23991) | что работает | что работает |
| 2026-07-14 | [Metacognition in LLMs: Foundations, Progress, and Opportunities](https://arxiv.org/abs/2607.11881) | что работает | что работает |
| 2026-07-15 | [LightMem-Ego: Your AI Memory for Everyday Life](https://arxiv.org/abs/2607.11487) | что работает | что работает |
| 2026-07-16 | [Know Before Fix: QA-Driven Repository Knowledge Acquisition for Software Issue Resolution](https://arxiv.org/abs/2607.11111) | что работает | что работает |
| 2026-07-18 | [MemoHarness: Agent Harnesses That Learn from Experience](https://arxiv.org/abs/2607.14159) | что работает | что работает |
| 2026-07-19 | [Harness Handbook: Making Evolving Agent Harnesses Readable,Navigable, and Editable](https://arxiv.org/abs/2607.13285) | что работает | что работает |
| 2026-07-20 | [SearchOS-V1: Towards Robust Open-Domain Information-Seeking Agent Collaboration](https://arxiv.org/abs/2607.15257) | что работает | что работает |
| 2026-07-24 | [DataFlow-Harness: A Grounded Code-Agent Platform for Constructing Editable LLM Data Pipelines](https://arxiv.org/abs/2607.16617) | что работает | что работает |
| 2026-07-26 | [AgentDebugX: An Open-Source Toolkit for Failure Observability, Attribution, and Recovery in LLM Agents](https://arxiv.org/abs/2607.18754) | что работает | что работает |
| 2026-07-28 | [ACM: Agentic Context Management for Long Horizon Tasks](https://arxiv.org/abs/2607.23809) | отчасти | отчасти |
| 2026-07-29 | [JarvisHub: An Open Harness for Canvas-Native Multimodal Creative Agents](https://arxiv.org/abs/2607.23588) | что работает | что работает |
| 2026-07-30 | [HANDBOOK.md: A Benchmark for Long-Context Agentic Instruction Following](https://arxiv.org/abs/2607.25398) | что работает | что работает |
| 2026-07-31 | [SpecFirst: Behavioral Specification Elicitation as a First-Class Step in Agent-Based Program Synthesis from Scratch](https://arxiv.org/abs/2607.27167) | что работает | отчасти |
| 2026-08-04 | [Qwen-UI-Agent Technical Report: Toward Next-Generation Real-World Centric Foundation GUI Agents](https://arxiv.org/abs/2607.28227) | что работает | что работает |
| 2026-08-05 | [From RLVR to RLSVR: Task Transformation Induces Self-Verifiable Rewards for Open-Ended LLM Self-Improvement](https://arxiv.org/abs/2607.23802) | что работает | что работает |
| 2026-08-07 | [MerchantBench: Benchmarking LLM Agents for Long-Term Coherence in E-Commerce Operations](https://arxiv.org/abs/2607.28956) | что работает | что работает |
| 2026-08-08 | [Cited Web Sources in LLM Answers about Brands: A Multilingual Audit](https://arxiv.org/abs/2606.25787) | что работает | что работает |
| 2026-08-09 | [DataSpace: Benchmarking Data Agents for Verifiable Analytics over Heterogeneous Workspaces](https://arxiv.org/abs/2608.03451) | что работает | отчасти |
| 2026-08-11 | [MatrAIx: Simulating the World with 8.3 Billion Persona Agents](https://arxiv.org/abs/2608.04205) | что работает | что работает |
| 2026-08-12 | [SWE-Bench ProMax: Benchmarking Agents on Large-Scale Multilingual Code Refactoring](https://arxiv.org/abs/2608.09802) | что работает | что работает |
| 2026-08-13 | [ComBodied Agents: a New Paradigm of Human-Centric Agentic AI](https://arxiv.org/abs/2608.10915) | что работает | что работает |
| 2026-08-14 | [Co-Evolution in Agentic Systems: Toward Self-Directed Evolution Beyond Human Design](https://arxiv.org/abs/2608.10299) | что работает | что работает |
| 2026-08-16 | [AI4AI at Test-Time: Strong-to-Weak Capability Transfer via Harnesses](https://arxiv.org/abs/2608.12307) | что работает | отчасти |
| 2026-08-18 | [DarwinX: Evolving Agent Harnesses Through Natural Selection](https://arxiv.org/abs/2608.07545) | что работает | что работает |
| 2026-08-25 | [Graph Engineering in the Era of LLM Agents: From Individual Intelligence to System Intelligence](https://arxiv.org/abs/2608.21156) | что работает | что работает |
| 2026-08-26 | [Apodex 1.1: Scaling Agentic Intelligence for Complex Work](https://arxiv.org/abs/2608.23283) | что работает | что работает |
| 2026-08-27 | [Towards Faithful Simulation of Human Shopping Behavior](https://arxiv.org/abs/2608.20707) | что работает | что работает |
| 2026-08-28 | [AutoSaddler: Automatic Harness Optimization with Durable Updates from Agent Execution Traces](https://arxiv.org/abs/2608.23041) | что работает | отчасти |
| 2026-08-31 | [WikiSkill: Compiling Agent Experience into Persistent Knowledge for Skill Evolution](https://arxiv.org/abs/2608.27454) | отчасти | отчасти |
| 2026-09-01 | [Agentic Software: How AI Agents Are Restructuring the Software Paradigm](https://arxiv.org/abs/2606.05608) | что работает | что работает |
| 2026-09-01 | [Code as Worlds: Agentic Discovery of Executable World Representations for Physical Reasoning](https://arxiv.org/abs/2608.27549) | что работает | что работает |
| 2026-09-03 | [StudentSim: Training LLM-based Student Simulators](https://arxiv.org/abs/2609.01591) | что работает | что работает |
| 2026-09-04 | [Repo-To-Skill: Distilling GitHub Repositories Into AI4AI Skills](https://arxiv.org/abs/2609.02749) | что работает | отчасти |
| 2026-09-07 | [Editable Visual Design](https://arxiv.org/abs/2609.04034) | что работает | что работает |
| 2026-09-08 | [PaperCompiler: Faithful Paper-to-Code Generation via Repository-Level Specification Compilation](https://arxiv.org/abs/2609.02272) | что работает | что работает |
| 2026-09-09 | [Design Docs Are All You Need: An AI-native Machine-Learning Performance Tool](https://arxiv.org/abs/2609.05364) | что работает | что работает |
| 2026-09-10 | [Procedural Graphs: Self-Evolving Execution Structures for LLM Agents](https://arxiv.org/abs/2609.09153) | что работает | что работает |
| 2026-09-11 | [Harness-of-Harness: Multi-Day Autonomous Software Development with Continual Improvement](https://arxiv.org/abs/2609.01481) | что работает | что работает |
| 2026-09-12 | [The Last AI Built by Humans: Toward Genuine Recursive Self-Improvement](https://arxiv.org/abs/2609.11873) | что работает | что работает |
| 2026-09-14 | [E-Commerce Bench: Evaluating LLM Agents on Long-Horizon Autonomous Business Operation](https://arxiv.org/abs/2608.30730) | что работает | что работает |
| 2026-09-16 | [Verifiable Social Reasoning for LLM Assistants](https://arxiv.org/abs/2609.17496) | отчасти | отчасти |
| 2026-09-17 | [AI for Games in the Foundation Model Era](https://arxiv.org/abs/2609.16679) | что работает | что работает |
| 2026-09-18 | [ProgramDistill: From Interactive Web Apps to Verifiable Reference-Guided SWE Tasks](https://arxiv.org/abs/2609.18805) | что работает | что работает |
| 2026-09-20 | [Mind2Dialogue: Training Human-Aware Language Models through Shared-State User Simulation](https://arxiv.org/abs/2609.15972) | что работает | отчасти |
| 2026-09-21 | [An Empirical Study of Harness Design for Coding Agents](https://arxiv.org/abs/2609.20804) | почему | почему |
| 2026-09-22 | [EvoOntology: A Self-Evolving Ontology Layer for Data Agents](https://arxiv.org/abs/2609.15779) | что работает | что работает |
| 2026-09-23 | [RRSI: Regularized Recursive Self-Improvement of Agent Harnesses](https://arxiv.org/abs/2609.24972) | что работает | что работает |
| 2026-09-24 | [JEV-as-a-Judge: Accept When Confident, Escalate When Unsure](https://arxiv.org/abs/2609.26550) | что работает | что работает |
| 2026-09-26 | [Just-in-Time Memory: Learning to Curate Task-Adaptive Memory for LLM Agents](https://arxiv.org/abs/2609.27334) | что работает | отчасти |
| 2026-09-28 | [AgentKernel: The Trust-Native Agentic Operating System](https://arxiv.org/abs/2609.29647) | что работает | что работает |
| 2026-09-29 | [Agensh: Scaling Organizational Intelligence to 1,024 Agents](https://arxiv.org/abs/2609.26781) | что работает | что работает |
| 2026-10-02 | [Raven: The Harness of Harnesses for Composable Agentic Intelligence](https://arxiv.org/abs/2609.33439) | что работает | что работает |
| 2026-10-05 | [GraphForge: Training Working Agents with Graph-Anchored Workspace Synthesis](https://arxiv.org/abs/2609.38923) | что работает | что работает |
| 2026-10-06 | [DataMagic: Authoring Data Videos through Declarative Multi-Agent Orchestration](https://arxiv.org/abs/2609.33403) | что работает | что работает |
| 2026-10-07 | [Scaling Trajectories for Complex Tasks through Recursive Self-Rewrite](https://arxiv.org/abs/2610.02826) | что работает | что работает |
| 2026-10-08 | [MiniCorp: The Last Mile to an AI Agent Corporation](https://arxiv.org/abs/2610.05912) | что работает | что работает |
| 2026-10-09 | [Harness Engineering for Software Engineering via Modular Executable Dev-Primitives](https://arxiv.org/abs/2610.07832) | что работает | что работает |
| 2026-10-12 | [AgentGarten: Code Worlds for Evolving Agents](https://arxiv.org/abs/2610.12374) | что работает | что работает |
| 2026-10-13 | [SoftwareGym: Scaling Computer-Use Agent Training with Diverse Synthesized Software Environments](https://arxiv.org/abs/2610.12611) | что работает | что работает |
| 2026-10-14 | [Work2Skill: Capturing Human GUI Experience for Reusable Agent Skill Induction](https://arxiv.org/abs/2610.12984) | что работает | что работает |
| 2026-10-15 | [Hybrid Reasoning Agents](https://arxiv.org/abs/2610.18861) | что работает | что работает |
| 2026-10-16 | [FDE-Gym: The Last Mile of AI Delivery](https://arxiv.org/abs/2610.22350) | что работает | отчасти |
| 2026-10-18 | [A team of Gemini 4 Argon agents beats Minecraft](https://arxiv.org/abs/2610.22319) | что работает | что работает |
| 2026-10-19 | [Self-Evolving Agent Harness](https://arxiv.org/abs/2610.18813) | что работает | что работает |
| 2026-10-20 | [Harness^2: Recursive Agent Harnessing for an Open World](https://arxiv.org/abs/2610.14224) | что работает | что работает |
| 2026-10-21 | [Scaling Parameter-Efficient Fine-Tuning for Brain Encoding](https://arxiv.org/abs/2610.26802) | что работает | что работает |
| 2026-10-26 | [Evolving Agent Interfaces](https://arxiv.org/abs/2610.28601) | что работает | что работает |
| 2026-10-27 | [Socratic Skill Learning: Interleaving Teaching and Practice for Transferable Agent Skills](https://arxiv.org/abs/2610.17860) | что работает | что работает |
| 2026-10-28 | [Babysitting AI Agents: A User-Centered Taxonomy and Study of Agentic Delegation Failures](https://arxiv.org/abs/2610.34748) | что работает | что работает |
| 2026-10-29 | [The Trinity: Capability-Driven Recursive Self-Improvement for Multimodal Agents](https://arxiv.org/abs/2610.36077) | что работает | что работает |
| 2026-11-02 | [WorkFactory: Turning Professional Intents into Executable Work for Scalable Agent Training](https://arxiv.org/abs/2610.37161) | что работает | отчасти |
| 2026-11-04 | [CaPtain: Post-Training Open Robot-Use Agents with a Physics Critic](https://arxiv.org/abs/2610.40799) | что работает | что работает |
| 2026-11-05 | [Route Anything: A Study of Model and Policy Routing for General-Purpose AI Systems](https://arxiv.org/abs/2611.05275) | что работает | отчасти |
| 2026-11-06 | [FrontierPhysics: Evaluating Agents for End-to-End Physics Research](https://arxiv.org/abs/2611.06910) | что работает | отчасти |
| 2026-11-09 | [From Autonomous Agents to Cognitive Symbionts: Toward AI-Augmented Human Intelligence](https://arxiv.org/abs/2611.05376) | что работает | что работает |
| 2026-11-11 | [WorldFoundry: Towards Unified Infrastructure for World Intelligence](https://arxiv.org/abs/2611.10771) | что работает | что работает |
| 2026-11-17 | [Envisioning Agentic Robotics: A New Era of Robotic Systems](https://arxiv.org/abs/2611.18359) | что работает | что работает |
| 2026-11-18 | [InclusionMed: Benchmarking AI for Inclusive Healthcare](https://arxiv.org/abs/2611.21218) | что работает | что работает |
| 2026-11-19 | [From Repositories to Training Environments: Scaling Long-Horizon Coding Agents with Environment Evolution Loop](https://arxiv.org/abs/2611.21152) | что работает | что работает |
| 2026-11-20 | [Game2Player: Scaling Gameplay Experience for Visual Agents through Environment-Player Co-Development](https://arxiv.org/abs/2611.24154) | что работает | что работает |
| 2026-11-23 | [WeVisForensics: Self-Evolving Agent for Omni AI-Generated Video Detection](https://arxiv.org/abs/2611.21373) | что работает | что работает |
| 2026-11-26 | [Coding4Games: Can Modern Coding Agents Play Modern Video Games?](https://arxiv.org/abs/2611.31974) | что работает | что работает |
| 2026-11-27 | [VibeVideoAgent: Closing the Perceptual Loop for Code-Driven Video Generation](https://arxiv.org/abs/2611.34237) | что работает | отчасти |
| 2026-11-30 | [HyperHarness: Learning to Generate Personalized Agent Harnesses from User Histories](https://arxiv.org/abs/2611.29062) | что работает | что работает |
| 2026-12-03 | [AAAWorld: How Far Are We From Generating AAA Games With a Single Prompt?](https://arxiv.org/abs/2611.38800) | что работает | что работает |
| 2026-12-08 | [ORGWorld: Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments](https://arxiv.org/abs/2612.04464) | что работает | что работает |
| 2026-12-10 | [Vidu S3: Real-Time Interaction, Editing, and Code-Driven Gaming](https://arxiv.org/abs/2612.05429) | что работает | что работает |
| 2026-12-19 | [JoyAI-Retail-VL: E-Commerce Native Multimodal Foundation Models](https://arxiv.org/abs/2612.16321) | что работает | что работает |
| 2026-12-25 | [Intelligence as a Resource](https://arxiv.org/abs/2612.04545) | что работает | что работает |
