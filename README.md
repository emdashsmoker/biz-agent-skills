# biz-agent-skills

Agent Skills that support the work of planners, consultants and analysts, from logical thinking to analysis and report writing. Every skill ships as a Korean original and an English translation. The Korean originals follow the document conventions of Korean public agencies and companies.

기획자, 컨설턴트, 분석가의 업무를 논리적 사고부터 분석과 보고서 작성까지 지원하는 에이전트 스킬 모음입니다. 모든 스킬은 한국어 원본과 영어 번역본을 함께 제공합니다. 한국어 원본은 한국 공공기관과 기업의 문서 관행을 기준으로 작성했습니다.

<p align="center">
<img src="assets/readme/report-anatomy.png" width="48%" alt="A report page whose title, sentences, figures and chart each follow a writing standard, with the skills that apply it">
<img src="assets/readme/logic-tree.png" width="48%" alt="A logic tree with the conclusion at the top, evidence grouped by a single criterion and premises reduced to verified facts">
</p>

<details>
<summary><b>English</b></summary>

## Skills

A skill whose name ends in `-lite` is a lite edition: the same function with shorter instructions and lower token use.

### Research

- [`environment-analysis`](skills/environment-analysis/): Researches the macro environment, industry, internal capability and benchmarks, then turns them into sourced facts and implications.
- [`environment-analysis-lite`](skills/environment-analysis-lite/): Lite edition of `environment-analysis`.
- [`five-forces`](skills/five-forces/): Analyzes the competition in an industry with Michael Porter's Five Forces framework.
- [`biz-news-brief`](skills/biz-news-brief/): Turns the latest domestic and international business news into a daily, weekly or monthly briefing with a link to each original, implications and an outlook.
- [`source-check`](skills/source-check/): Answers only from the files you provide and from searched sources that pass a quality filter.
- [`digest`](skills/digest/): Turns web pages, documents, audio and video into minutes, briefings, reports or translations. [Samples](skills/digest/demo/en/)
- [`md-parser`](skills/md-parser/): Converts PDF, HWP, HWPX, Office files, web pages, captions and more into Markdown.

### Analysis and visualization

- [`practical-calc`](skills/practical-calc/): Runs practical calculations such as CAGR, NPV, B/C, IRR, AHP and financial ratios as reproducible Python scripts.
- [`practical-calc-lite`](skills/practical-calc-lite/): Lite edition of `practical-calc`.
- [`cagr`](skills/cagr/): Calculates a compound annual growth rate from two points in time.
- [`practical-stats`](skills/practical-stats/): Designs and runs practical statistical analysis of surveys and secondary data around the decision it must inform.
- [`network-analysis`](skills/network-analysis/): Runs social network analysis with NetworkX code and charts. [Samples](skills/network-analysis/demo/en/)
- [`network-analysis-lite`](skills/network-analysis-lite/): Lite edition of `network-analysis`.
- [`ontology-modeling`](skills/ontology-modeling/): Designs definitions, classes and relations without overlaps or gaps, and builds an OWL ontology when needed. [Samples](skills/ontology-modeling/demo/en/)
- [`dataframe-ops`](skills/dataframe-ops/): Turns plain-language or cell-reference requests about tables into pandas code and runs it. [Samples](skills/dataframe-ops/demo/en/)
- [`chart`](skills/chart/): Settles the message first, then builds static report charts with matplotlib. [Samples](skills/chart/demo/en/)
- [`biz-code-style`](skills/biz-code-style/): Sets how coding, analysis and chart work runs and how the outputs look. [Samples](skills/biz-code-style/demo/en/)
- [`biz-code-style-lite`](skills/biz-code-style-lite/): Lite edition of `biz-code-style`.
- [`biz-code-explainer`](skills/biz-code-explainer/): Explains source code from a business point of view with process and architecture diagrams, and checks every element against the lines of code it stands for. [Samples](skills/biz-code-explainer/demo/en/)
- [`grand-viz-style`](skills/grand-viz-style/): Sets the visual direction for rich, formal slides at large project briefings, policy announcements and vision ceremonies of Korean public institutions and large corporations. [Samples](skills/grand-viz-style/demo/en/)

### Planning

- [`strategy-builder`](skills/strategy-builder/): Builds an organization's strategy framework step by step, from environment analysis to performance indicators. [Samples](skills/strategy-builder/demo/en/)
- [`rfp-strategy`](skills/rfp-strategy/): Analyzes a request for proposal and builds a bid strategy.
- [`project-plan`](skills/project-plan/): Writes a project overview and a WBS for a project under contract. [Samples](skills/project-plan/demo/en/)
- [`think-review`](skills/think-review/): Finds the holes in plans, arguments and documents through thinking lenses picked to match the content, such as first principles, root cause and logic, and gives a direction for improvement. [Samples](skills/think-review/demo/en/)
- [`think-review-lite`](skills/think-review-lite/): Lite edition of `think-review`.
- [`ground-up-thinking`](skills/ground-up-thinking/): Doubts premises, conventions and authorities down to their base and rebuilds the conclusion from facts. Keeps each definition, scope and criterion to one meaning throughout the output.
- [`decision-map`](skills/decision-map/): Supports decisions during LLM automation and is not meant for academic research or theoretical validation. Fixes the criteria and their order of importance first, compares alternatives one criterion at a time, and records the adopted alternative with the reasons.
- [`decision-panel`](skills/decision-panel/): Adapts the analytic hierarchy process (AHP) to decisions during LLM automation and is not meant for academic research or theoretical validation. AI evaluators compare alternatives in pairs, a script calculates the scores, and the adopted alternative is recorded with the reasons.

### Writing

- [`logical-write`](skills/logical-write/): Writes and revises Korean outline-style (gaejosik) reports in a Markdown hierarchy. [Samples](skills/logical-write/demo/en/)
- [`logical-write-lite`](skills/logical-write-lite/): Lite edition of `logical-write`.
- [`clear-comm`](skills/clear-comm/): Writes emails, replies, feedback and announcements that put the point first. [Samples](skills/clear-comm/demo/en/)
- [`pre-delivery-check`](skills/pre-delivery-check/): Checks and fixes a draft before delivery in the order of structure, logic, evidence, expression and disclosure suitability. Reports a defect list when asked for review results.
- [`tidy-grammar`](skills/tidy-grammar/): Checks and corrects grammar in Korean and English text, including the endings and particle omission of Korean outline-style (gaejosik) items.
- [`tidy-grammar-lite`](skills/tidy-grammar-lite/): Lite edition of `tidy-grammar`.
- [`slop-proof`](skills/slop-proof/): Finds and fixes the stock phrasing of language models. [Samples](skills/slop-proof/demo/en/)
- [`no-meta-commentary`](skills/no-meta-commentary/): Removes meta-commentary about the text, the writing process, the writer or the user's request, and unrequested reverse statements such as counterexamples and reverse logic. [Samples](skills/no-meta-commentary/demo/en/)
- [`no-meta-commentary-lite`](skills/no-meta-commentary-lite/): Lite edition of `no-meta-commentary`.
- [`no-jargon`](skills/no-jargon/): Rewrites jargon so that readers outside the field can follow. [Samples](skills/no-jargon/demo/en/)
- [`onto-mece`](skills/onto-mece/): Checks classifications, hierarchies and definitions in a text for overlaps and gaps. [Samples](skills/onto-mece/demo/en/)
- [`fx-krw`](skills/fx-krw/): Adds a Korean won equivalent next to each foreign currency amount. [Samples](skills/fx-krw/demo/en/)

### Working setup

- [`lean-work`](skills/lean-work/): Cuts a work process to the minimum steps and focuses each slide, chart and paragraph on one message, handling elements in the order of eliminate, combine, rearrange and simplify (ECRS).
- [`methodical-work`](skills/methodical-work/): Settles the purpose, scope and completion criteria of a task first. Checks the output of each stage against evidence such as execution results or source text, and reviews the final output before delivery.
- [`long-task-ledger`](skills/long-task-ledger/): Records long multi-step agent work so it can resume after a truncated conversation or a new session.
- [`pref-architect`](skills/pref-architect/): Designs short always-on instructions and on-demand modular skills through an interview.
- [`skill-forge`](skills/skill-forge/): Builds, combines and manages skills and agent instructions, and guides how to use each skill.
- [`offline-deps-builder`](skills/offline-deps-builder/): Builds dependency skills that carry the libraries, fonts and models another skill would download at run time.

## Installation

A category plugin is a zip file that installs the skills of one category together. It works in harnesses (programs that run a model as an agent) that follow the [Agent Plugins](https://agent-plugins.org/specification) standard and in Claude. Install individual skills when you need only some of them or when your harness does not support plugins.

### Category plugins

| Category | Full | Lite | Full and lite |
|---|---|---|---|
| Research | [Download](plugins/research/biz-agent-skills-research-en-plugin.zip?raw=true) | [Download](plugins/research/biz-agent-skills-research-lite-en-plugin.zip?raw=true) | [Download](plugins/research/biz-agent-skills-research-all-en-plugin.zip?raw=true) |
| Analysis and visualization | [Download](plugins/analysis-and-visualization/biz-agent-skills-analysis-and-visualization-en-plugin.zip?raw=true) | [Download](plugins/analysis-and-visualization/biz-agent-skills-analysis-and-visualization-lite-en-plugin.zip?raw=true) | [Download](plugins/analysis-and-visualization/biz-agent-skills-analysis-and-visualization-all-en-plugin.zip?raw=true) |
| Planning | [Download](plugins/planning/biz-agent-skills-planning-en-plugin.zip?raw=true) | [Download](plugins/planning/biz-agent-skills-planning-lite-en-plugin.zip?raw=true) | [Download](plugins/planning/biz-agent-skills-planning-all-en-plugin.zip?raw=true) |
| Writing | [Download](plugins/writing/biz-agent-skills-writing-en-plugin.zip?raw=true) | [Download](plugins/writing/biz-agent-skills-writing-lite-en-plugin.zip?raw=true) | [Download](plugins/writing/biz-agent-skills-writing-all-en-plugin.zip?raw=true) |
| Working setup | [Download](plugins/working-setup/biz-agent-skills-working-setup-en-plugin.zip?raw=true) | None | None |

- The full plugin holds the skills without `-lite` in their names. Choose it to work with the detailed instructions.
- The lite plugin holds the `-lite` skills and the skills that have no lite edition. Choose it to lower token use.
- The "Full and lite" plugin holds every skill in the category. An agent can run either edition for the same request, so state in your request which skill you want.
- "None" marks a category without `-lite` skills. The full plugin of that category holds every skill in the category.
- Choose one plugin for each category you need. The plugin installs all of its skills, so skip individual installation.
- The links in the table download the English editions. The same table in the Korean section of this page links to the Korean editions.
- The SHA-256 checksums are in `SHA256SUMS.txt` in each category folder of [`plugins/`](plugins/).

### Individual skills

Each skill folder holds the install packages, a checksum file and the plugin folders.

```
skills/<skill-name>/
├── <skill-name>-ko.skill         Korean skill package
├── <skill-name>-en.skill         English skill package
├── <skill-name>-ko-plugin.zip    Korean plugin package
├── <skill-name>-en-plugin.zip    English plugin package
├── SHA256SUMS.txt                SHA-256 checksums of the packages
├── ko/                           Korean plugin folder (skill in ko/skills/<skill-name>/)
└── en/                           English plugin folder (skill in en/skills/<skill-name>/)
```

- A `.skill` file is a zip archive of the skill folder. Where only `.zip` uploads are accepted, rename the extension to `.zip`.
- A `-plugin.zip` file installs the skill in harnesses that support plugins.
- The `.skill` file and the `-plugin.zip` file hold the same skill, so install only one of them.
- To install from a folder, download this repository and copy `en/skills/<skill-name>/` into your harness's skills folder. For the Korean edition, copy `ko/skills/<skill-name>/`.

### Before you install

- The Korean and English editions of a skill share one skill name, so install only one of them.
- On claude.ai, skills that run code cannot install their dependencies at run time when access to outside addresses such as GitHub is blocked or the organization account does not allow network access in the code execution container. In that case, use [`offline-deps-builder`](skills/offline-deps-builder/) in an environment with network access to build a dependency skill that holds the required files. Then load the dependency skill together with the original skill.

## Updates

Changes are recorded in [CHANGELOG.md](CHANGELOG.md).

## Limitations

- Testing used the latest versions of Claude Opus and Claude Fable. Results may differ with other models and environments.
- Testing did not cover every edge case, and some skills have had limited testing.
- Some skills may duplicate functions of other skills.
- Skills that run code need a code execution environment and network access.
- Laws, public programs and methods in the skills reflect the time of writing.
- The English editions are translations. Rules about Korean grammar and Korean document conventions may behave differently from the original.

## Disclaimer

The skills come as they are, without any warranty. Correct operation in every environment is not guaranteed. The end user bears responsibility for using the skills and their output.

본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다. (This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.) Hangul, Hancom Office and HWPX are trademarks of Hancom Inc. The skills in this repository are not affiliated with Hancom Inc.

## License

[GPL-3.0-or-later](LICENSE). Copyright (C) 2026 Em Dash Smoker.

Each skill carries its own `LICENSE` and `NOTICE.md`. Under the output exception in `NOTICE.md`, the documents, charts and other files you make with a skill are free of GPL terms. The sample files in the `demo/` folders are licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Packages, fonts and models that a skill installs at run time keep their own licenses. When a skill uses such items, the "Third-party software" section of its `NOTICE.md` lists them with their licenses.

</details>

<details>
<summary><b>한국어</b></summary>

## 스킬 목록

이름 끝에 `-lite`가 붙은 스킬은 같은 기능을 유지하면서 지침 분량을 줄여 토큰 사용량을 낮춘 경량판입니다.

### 조사

- [`environment-analysis`](skills/environment-analysis/): 거시환경, 산업, 내부 역량, 벤치마킹 사례를 조사해 출처가 있는 팩트와 시사점으로 정리합니다.
- [`environment-analysis-lite`](skills/environment-analysis-lite/): `environment-analysis`의 경량판입니다.
- [`five-forces`](skills/five-forces/): 마이클 포터의 5-Forces 프레임워크로 산업의 경쟁환경을 분석합니다.
- [`biz-news-brief`](skills/biz-news-brief/): 국내외 최신 뉴스와 비즈니스 동향을 일간, 주간, 월간 브리핑으로 정리하고 원문 링크, 시사점, 전망을 함께 제시합니다.
- [`source-check`](skills/source-check/): 사용자가 제공한 파일과 품질 기준을 통과한 검색 출처만으로 답합니다.
- [`digest`](skills/digest/): 웹 페이지, 문서, 음성, 영상을 회의록, 브리핑, 보고서, 번역문으로 정리합니다. [예시](skills/digest/demo/ko/)
- [`md-parser`](skills/md-parser/): PDF, HWP, HWPX, 오피스 파일, 웹 페이지, 자막 등을 마크다운으로 변환합니다.

### 분석 및 시각화

- [`practical-calc`](skills/practical-calc/): CAGR, NPV, B/C, IRR, AHP, 재무비율 같은 실무 계산을 재현 가능한 파이썬 스크립트로 수행합니다.
- [`practical-calc-lite`](skills/practical-calc-lite/): `practical-calc`의 경량판입니다.
- [`cagr`](skills/cagr/): 두 시점의 값으로 연평균 성장률을 계산합니다.
- [`practical-stats`](skills/practical-stats/): 설문조사와 2차 자료를 다루는 실무 통계 분석을 의사결정 목적에 맞춰 설계하고 수행합니다.
- [`network-analysis`](skills/network-analysis/): NetworkX 코드와 그림으로 소셜 네트워크 분석을 수행합니다. [예시](skills/network-analysis/demo/ko/)
- [`network-analysis-lite`](skills/network-analysis-lite/): `network-analysis`의 경량판입니다.
- [`ontology-modeling`](skills/ontology-modeling/): 개념 정의, 분류, 관계를 중복과 누락 없이 설계하고 필요한 경우 OWL 온톨로지를 구축합니다. [예시](skills/ontology-modeling/demo/ko/)
- [`dataframe-ops`](skills/dataframe-ops/): 자연어나 엑셀식 좌표로 받은 표 데이터 요청을 pandas 코드로 변환해 실행합니다. [예시](skills/dataframe-ops/demo/ko/)
- [`chart`](skills/chart/): 전달할 메시지를 먼저 확정한 뒤 matplotlib으로 보고서용 정적 차트를 작성합니다. [예시](skills/chart/demo/ko/)
- [`biz-code-style`](skills/biz-code-style/): 코딩, 데이터 분석, 차트 작업의 진행 방식과 산출물 스타일을 정합니다. [예시](skills/biz-code-style/demo/ko/)
- [`biz-code-style-lite`](skills/biz-code-style-lite/): `biz-code-style`의 경량판입니다.
- [`biz-code-explainer`](skills/biz-code-explainer/): 소스 코드를 업무 관점에서 프로세스 도식과 아키텍처 도식으로 해설하고 도식의 모든 요소를 코드 위치와 대조합니다. [예시](skills/biz-code-explainer/demo/ko/)
- [`grand-viz-style`](skills/grand-viz-style/): 국내 공공기관과 대기업의 대형 사업 설명회, 정책 발표, 비전 선포식에 맞는 풍부하고 격식 있는 장표의 시각화 방향을 정합니다. [예시](skills/grand-viz-style/demo/ko/)

### 기획

- [`strategy-builder`](skills/strategy-builder/): 환경분석부터 성과지표까지 조직의 전략체계를 단계별로 수립합니다. [예시](skills/strategy-builder/demo/ko/)
- [`rfp-strategy`](skills/rfp-strategy/): 제안요청서(RFP)를 분석해 입찰 전략을 수립합니다.
- [`project-plan`](skills/project-plan/): 계약을 마친 과업의 사업 개요와 WBS를 작성합니다. [예시](skills/project-plan/demo/ko/)
- [`think-review`](skills/think-review/): 기획, 주장, 문서의 허점을 내용에 맞는 사고 렌즈(제1원칙, 근본 원인, 논증 등)로 점검하고 개선 방향을 제시합니다. [예시](skills/think-review/demo/ko/)
- [`think-review-lite`](skills/think-review-lite/): `think-review`의 경량판입니다.
- [`ground-up-thinking`](skills/ground-up-thinking/): 전제, 통념, 권위를 근본부터 의심하고 사실에서 결론을 다시 구성합니다. 정의, 범위, 기준은 산출물 전체에서 같은 의미로 유지합니다.
- [`decision-map`](skills/decision-map/): LLM 자동화 작업 중의 의사결정을 지원하는 스킬이며 학술 연구나 이론 검증 용도는 아닙니다. 기준과 중요도 순서를 먼저 확정한 뒤 기준을 하나씩 적용하여 대안을 비교하고 채택 사유를 기록합니다.
- [`decision-panel`](skills/decision-panel/): AHP(계층화 분석법)를 LLM 자동화 작업의 의사결정에 맞게 준용한 스킬이며 학술 연구나 이론 검증 용도는 아닙니다. AI 평가자가 대안을 두 개씩 비교하고 스크립트가 점수를 계산하며 채택 사유를 기록합니다.

### 글쓰기

- [`logical-write`](skills/logical-write/): 마크다운 계위 구조의 논리적 개조식 문장으로 보고서를 작성하고 수정합니다. [예시](skills/logical-write/demo/ko/)
- [`logical-write-lite`](skills/logical-write-lite/): `logical-write`의 경량판입니다.
- [`clear-comm`](skills/clear-comm/): 이메일, 답장, 피드백, 공지를 요점부터 전달하는 존댓말 산문으로 작성합니다. [예시](skills/clear-comm/demo/ko/)
- [`pre-delivery-check`](skills/pre-delivery-check/): 제출을 앞둔 원고를 구성, 논리, 근거, 표현, 공개 적합성 순서로 점검하여 수정합니다. 검토 결과를 요청하면 결함 목록을 보고합니다.
- [`tidy-grammar`](skills/tidy-grammar/): 한국어와 영어 글의 문법 오류를 찾아 고칩니다. 한국어 개조식 문장의 종결 형태와 조사 생략도 점검합니다.
- [`tidy-grammar-lite`](skills/tidy-grammar-lite/): `tidy-grammar`의 경량판입니다.
- [`slop-proof`](skills/slop-proof/): 언어 모델이 자주 만드는 상투 표현을 찾아 수정합니다. [예시](skills/slop-proof/demo/ko/)
- [`no-meta-commentary`](skills/no-meta-commentary/): 글 자체, 작성 과정, 작성자, 사용자 요청을 다루는 메타적 서술과 요청하지 않은 역방향 서술(반례, 역논리 등)을 찾아 지웁니다. [예시](skills/no-meta-commentary/demo/ko/)
- [`no-meta-commentary-lite`](skills/no-meta-commentary-lite/): `no-meta-commentary`의 경량판입니다.
- [`no-jargon`](skills/no-jargon/): 분야 밖의 독자도 읽을 수 있도록 전문용어를 쉬운 표현으로 바꾸어 작성합니다. [예시](skills/no-jargon/demo/ko/)
- [`onto-mece`](skills/onto-mece/): 글 속 분류, 상하 구조, 정의에 중복이나 누락이 있는지 점검합니다. [예시](skills/onto-mece/demo/ko/)
- [`fx-krw`](skills/fx-krw/): 외화 금액 옆에 원화 환산액을 함께 표기합니다. [예시](skills/fx-krw/demo/ko/)

### 작업 환경

- [`lean-work`](skills/lean-work/): 작업 절차를 최소 단계로 줄이고 슬라이드, 차트, 문단마다 메시지 1개를 전달하도록 제거, 결합, 재배열, 단순화(ECRS) 순서로 요소를 처리합니다.
- [`methodical-work`](skills/methodical-work/): 작업의 목적, 범위, 완료 기준을 먼저 확정합니다. 단계별 산출물은 실행 결과나 원문 같은 확인 자료와 대조하고 최종 산출물은 전달 전에 검토합니다.
- [`long-task-ledger`](skills/long-task-ledger/): 대화가 잘리거나 세션이 바뀌어도 긴 다단계 작업을 이어 갈 수 있도록 기록합니다.
- [`pref-architect`](skills/pref-architect/): 인터뷰로 짧은 상시 지침과 필요할 때만 불러오는 모듈 스킬을 설계합니다.
- [`skill-forge`](skills/skill-forge/): 스킬과 에이전트 지침을 생성하고 조합하고 관리합니다. 스킬별 사용 방법과 요청 프롬프트도 안내합니다.
- [`offline-deps-builder`](skills/offline-deps-builder/): 다른 스킬이 실행 중에 내려받는 라이브러리, 글꼴, 모델을 미리 포함한 의존성 스킬을 생성합니다.

## 설치

카테고리 플러그인은 한 카테고리의 스킬을 함께 설치하는 zip 파일입니다. [Agent Plugins](https://agent-plugins.org/specification) 표준을 따르는 하네스(모델을 에이전트로 실행하는 프로그램)와 Claude에서 사용할 수 있습니다. 일부 스킬만 필요하거나 하네스가 플러그인을 지원하지 않으면 개별 스킬을 설치합니다.

### 카테고리 플러그인

| 카테고리 | 본판 | 경량판 | 본판과 경량판 |
|---|---|---|---|
| 조사 | [내려받기](plugins/research/biz-agent-skills-research-ko-plugin.zip?raw=true) | [내려받기](plugins/research/biz-agent-skills-research-lite-ko-plugin.zip?raw=true) | [내려받기](plugins/research/biz-agent-skills-research-all-ko-plugin.zip?raw=true) |
| 분석 및 시각화 | [내려받기](plugins/analysis-and-visualization/biz-agent-skills-analysis-and-visualization-ko-plugin.zip?raw=true) | [내려받기](plugins/analysis-and-visualization/biz-agent-skills-analysis-and-visualization-lite-ko-plugin.zip?raw=true) | [내려받기](plugins/analysis-and-visualization/biz-agent-skills-analysis-and-visualization-all-ko-plugin.zip?raw=true) |
| 기획 | [내려받기](plugins/planning/biz-agent-skills-planning-ko-plugin.zip?raw=true) | [내려받기](plugins/planning/biz-agent-skills-planning-lite-ko-plugin.zip?raw=true) | [내려받기](plugins/planning/biz-agent-skills-planning-all-ko-plugin.zip?raw=true) |
| 글쓰기 | [내려받기](plugins/writing/biz-agent-skills-writing-ko-plugin.zip?raw=true) | [내려받기](plugins/writing/biz-agent-skills-writing-lite-ko-plugin.zip?raw=true) | [내려받기](plugins/writing/biz-agent-skills-writing-all-ko-plugin.zip?raw=true) |
| 작업 환경 | [내려받기](plugins/working-setup/biz-agent-skills-working-setup-ko-plugin.zip?raw=true) | 없음 | 없음 |

- 본판 플러그인에는 이름에 `-lite`가 없는 스킬이 들어 있습니다. 상세한 지침으로 작업하려면 이 플러그인을 선택합니다.
- 경량판 플러그인에는 `-lite` 스킬과 경량판이 없는 스킬이 들어 있습니다. 토큰 사용량을 낮추려면 이 플러그인을 선택합니다.
- "본판과 경량판" 플러그인에는 카테고리의 모든 스킬이 들어 있습니다. 에이전트가 같은 요청에 본판과 경량판 중 어느 쪽이든 실행할 수 있으므로 요청할 때 원하는 스킬의 이름을 기재합니다.
- "없음"은 `-lite` 스킬이 없는 카테고리를 나타냅니다. 해당 카테고리의 모든 스킬은 본판 플러그인에 들어 있습니다.
- 필요한 카테고리마다 플러그인을 하나씩 선택합니다. 플러그인 하나로 그 안의 스킬이 모두 설치되므로 개별 설치는 생략합니다.
- 표의 링크는 한국어판 파일로 연결됩니다. 영어판 링크는 이 페이지 영어 부분의 같은 표에 있습니다.
- SHA-256 체크섬은 [`plugins/`](plugins/)의 카테고리 폴더별 `SHA256SUMS.txt`에 있습니다.

### 개별 스킬

스킬 폴더마다 설치용 패키지, 체크섬 파일, 플러그인 폴더가 포함되어 있습니다.

```
skills/스킬명/
├── 스킬명-ko.skill         한국어판 스킬 패키지
├── 스킬명-en.skill         영어판 스킬 패키지
├── 스킬명-ko-plugin.zip    한국어판 플러그인 패키지
├── 스킬명-en-plugin.zip    영어판 플러그인 패키지
├── SHA256SUMS.txt          설치용 패키지 SHA-256 체크섬
├── ko/                     한국어판 플러그인 폴더 (스킬은 ko/skills/스킬명/에 위치)
└── en/                     영어판 플러그인 폴더 (스킬은 en/skills/스킬명/에 위치)
```

- `.skill` 파일은 스킬 폴더를 묶은 zip 파일입니다. `.zip` 파일만 올릴 수 있는 환경에서는 확장자를 `.zip`으로 변경해 업로드합니다.
- `-plugin.zip` 파일은 플러그인을 지원하는 하네스에 스킬을 설치할 때 사용합니다.
- `.skill` 파일과 `-plugin.zip` 파일에는 같은 스킬이 들어 있으므로 하나만 설치해야 합니다.
- 폴더로 설치하려면 이 저장소를 내려받아 `ko/skills/스킬명/` 폴더를 하네스의 스킬 폴더에 복사합니다. 영어판은 `en/skills/스킬명/` 폴더를 복사합니다.

### 설치 전 확인 사항

- 한국어판과 영어판은 스킬 이름이 같으므로 둘 중 하나만 설치합니다.
- claude.ai에서 GitHub 등 외부 주소에 대한 접근이 차단되거나 조직 계정이 코드 실행 컨테이너의 네트워크 접근을 허용하지 않으면 코드를 실행하는 스킬이 실행 중에 의존성을 설치할 수 없습니다. 이 경우 네트워크를 사용할 수 있는 환경에서 [`offline-deps-builder`](skills/offline-deps-builder/)로 필요한 파일을 포함한 의존성 스킬을 사전에 생성합니다. 생성한 의존성 스킬은 원래 스킬과 함께 로드합니다.

## 업데이트

변경 내역은 [CHANGELOG.md](CHANGELOG.md)에 기록합니다.

## 한계

- 테스트는 Claude Opus와 Claude Fable의 최신 버전에서 진행했습니다. 다른 모델과 실행 환경에서는 결과가 달라질 수 있습니다.
- 모든 예외 상황에 대한 테스트는 완료되지 않았습니다. 일부 스킬은 테스트 범위가 제한적입니다.
- 일부 스킬은 기능이 중복될 수 있습니다.
- 코드를 실행하는 스킬은 코드 실행 환경과 네트워크 연결이 필요합니다.
- 스킬에 수록한 법령, 제도, 방법론은 작성 시점을 기준으로 합니다.
- 영어판은 번역본이므로 한국어 문법과 한국 문서 관행에 관한 규칙이 원본과 다르게 작동할 수 있습니다.

## 면책 고지

이 저장소의 스킬은 어떠한 보증 없이 있는 그대로 제공합니다. 모든 환경에서 정상 작동을 보장하지 않습니다. 스킬 사용과 결과물에 대한 책임은 최종 사용자에게 있습니다.

본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다. 한/글, 한컴오피스, HWPX는 한글과컴퓨터의 상표입니다. 이 저장소의 스킬은 한글과컴퓨터와 제휴 관계가 없습니다.

## 라이선스

[GPL-3.0-or-later](LICENSE)를 따릅니다. Copyright (C) 2026 Em Dash Smoker.

스킬마다 `LICENSE`와 `NOTICE.md`가 들어 있습니다. `NOTICE.md`의 출력물 예외 조항에 따라 스킬로 만든 문서, 차트, 파일은 GPL 조건 없이 사용할 수 있습니다. `demo/` 폴더의 예시 파일은 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.ko)을 따릅니다. 스킬이 실행 중에 설치하는 패키지, 글꼴, 모델은 각자의 라이선스를 따릅니다. 해당 항목을 사용하는 스킬은 `NOTICE.md`의 "Third-party software" 절에 항목과 라이선스를 명시합니다.

</details>

## References

Thanks to the developers and contributors of these projects.

이 프로젝트들의 개발자와 기여자분들께 감사드립니다.

- [rhwp](https://github.com/edwardkim/rhwp)
- [python-hwpx](https://github.com/airmang/python-hwpx)
- [python-hwpx-automation](https://github.com/airmang/python-hwpx-automation)
- [pyhwp](https://github.com/mete0r/pyhwp)
- [Owlready2](https://bitbucket.org/jibalamy/owlready2)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
