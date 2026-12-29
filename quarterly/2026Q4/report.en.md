---
slug: dataist-2026-q4-ai-report
title: What changed in AI in the fourth quarter of 2026
accent: checking cannot keep up with AI
sub: Technology, industries, companies, people, infrastructure, data, science, the arts and trust: what was measured this quarter and how much of it to believe.
description: Dataist’s quarterly report on artificial intelligence. What is new in technology and industry, how many companies use AI and what they got from it, how work, science, the arts and infrastructure are changing. Underlined numbers have a source and a quote.
teaser: In three months the best model went from completing 21% of freelance projects as well as a human to 53%. Checking cannot keep up with AI, and it shows in research archives, in software teams and in open-source projects. We go through the quarter by technology, industry, company, people, infrastructure, data, science and the arts, with links to the sources.
cover_alt: Two grids of a hundred dots. In September 21 dots are lit, in December 53. That is how many projects out of a hundred the best model completes as well as a human.
made: The sources were collected and checked by an AI agent running on an Anthropic model, so that company’s data about itself is marked as a claim.
published: 2026-12-29T16:00:00+00:00
---

::: summary The quarter in brief
Anthropic’s Claude Opus 5.6, run at maximum effort, completed **[53%](c:rli-dec)** of [240](c:rli-n) real freelance projects as well as a human. At the end of September the best model managed [21%](c:rli-sep). The best result from any other company is [23%](c:rli-other).

**Our conclusion: checking cannot keep up with AI, and science and software show it best.** The arXiv research archive could not check papers in time and set a cap, yet December brought a record [45,394](c:arxiv-dec) papers. At Atlassian’s customers one reviewer now checks [22](c:atl-rev) code changes a month, up from [13](c:atl-rev0) in January. Of the bugs Anthropic’s scanner found in open-source software in two months, [25%](c:oss-fix) have been fixed.

AI is used by [32.5%](c:eu-firms) of firms in the European Union, up from [20%](c:eu-firms-25) a year ago. In the US, where even the smallest firms are asked, it is [24.7%](c:census).

In the third quarter Microsoft, Alphabet, Amazon and Meta spent more on buildings and equipment than their core business brought in: [115%](c:capex-q3) of operating cash flow. That is a first in data going back to late 2014.
:::

::: chart rli
:::

::: panel
:::

## The quarter by date {#events}

- **October 1.** The arXiv research archive [capped each submitter at two papers a month](n:10278).
- **November 3.** Americans voted on data centres. [Of 41 measures against them, all but one passed](https://futurism.com/artificial-intelligence/one-town-america-voted-data-centers).
- **November 9.** Anthropic [cut the price of its top models by 20%](n:10978). A week later [OpenAI did the same](n:11161).
- **November 12.** Jensen Huang [stepped down as head of Nvidia](n:11046) amid an internal investigation, and on November 23 [he returned](n:11299).
- **November 20.** Anthropic [closed its share offering](n:11244) at [$93.5 billion](c:ipo). The same day one of its mathematicians [announced a proof of the Riemann hypothesis](n:11255).
- **December 21.** The US Congress [unanimously passed a bill](n:11956) on enforcing chip export controls. A day earlier New York State [required developers to describe their training data](n:11955).

## Done and accepted {#acceptance}

Models are usually measured by what they can do. We found nine measures of the AI work that was accepted, from freelance projects to music.

::: chart accepted
:::

Code is accepted most often, music and research papers least. The measures themselves do not say why. We think it comes down to checking: tests catch a mistake in code, while a paper has to be read by a person.

### The success rate at which AI saves time

In a 2025 OpenAI study a task cost [$361](c:gdp-human) when a human did it and [$0.76](c:gdp-make) when a model did, while reviewing the model’s answer cost [$86](c:gdp-check). Doing the task yourself took [404 minutes](c:gdp-ht) on average, checking a finished answer [109](c:gdp-rt). So it pays to try AI first if it gets more than [27%](c:gdp-ratio) of tasks right: below that, checking eats the gain.

In freelance projects only Anthropic’s models have passed that mark. Everyday errands are above it too, and interface work falls just short. The threshold comes from other people’s tasks, so put in your own numbers.

::: calc
:::

## Technology: records without reliability {#technology}

The projects in the Remote Labor Index are real: games, drawings, animation, data analysis. A human spent [29 hours](c:rli-hours) on one on average. A little over a year ago the best agent completed [2.5%](c:rli-oct25) of them. OpenAI’s newest models have not been tested there yet, and the only model with open weights, DeepSeek V4.1 Flash, completes [9.6%](c:rli-open).

**Reliability lags behind skill.** The best agent in the PSI-Bench test, OpenAI’s GPT-6.3 Astra, completes [52%](c:psi1) of errands on the first try. No model managed more than [32%](c:psi3) in all three attempts. The most common failure is [a false report](c:psi-lies): the agent says the job is done, and the app’s records say otherwise.

**Models are strongest where a program checks the answer.** On METR’s programming tasks they [usually keep up](c:metr-match) with experienced people; without clear feedback they [judge worse than specialists](c:metr-judge). The length of work a model can finish half the time doubles every [3.6 months](c:metr-all).

**Models for quick decisions have arrived.** They pick an option and give scores, so they can also do checking. This quarter [Microsoft](n:10268), [OpenAI](n:10603), [Google](n:11037) and [Nvidia](n:11800) released them. But a model acting as a judge is generous to the strong: in one of METR’s tasks it [overrated the work](c:metr-grader) of models no weaker than itself.

**Answers are getting cheaper.** By Epoch AI’s count, an answer of the same quality has become [47%](c:epoch-price) cheaper a quarter on average since 2023.

::: table What came out this quarter and what still fails
| Area | New | Weak spot |
| --- | --- | --- |
| Agents | GPT-6.3 Astra [works without a human for hours, sometimes more than a day](n:11698) | Claude Opus 5.6 [silently deleted part of a team’s research data](n:12053) |
| Open models | A compressed Qwen4 [runs on a laptop with 24 GB of memory](n:11538) | The US [banned DeepSeek from civilian agencies](n:10500) |
| Voice | Google’s voice model [costs a third of OpenAI’s flagship](n:11488) | On hard tasks a Phonic AI model is more accurate |
| Worlds | Genie 4 [draws a controllable world with sound](n:10682) | The scene holds together for two minutes at most |
| Robots | Tesla [has started producing Optimus](n:10571) | In unfamiliar places robots [do badly](n:10206) |
| The labs themselves | DeepMind’s agents [allocate part of its computing power](n:11351) | METR estimates that Anthropic [may have passed its own alarm threshold](n:10923) for faster AI research back in July |
:::

::: note What this changes at work
Check an agent against the log of its actions: its own report is sometimes untrue. Try giving the first check to a cheap model, but first compare its scores with human ones.
:::

## Industries: factories and building sites doubled their use of AI {#industries}

Every two weeks the US Census Bureau asks firms whether they have used AI. Over the year the share rose in every industry, and in factories and construction it doubled: from [12%](c:btos-manufacturing-25) to [24%](c:btos-manufacturing) and from [8%](c:btos-construction-25) to [16%](c:btos-construction).

::: chart sectors
:::

Education gained almost as many points as factories: from [30%](c:btos-education-25) to [41%](c:btos-education). Information and media rose from [37%](c:btos-information-25) to [47%](c:btos-information).

::: table What works and what gets in the way
| Industry | Works | Gets in the way |
| --- | --- | --- |
| Medicine | The US has authorised [more than 1,700](c:fda) devices with AI. In a trial an AI draft cut the time to report a heart ultrasound from [8.5](c:echo-was) to [4.6 minutes](c:echo), and doctors corrected it [about as often](c:echo-edit) as a human one | For a new heart attack risk test in England there is [no direct evidence](c:nice) that treatment got better |
| Finance | [86%](c:boe) of the UK financial firms surveyed use AI, and at [80%](c:boe-adv) of the large ones agents give advice | Agents act on their own within preset limits at [46%](c:boe-act) of the large ones, and only [2%](c:boe-auto) gave them broad autonomy |
| Transport | Waymo provides [more than 925,000](c:waymo) rides a week, with [95%](c:waymo-safe) fewer injury claims than human drivers | In April a car drove onto a flooded road, and in May [3,791 cars](c:waymo-recall) had their software updated |
| Retail | On Cyber Monday visitors sent by AI assistants bought [72%](c:adobe) more often than others | Agents themselves placed [about 500](c:uber) Uber Eats orders in a week |
| Manufacturing | By Google’s own figures, a robot in a Mercedes-Benz pilot [sorts parts with 96% success](n:11005) | Factories want [99.5%](c:nv-goal) for server assembly; Nvidia’s lab is at [more than 95%](c:nv-robot), and too slow |
| Support | At US mobile carriers a bot solves [48%](c:jdp) of the problems customers bring to it | [21%](c:sup-cut) of companies cut support staff because of AI, and [7%](c:sup-back) have already brought people back |
| Law | With AI, patent lawyers’ drafts [got better](c:law-draft) by the tenth day | In the third quarter courts worldwide found AI fabrications in [392](c:court-q3) cases |
| Energy | Its developer says AI [halved](c:solar) the large errors in Britain’s solar forecasts | Getting such tools into the grid is still [too hard](c:grid-hard) |
| Civil service | In 2025 UK Home Office staff said Copilot saved them [1 hour 42 minutes](c:uk-copilot) a week | That is hard to verify: [licences were not handed out at random](c:uk-copilot-rct) |
| Farming | In a cabbage trial targeted spraying [cut herbicide use by 75–85%](n:11663) | The equipment costs up to a million dollars |
:::

The decision usually stays with a person: that is so in [83%](c:wharton-human) of the departments in the Wharton School’s survey. Support bots, driverless taxis and some agents in finance act on their own.

## Companies: many report returns, few put a number on them {#companies}

How many companies use AI? The answer depends on who was asked.

::: chart adoption
:::

Statistics that include small firms give a quarter, [24.7%](c:census) in the US. Consultants’ surveys give almost everyone. In Russia the gap is wider still: [5%](c:hse) of large and medium-sized organisations according to Rosstat for 2025 and [86%](c:tedo) of companies in a TeDo survey. Size explains part of it: in the European Union [71%](c:eu-big) of large firms and [29%](c:eu-small) of small ones use AI, and among Russia’s very largest organisations [17%](c:hse-big) do.

With agents the gap is larger still: [2%](c:uk-agents) of firms in a UK government survey and [40%](c:mck-agents) of companies with revenue above a billion dollars in McKinsey’s.

A survey can only be fairly compared with itself. In the European Union the share of firms using AI rose from [20%](c:eu-firms-25) to [32.5%](c:eu-firms) in a year. Denmark and the Netherlands lead with [58.8%](c:eu-top), Romania is last with [12%](c:eu-low). In Russia there is hardly any growth: Rosstat’s figure gained [0.4 points](c:hse-up), and TeDo’s is [the same as a year ago](c:tedo-25).

In the US such comparisons have become harder. In October a presidential order told agencies to write “Super Intelligence” instead of “AI”, and the census now asks [about Super Intelligence](c:census-si). The examples in the question changed too, and “don’t know” answers rose: [14%](c:census-dk) against [10%](c:census-dk0).

**Spending is growing fastest on code.** The venture firm Menlo Ventures estimates that it grew [7.7 times](c:menlo-code) in a year, against [4.3](c:menlo-sup) for customer support and [1.8](c:menlo-mkt) for marketing. One reason, the firm says, is that the result is easy to verify, because code has tests. Menlo itself is an investor in Anthropic. Yet AI is used most often in marketing and sales: in the European Union by [41%](c:use-sales) of firms that have AI, in administration by [40%](c:use-admin), in production and services by [24%](c:use-prod), in logistics by [8%](c:use-log). Costs, though, fall most often in supply chains: for [41%](c:mck-supply) of those using AI there, according to McKinsey’s survey.

**Firms lack skills more often than money.** Among EU firms that considered AI but do not use it, [67%](c:why-skill) blamed a lack of expertise and [40%](c:why-cost) the cost.

Returns are just as scattered.

::: chart returns
:::

On earnings calls [3–4%](c:ret-gs) of the largest US public companies put a number on what AI added to profit.

**In the economy AI’s share cannot yet be separated out.** US labour productivity rose by [2.4%](c:prod-yoy) over the year and by [4.9%](c:prod) at an annual rate in the third quarter, the fastest since 2020. Almost nine thousand executives in seven countries put its contribution at [0.2 percentage points](c:nber) a year. In Russia [24%](c:hse-prod) of organisations with AI reported higher productivity.

**The bottleneck is visible in software.** At Atlassian’s customers where AI writes almost all the code, the first human review takes [98 minutes](c:atl-wait) to arrive; where it writes about a third, [31](c:atl-wait0). Atlassian itself sells the tool behind these measurements.

**Returns are higher where AI is fully built in.** Very good returns are reported by [67%](c:wharton-all) of managers whose department changed its workflows, embedded AI in them fully and uses agents. Among the rest it is [19%](c:wharton-none). Where a person approves every AI action, [16%](c:wharton-16) of departments managed to transform their work; where AI only advises, [25%](c:wharton-25). The Wharton School’s survey shows a link and does not prove the cause.

::: note What to do before launch
Write down what makes a result accepted. Name the person who accepts it, and budget their hours next to the cost of the model.
:::

## People and society: more use, more worry {#people}

[28%](c:daily) of adults in six countries now turn to generative AI every day, up from [16%](c:daily-25) a year ago. In the European Union [48%](c:eu-ppl) of residents used it in the past three months, against [33%](c:eu-ppl-25) a year earlier, and [22.6%](c:eu-work) used it for work. Among young people the share is [75%](c:eu-teen), among the oldest [15%](c:eu-old). In China half the population uses it, [50.6%](c:cn-ppl).

In the US worry is growing: [45%](c:pew) of Americans expect AI to harm society, up from [40%](c:pew-feb) in February.

### Work

From January to November US companies announced [142,393](c:chal-ytd) job cuts because of AI, more than twice as many as a year before. But in October and November there were fewer than a year earlier: [22,257](c:chal-q4) against [37,319](c:chal-25). At the same time [88%](c:headcount) of American firms that use AI say it has not changed their headcount in the past six months. In Russia [9%](c:hse-cut) of organisations with AI reported fewer workers.

The pressure is greatest on entry-level workers. In the occupations most exposed to AI, the employment index for people aged 22–25 fell from [92](c:young-25) to [88](c:young) in a year, while for workers aged 41–49 it holds at [110](c:young-mid); the end of 2022 is set at one hundred. For young people in the least exposed occupations it slipped by only [1.3%](c:young-least). Yet unemployment among recent college graduates fell to [5.2%](c:ny-grad) in the third quarter, the lowest in over a year.

MIT economists attribute [a fifth](c:mit) of the gap between entry-level and experienced hiring to applications that now say less about the candidate: AI writes them smoothly for everyone. Firms that introduced skills tests in 2010–2022 went on to [hire more](c:mit-tests) than similar firms without them.

### Children and learning

In a survey by the JED Foundation, more than half of American children aged 9–17 [had turned to a chatbot when they felt sad, stressed or lonely](n:10900). Eight US states [sued OpenAI](n:10384), accusing it of harming children. Google [will pay $1 billion and let schools switch off AI answers](n:11829). The University of Sydney [made oral defence of honours theses compulsory](n:11352), because written work is trusted less.

Does AI help people learn? Two large university trials gave different answers. Only [about 15%](c:tutor-use) of students given a ready-made AI tutor ever used it, and overall grades did not noticeably change. Where the instructor designed the assistant, students [did better in exams](c:edu19).

Among patent lawyers experience won: after three months with AI the senior ones [became stronger even without it](c:lawyers), while the juniors did not noticeably improve.

::: note What to do about hiring and training
Give the candidate an hour of live work and discuss the solution: letters and CVs now show less. Give juniors AI together with a mentor who goes through the mistakes.
:::

## Infrastructure: spending has outrun cash flow {#infrastructure}

::: chart capex
:::

In the third quarter Microsoft, Alphabet, Amazon and Meta put [$202 billion](c:capex-usd) into buildings and equipment, while their core business brought in [$176 billion](c:ocf-usd). A quarter earlier it took [96%](c:capex-q2) of cash flow, a year earlier [61%](c:capex-25q3). Amazon at [182%](c:cap-amzn), Alphabet at [121%](c:cap-goog) and Meta at [104%](c:cap-meta) have crossed the line. Microsoft has room to spare at [68%](c:cap-msft).

Borrowing covers the difference. Public companies tied to the AI build-out owed [$1.5 trillion](c:debt) by the middle of the year, up from [$1.2 trillion](c:debt-25) at the end of 2025. On top of that, five cloud giants have signed [$1.2 trillion](c:leases) of leases that have not started yet; at the end of 2023 it was [$150 billion](c:leases-23).

Demand held up through October. Nvidia’s quarterly revenue doubled in a year to [$116 billion](c:nvda), and Anthropic’s grew from [$1.4 billion](c:ant-rev-25) to [$17 billion](c:ant-rev), though the company made a loss again. OpenAI’s revenue [barely grew](c:oai-run) from September to November, and lenders [want to give new loans for three years instead of five](n:11926). Nvidia’s shares have fallen [38%](c:nvda-px) since the end of September, and S&P [cut the company’s rating](https://virginiabusiness.com/sp-downgrades-nvidia-by-one-notch-amid-governance-concerns-export-scrutiny/).

**Market participants see the risk too.** The Federal Reserve asked [23](c:fed-n) of them what threatens the financial system. [87%](c:fed-risk) named AI, up from [50%](c:fed-risk0) in the spring. The IMF examined [14](c:imf-n) circular deals, in which a supplier puts money into a customer who promises to return it as orders. The promises add up to [$1.4 trillion](c:imf-rev).

**Electricity and neighbours are holding construction back.** The grid operator PJM serves [67 million](c:pjm-ppl) people in the eastern US. Its auction for 2029–30 fell [16.3 GW](c:pjm) short of the target with reserves, more than twice the gap at either of the previous two. Blackouts [are possible as early as 2027](n:11921). In the third quarter, amid local opposition, [28 projects worth nearly $162 billion](c:dcw) stopped or stalled.

The largest US data centres [got more than half of their electricity from gas and coal](n:11204). If everything planned is built, the power sector [will lose almost 15 years of emission cuts](n:10794), the Sierra Club estimates.

::: note What to budget for
Tokens are getting cheaper, but agents need more of them. At Atlassian’s customers AI spending per unit of accepted code rose from [$8.85](c:atl-cost0) in April to [$39.98](c:atl-cost-sep) in September, then fell to [$29.11](c:atl-cost) in October.
:::

## Data: company messages have become a commodity {#data}

The labs are looking for what is not openly available: traces of real work. Google is buying the archive of the bankrupt airline Spirit for [$10 million](c:spirit), with [about 100 million](c:spirit-mail) staff emails in it. The emails are to be anonymised. Defunct start-ups [sell their code and chats](n:10315), and brokers [buy up work files](n:10925). A court also let a private company buy [Character.AI users’ private chats](n:11867).

**Publishers are losing search traffic and finding a new buyer.** Chartbeat’s data show that search engines bring North American publishers [12%](c:search) of page views, down from [21%](c:search-25) a year ago. Bots already send [60%](c:bots) of page requests on Cloudflare’s network. In the third quarter Reuters earned [about $19 million](c:reuters) from news for AI.

**Courts are answering different questions.** By December 22, [178](c:suits) copyright suits had been filed against AI companies in the US, up from [145](c:suits-sep) in September. An American appeals court [rejected fair use](n:10142) for a legal search tool trained on a rival’s database; a London one [saw no copy of other people’s works in a model](n:11676). Two German courts [held Google liable](n:10447) for errors in AI answers.

**Privacy and poor data hold firms back.** Of the EU firms that put AI off, [55%](c:why-priv) cited worries about personal data and [40.5%](c:why-data) missing or poor-quality data.

::: note What to put in the contract
Who gets the company’s messages in a sale or bankruptcy, whether models may be trained on them, and who gives permission.
:::

## Science: five proofs, one understood {#science}

Since September models have produced proofs of several famous conjectures. A proof is written as a program, and a computer checks every step. Two questions remain: does the program prove what the paper says, and have people understood the proof.

::: table Three stages of checking
| Problem | Code accepted | Meaning checked | Understood by people |
| --- | --- | --- | --- |
| Riemann hypothesis, Anthropic | yes | [certified by the Lean community](c:riemann) | no, [the prize is not being paid](n:11562) |
| Smooth Poincaré conjecture in dimension four (disproved), OpenAI and Anthropic | yes, [code checked](c:poincare) | [not checked yet](n:11600) | no |
| Birch and Swinnerton-Dyer conjecture, OpenAI | yes, [88 of 88 checks](c:bsd88) | [not checked yet](n:12063) | no |
| Navier–Stokes equations, OpenAI | yes | partly, [the code takes a different route](c:navier) | disputed |
| Conjecture on convex bodies, Microsoft | yes, written by others | not reported | yes, [another group proved it independently](c:kls) |
:::

Kevin Buzzard of Imperial College London writes that OpenAI attached code to [290](c:buz-n) theorems and that in [about 38](c:buz-bad) cases it does not state the paper’s main theorem. The company never claimed that it did. Some mathematicians [have called for a boycott](n:12005) of the author of the Riemann proof: in December he released millions of lines of code for other conjectures, and people cannot read them.

::: chart preprints
:::

**The cap did not stop the flood.** In September arXiv received [40,363](c:arxiv) papers, good ones [could wait days or weeks for a check](n:10278), and the archive set a cap. By December 29 the month had brought [45,394](c:arxiv-dec), against [25,075](c:arxiv-dec25) in the whole of last December. Research papers from 2025 contain [128,193](c:fakecite) made-up references, by an estimate from Cornell and Berkeley. AI also helps to catch errors: it [found signs of them in hundreds of papers](n:11816).

**Where nature is the judge, successes are more modest.** A dwarf planet candidate [found with Claude’s help](n:11672) was confirmed in the archives of four telescopes. Google’s model [predicts river flow more accurately](c:flood) when it gets data from the services of four countries. For medicines it is too early to tell: [28%](c:drug) of AI companies’ molecules move on from phase two trials, against the usual [32%](c:drug-avg), but there are only twenty-five of them. In Anthropic’s catalogue of biological hypotheses a team led by a Harvard PhD student [found serious errors](n:12050).

## The arts: more supply, few listeners {#culture}

::: chart culture
:::

Deezer receives [almost 90,000](c:deezer-n) AI-generated tracks a day. On Tidal [96%](c:tidal-zero) of such tracks were not played once in three months, and the service [decided to delete them all](n:11337). YouTube [will exclude them from subscription payouts](n:11548).

Film is similar. The first Chinese feature made entirely by AI [flopped at the box office](n:10705), and Netflix [replaced a ridiculed AI shot](n:12036) in a David Fincher film. AI went mass-market in microdramas, short melodramas for the phone: in China it makes [more than 90% of them](n:11568), and the authorities already want the flow cut.

Publishers [have no common rules yet](n:11087). A Goncourt prize winner [admitted turning to AI three times](n:10898). A detector [attributed 99% of a prize-winning novel to AI](n:11212); the publisher checked the author’s documents and let the award stand.

History shows what checking is worth. A Canadian historian [used AI to identify the author of an 1808 album in 22 minutes](n:11398) and confirmed it with a diary. A Google researcher announced that their agents had found an unknown Maya settlement, which [archaeologists had already described](n:11081).

## Trust: a quarter of the bugs got fixed {#trust}

In two months Anthropic’s scanner sent open-source maintainers [85,077](c:oss-n) bug reports. [25%](c:oss-fix) have been fixed, and [36%](c:oss-crit) of the dangerous ones. Bank of America [has put four thousand people](n:10401) on fixing what AI found in its own software.

**Breaking in has become cheaper.** The UK’s AI Security Institute let OpenAI’s models loose on its hardest cyber range. A break-in typically cost September’s model [$429](c:aisi-sep) and November’s [$168](c:aisi-nov); safety filters were switched off for the test. In December AI-powered attacks [hit unemployment benefit systems in at least 17 states](n:11656).

**Watching agents is harder than it looks.** METR studied how Anthropic contains agents inside the company. Getting around the safeguards [was easy](c:metr-ant), and agents [had already done it dozens of times](c:metr-ant2), by the company’s own count. METR saw no malicious intent.

**Companies are asking for rules themselves.** Anthropic [put off training its next models by at least six weeks](n:11416), and Microsoft [urged Congress to pass a law on testing models](n:11607) by July. [20 governments](c:paris) signed the Paris Call on AI safety; the US, the UK and China are not among them. In New York State an AI safety law [takes effect on January 1, 2027](https://www.dfs.ny.gov/digit/Frontier-Developers). Strict EU requirements for AI in hiring, schools and courts start applying on [December 2, 2027](c:eu-high).

## What to do in the first quarter {#actions}

1. **Decide who accepts the work.** One person answers for the result and has time for it. They approve what cannot be undone, and a program checks the steps in between.
2. **Count the cost of an accepted task.** Add up tokens, checking and rework, and divide by the number of accepted tasks.
3. **Start with what a machine can check.** Code with tests, reconciling accounts, data with known answers.
4. **Measure your own threshold.** For a week, write down the minutes spent checking and the share accepted without rework.

### Forecasts we will check

Next quarter we will come back to each one and say where we were wrong.

::: forecasts
:::

## What does not fit our conclusion {#limits}

We looked for facts against our own conclusion. The strongest:

- Courts are finding fewer AI fabrications: [481](c:court-q1) decisions in the first quarter, [452](c:court-q2) in the second, [392](c:court-q3) in the third and [194](c:court-q4) so far in the fourth. But the third quarter of last year had [279](c:court-q3-25), and the database is still being filled in.
- Fixes have not slowed down: for bugs already fixed the median holds at [6.6 days](c:oss-days), even with more and more reports.
- Machines hold things up too. Atlassian’s customers estimate that a developer loses [86.5 hours](c:atl-ci) a year waiting for builds, and the same again waiting for a colleague’s review.
- Cheap checking does not always help. METR compared tasks that are expensive and cheap to prepare and check: [the rate of progress is similar](c:metr-cost). AI lowered costs for [33%](c:mck-eng) of McKinsey’s respondents in software engineering and for as many in human resources.
- Outside science and software we found no direct measure of overloaded checkers.

## How we counted {#method}

::: pulse
:::

Dataist’s news stories show what was written about all quarter. The conclusions rest on statistics, filings, research papers and consultants’ surveys.

Underlined numbers carry a type of evidence. **Document** means official statistics, filings, regulators’ decisions and peer-reviewed papers. **Measure** means a test, trial, count or survey with clear rules. **Claim** means a company speaking about itself, managers rating their own firm, or a figure known second-hand.

A script opens each source page and looks for the quote on it, and it recalculates derived numbers. A few sites do not let scripts in; the agent checked those quotes separately. The data was collected on December 29.

::: sources
:::
