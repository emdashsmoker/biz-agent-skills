# Changelog

Dates are in UTC.

날짜는 UTC 기준으로 표기

<!--
Changelog rules
- (Timing) Record each pull request right after it is merged into main.
- (Scope) Check all main history since the last commit that changed CHANGELOG.md and record every merge that is still missing.
- (History command) TZ=UTC git log --first-parent --date=format-local:%Y-%m-%d origin/main
- (Date) Use the UTC date of the merge commit in YYYY-MM-DD format.
- (Date order) Keep the newest date at the top.
- (Entry unit) Write one entry for each change that users can notice.
- (Grouping) Combine same-day pull requests on the same topic into one entry and list every pull request number.
- (Splitting) Split a pull request that contains unrelated changes into separate entries.
- (Skill header) Group the entries of each date under ### headers named after the folders under skills/. Use ### Common for repository-wide changes and changes that apply to every skill. Repeat a change that applies to several skills under each of their headers.
- (Entry order) Put the Common header first and sort the other headers by skill folder name. List the entries under each header in pull request order.
- (English entries) List the English entries first under each header with the "-" bullet.
- (Korean entries) Leave one blank line after the English entries and list the same changes in the same order with the "*" bullet so that they render as a separate list.
- (English format) - Description that starts with the change type verb (#PR number)
- (Korean format) * Korean noun-ending description that ends with the change type word (#PR number)
- (Korean style) Write each Korean entry in formal note style as a simple sentence (단문) with a noun ending. Keep one subject-predicate relation per entry, turn other clauses into noun phrases, and split an entry that carries two messages. Avoid colloquial expressions and placeholder nouns such as 것, 곳, 거, 셈 and 부분.
- (Change types) Added (추가), Changed (변경), Fixed (수정), Removed (삭제), Action needed (필요)
- (Include) Changes to skill outputs, usage steps, or installation.
- (Exclude) Typo and wording fixes, demo image replacements, README changes unrelated to installation, internal refactoring without behavior changes, and commits that only change CHANGELOG.md.
- (Push) Commit on top of the latest main and push directly to main.
-->

## 2027-01-01

### Common
- Added plugin marketplaces that install each skill with a command (`.claude-plugin/marketplace.json` for Claude Code and Codex, `.github/plugin/marketplace.json` for GitHub Copilot) (#204)
- Added install commands for Claude Code, Codex, GitHub Copilot and Antigravity to the README (#204)
- Added a marketplace file in the Codex format (`.agents/plugins/marketplace.json`), which Codex reads in place of `.claude-plugin/marketplace.json` (#205)

* 스킬별 명령어 설치를 지원하는 플러그인 마켓플레이스 추가 (Claude Code와 Codex용 `.claude-plugin/marketplace.json`, GitHub Copilot용 `.github/plugin/marketplace.json`) (#204)
* README에 Claude Code, Codex, GitHub Copilot, Antigravity용 설치 명령어 추가 (#204)
* Codex 전용 형식의 마켓플레이스 파일 `.agents/plugins/marketplace.json` 추가 (Codex는 `.claude-plugin/marketplace.json` 대신 이 파일을 사용) (#205)

### biz-news-brief
- Changed the titles of visuals in the HTML dashboard to the messages that the visuals convey (#203)
- Changed the other headings of the HTML dashboard to the headings in the briefing format (internal names such as "Visuals" and "News by topic" could appear before) (#203)
- Added the titles of visuals to the sentence check (#203)
- Added the dashboard headings to the check before output (#203)

* HTML 대시보드의 시각 자료 제목을 시각 자료가 전달하는 메시지로 변경 (#203)
* HTML 대시보드의 나머지 제목을 브리핑 형식에 정해진 제목으로 변경 (이전에는 "시각 자료", "세부 주제별 소식" 등 내부 명칭의 표기 가능성 있음) (#203)
* 문장 점검 대상에 시각 자료 제목 추가 (#203)
* 산출 전 점검에 대시보드 제목 항목 추가 (#203)

### decision-map
- Added a question to the user before the evaluation on whether to use a subagent for the reverse-order comparison (once per task) (#201)
- Changed the default for automatic runs to a subagent where one can be created (the current conversation when prior approval is required and none is stated) (#201)
- Added a request to the parent session to create the subagent when the skill runs in a subagent that cannot create one (#201)
- Added the method of the reverse-order comparison and the reason for it to the result notice (#201)

* 평가 전 역순 비교의 서브 에이전트 사용 여부 질의 추가 (작업당 한 번) (#201)
* 자동 실행의 기본값을 서브 에이전트 사용으로 변경 (생성 가능한 환경에 적용, 사전 승인이 필요하나 기재된 승인이 없으면 현재 대화에서 수행) (#201)
* 서브 에이전트를 직접 생성할 수 없는 하위 세션에 상위 세션 생성 요청 절차 추가 (#201)
* 결과 안내에 역순 비교의 수행 방법과 사유 추가 (#201)

### decision-panel
- Added a question to the user before the evaluation on whether to use subagents as evaluators (once per task) (#201)
- Added subagents as the default for automatic runs where they can be created (single-session evaluation when prior approval is required and none is stated) (#201)
- Added a request to the parent session to create the evaluators when the skill runs in a subagent that cannot create them (#201)
- Added the evaluation method and the reason for it to the result report (#201)
- Added the consistency result and the need for a re-evaluation to the script output (the calculated figures stay the same) (#201)
- Added re-evaluations with improved criteria definitions and facts when half or fewer of the evaluators are within the consistency limit in any comparison after the feedback rounds (repeated with new evaluators while a cause can be improved and fewer judgments exceed the limit) (#201, #202)
- Added the user's choice between an alternative and a further re-evaluation when consistency is still not met after the re-evaluations end (when the user cannot respond, the task continues with the recommended alternative and the result report asks the user) (#201, #202)
- Changed the feedback on judgments over the consistency limit from one round to rounds repeated until consistency is met (while each round leaves fewer of them) (#202)
- Changed the check for a gray zone to results in which consistency is met (one feedback round in each evaluation as before) (#202)
- Added the possibility of more runs and the upper limit that the user can set to the question before the evaluation (#202)
- Changed the handling of hard-to-reverse actions when the user cannot respond to preparing the action, continuing the rest of the task and asking the user at the end of the result report (#202)
- Added the content of each feedback round and each previous evaluation to the decision record, and the number of re-evaluations to the result report (#202)

* 평가 전 평가자의 서브 에이전트 사용 여부 질의 추가 (작업당 한 번) (#201)
* 자동 실행의 기본값으로 서브 에이전트 평가 추가 (생성 가능한 환경에 적용, 사전 승인이 필요하나 기재된 승인이 없으면 단일 세션 평가) (#201)
* 평가자를 직접 생성할 수 없는 하위 세션에 상위 세션 생성 요청 절차 추가 (#201)
* 결과 보고에 평가 방식과 확정 사유 추가 (#201)
* 스크립트 출력에 일관성 충족 여부와 재평가 필요 표시 추가 (계산 수치는 동일) (#201)
* 일관성 미충족 결과의 재평가 절차 추가 (환류 후 한 비교라도 일관성 비율 허용치를 충족한 평가자가 과반에 미달하면 기준의 정의와 사실을 보완하여 수행, 보완할 원인이 있고 허용치를 초과한 판단이 감소하는 동안 새 평가자로 반복) (#201, #202)
* 재평가 종료 후에도 일관성 미충족인 의사결정에 대안 선택과 추가 재평가 중 사용자의 선택 추가 (사용자가 응답할 수 없으면 권장 대안으로 작업을 계속하고 결과 보고에서 질의) (#201, #202)
* 일관성 비율 허용치를 초과한 판단의 환류를 한 번에서 일관성 충족까지의 반복으로 변경 (초과한 판단이 감소하는 동안 반복) (#202)
* 회색구간의 확인 대상을 일관성을 충족한 결과로 변경 (환류 횟수는 기존과 같이 평가마다 한 번) (#202)
* 평가 전 질의에 추가 실행 가능성과 사용자가 지정할 수 있는 횟수 상한의 안내 추가 (#202)
* 사용자가 응답할 수 없을 때 되돌리기 어려운 실행의 처리 방식을 실행 준비, 나머지 작업의 계속, 결과 보고 마지막의 사용자 질의로 변경 (#202)
* 의사결정 기록에 환류별 내용과 이전 평가별 내용, 결과 보고에 재평가 횟수 추가 (#202)

### offline-deps-builder
- Added the skill upload limit of ChatGPT and the plugin upload limits of ChatGPT and claude.ai (#204)
- Added a recommended size for ChatGPT uploads (20-30MB or less when possible, 50-100MB when there is more to carry) (#204)
- Added plugin upload to the methods for dependencies that exceed the skill limit (#204)
- Added the lower attachment limit that claude.ai Enterprise organizations can have (#204)
- Changed the default target size to the limit or recommended size of the target platform (previously 25MB and 200 files) (#204)
- Fixed the 25MB limit of the OpenAI API to apply to each file (previously listed as the total) (#204)

* ChatGPT의 스킬 업로드 한도와 ChatGPT 및 claude.ai의 플러그인 업로드 한도 추가 (#204)
* ChatGPT 업로드 권장 크기 추가 (가능하면 20-30MB 이하, 담을 내용이 많으면 50-100MB) (#204)
* 스킬 한도를 초과하는 의존성의 처리 방법에 플러그인 업로드 추가 (#204)
* claude.ai Enterprise 조직에 적용될 수 있는 더 낮은 첨부 한도 추가 (#204)
* 기본 목표 크기를 사용할 플랫폼의 한도나 권장 크기로 변경 (이전에는 25MB와 파일 200개) (#204)
* OpenAI API의 25MB 한도를 파일당 기준으로 수정 (이전에는 전체 합계로 표기) (#204)

### pref-architect
- Changed the example tools that read AGENTS.md to Codex and GitHub Copilot (previously Codex and Cursor) (#204)

* AGENTS.md를 읽는 도구의 예시를 Codex와 GitHub Copilot으로 변경 (이전에는 Codex와 Cursor) (#204)

## 2026-12-31

### Common
- Added a plugin package (`-plugin.zip`) for the Korean and English editions of every skill, with a manifest for the Agent Plugins standard (`plugin.json`) and one for Claude (`.claude-plugin/plugin.json`) (#198)
- Changed the source location of every skill from `ko/<skill name>/` to `ko/skills/<skill name>/` so that `ko/` and `en/` can be installed as plugin folders (same for `en/`) (#198)
- Action needed: replace links to the old source folders with the new path (#198)
- Added category plugins in `plugins/` that install the skills of a category together, in standard, lite and combined editions (#200)

* 모든 스킬의 한국어판과 영어판에 플러그인 패키지(`-plugin.zip`) 추가 (Agent Plugins 표준용 `plugin.json`과 Claude용 `.claude-plugin/plugin.json` 포함) (#198)
* `ko/`와 `en/`의 플러그인 폴더 설치를 위해 모든 스킬의 소스 위치를 `ko/스킬 이름/`에서 `ko/skills/스킬 이름/`으로 변경 (`en/`도 동일) (#198)
* 기존 소스 폴더 링크의 새 경로 교체 필요 (#198)
* 카테고리별 스킬을 함께 설치하는 플러그인을 `plugins/`에 추가 (일반판, 경량판, 일반판 및 경량판 통합) (#200)

### skill-forge
- Added plugin packaging rules (the standard manifest by default, a harness-specific manifest where a target harness needs one, the official specification checked at the time of the work) (#198)
- Added a check of the reopened plugin package to the final check (#198)
- Added a separate comparison of each skill inside a plugin to import comparison, with a question to the user about components other than skills (#198)

* 플러그인 패키징 규칙 추가 (표준 매니페스트 기본 작성, 대상 하네스가 요구하는 전용 매니페스트 병행, 작업 시점의 공식 규격 확인) (#198)
* 최종 검사에 플러그인 패키지의 재확인 항목 추가 (#198)
* 임포트 대조에 플러그인 안의 스킬별 대조와 스킬 외 구성 요소의 처리 방법 질의 추가 (#198)

## 2026-12-30

### decision-map
- Added the decision-map skill that fixes the criteria and their order of importance before the evaluation, compares alternatives one criterion at a time, adopts one and records the reasons and the response to its drawbacks in a Markdown file (for decisions during LLM automation, not meant for academic research or theoretical validation) (#196)

* 평가 전 기준과 중요도 순서의 확정, 기준별 대안 비교, 채택 사유와 단점 대응의 기록을 위한 decision-map 스킬 추가 (LLM 자동화 작업 중의 의사결정 용도, 학술 연구나 이론 검증 용도는 아님) (#196)

### decision-panel
- Added the decision-panel skill in which AI evaluators compare alternatives in pairs, a script in the AHP format calculates weights, consistency ratios and scores, and the adopted alternative is recorded with the reasons in a Markdown file (AHP adapted to decisions during LLM automation, not meant for academic research or theoretical validation) (#196)
- Removed the hallucinated sources from references/method.md (two papers added in #196 as the basis of the skill without being checked; the formulas and calculated results stay the same) (#197)

* AI 평가자의 대안 쌍대비교, AHP 형식 스크립트의 가중치와 일관성 비율과 점수 계산, 채택 사유의 기록을 위한 decision-panel 스킬 추가 (LLM 자동화 작업의 의사결정에 맞춘 AHP 준용, 학술 연구나 이론 검증 용도는 아님) (#196)
* references/method.md의 환각성 출처 삭제 (#196에서 확인 없이 스킬의 근거로 추가된 문헌 두 건, 산식과 계산 결과는 동일) (#197)

### skill-forge
- Added the derivation of target states to Design Approval (each defect is traced to its cause, and the state in which the cause is resolved is stated as what a third party checks in the skill body, the test outputs, or the record of the test runs) (#195)
- Added a Goals row and a Reader row to the design (the user approves the goals with the design before a skill is written or improved) (#195)
- Added a choice of how to derive the target states, in the same conversation or as an independent run (#195)
- Changed the review of test results to a report on whether each approved target state is met, with the finding and the evidence location for each unmet one (#195)
- Changed the handling of opinions outside the approved target states to a report to the user at the end of the test loop (an opinion the user accepts is added to the goals) (#195)
- Changed the end of the test loop to when every target state is met, the user is satisfied, or a round brings no improvement over the previous one (#195)
- Added the user's approval as the step for changing an approved target state (#195)
- Added a rule to Body Writing that a skill with a loop of review and fix confirms its target states with the user before the first round (#195)
- Changed the review criteria of a review loop in Combine mode to target states that are written in the plan and used in every round (#195)
- Changed the name of the stage condition in Combine mode from "pass criteria" to "completion criteria" (#195)
- Changed the purpose item to the work problem to solve (who uses the output is recorded in the Reader row) (#195)

* 설계안 승인에 목표 상태의 도출 기준 추가 (결함의 원인 추적, 원인이 해소된 상태의 서술, 스킬 본문과 시험 산출물과 시험 수행 기록에서의 확인) (#195)
* 설계안에 목표 행과 독자 행 추가 (제작이나 개선 전에 설계안 승인으로 목표 확정) (#195)
* 목표 상태 도출의 실행 방식 선택 추가 (같은 대화 실행, 독립 실행) (#195)
* 시험 결과의 검토 방식을 승인된 목표 상태별 충족 여부 보고로 변경 (미충족 목표 상태에 지적 사항과 근거 위치 기재) (#195)
* 승인된 목표 상태 밖의 의견의 처리 방식을 반복 시험 종료 시 사용자 보고로 변경 (사용자가 채택한 의견은 목표에 추가) (#195)
* 반복 시험의 종료 조건을 모든 목표 상태의 충족, 사용자의 만족, 직전 회차 대비 개선 없음으로 변경 (#195)
* 승인된 목표 상태의 변경 절차에 사용자 승인 추가 (#195)
* 본문 작성에 검토와 수정의 반복 전 목표 상태 확정 규칙 추가 (첫 회차 전 사용자 확인) (#195)
* 조합 모드 검토 반복의 검토 기준 서술 형태를 목표 상태로 변경 (계획 승인으로 확정, 모든 회차에 같은 목표 상태 사용) (#195)
* 조합 모드의 단계 조건 명칭을 "통과 기준"에서 "완료 확인 기준"으로 변경 (#195)
* 목적 항목의 내용을 해결할 업무 문제로 변경 (산출물을 활용하는 사람은 독자 행에 기재) (#195)

## 2026-12-29

### biz-news-brief
- Changed the briefing format to bullets under every heading, with details in indented sub-bullets (#182)
- Changed the handling of news without a confirmed source to exclusion from the briefing (#182)
- Removed the closing report on sources that were not found from the chat reply (#182)
- Changed the order of the details of an item to follow what the article conveys (a decision or plan, a change or problem, an answer to an issue) (#182)
- Changed the content of items and weekly features to confirmed facts only, with the meaning for work described in the implications and outlook (#182)
- Changed the titles of the daily and weekly briefings to "Daily Briefing" and "Weekly Briefing" (#183)
- Changed the overview to one scope line and the notes on feeds, subjects and files the user named, with the domains or subject that the briefing contains (#183)
- Removed notes on the collection process from the overview (how much of the body text was read and which topics news was collected for) (#183)
- Changed the body text used for summaries to include article text that the search tool provides (a candidate is adopted when the text confirms the party, the date and the action of the event) (#183)
- Changed the collection step to use as many tool calls as the execution environment allows (when the limit is too small for every topic, the subjects the user named come first) (#183)
- Added a monthly briefing template that ends with the implications and outlook (#183)
- Changed the highlights to run from the main situation of the covered period to the change or problem that arose in it and the response or its result, within about 150 words (news that answers an issue adds the issue and the confirmed answer) (#184)
- Changed the first stage in the details of an item from the previous situation to the situation in which the change or problem arose (#184)
- Changed the titles of the daily, weekly and monthly briefings to "Daily News Briefing", "Weekly News Briefing" and "Monthly News Briefing" (the conversation title uses the same wording) (#185)
- Removed the highlights from the daily, weekly and monthly briefings (#186)
- Changed the implications and outlook to one story from the situation through the complication to the answer (one line per stage with the supporting news in sub-bullets, and a question stage where the story needs it) (#186)
- Changed the use of figures in the implications and outlook to the figures that the story needs (#186)
- Changed the implications to describe whom a change affects and how (#186)
- Removed the required conditions, timing and indicators from the outlook (#186)
- Changed the overall implications and outlook to how a change in one domain affects the others (#186)
- Removed the output of the highlights in the chat when the user asks for a file (#186)
- Removed the exclusion of environment analysis reports and single fact checks from the skill description (#186)
- Changed the names of two topics used as briefing headings to "Major industrial technologies" and "Major arts and culture" (previously "Other industrial technology" and "Other culture and arts") (#190)
- Changed the names of a deal type and of a group in the benchmarks feature to "Major listings" and "major fields of comparative evaluation" (previously "Other listings" and "other fields") (#190)
- Added a check of each item right after it is written (the fact, its basis, and an explanation of the whole item within 30 seconds) (#192)
- Added a check of each sentence in the items and in the implications and outlook (fact and basis, references in place of content, meta statements, contrast wording, engineering phrasing, register, modifying clauses, and grammar) (#192)
- Changed the default writing style of briefings in Korean to noun endings (a style the user names comes first, and the under way, under review, and planned stages are marked at the end of the sentence) (#192)
- Changed the main bullet of an item to give the object and the result of the action as well (#192)
- Removed the conversion of character limits into words for other languages from the Korean edition (#192)
- Changed the main bullet of an item to one sentence that follows the 5W1H, with the date first (previously the party, the date, and the action) (#193)
- Changed the example of a main bullet to an amount before and after a change (previously a number of cities without their names) (#194)

* 브리핑의 출력 형식을 모든 제목 아래의 불릿과 들여쓴 하위 불릿으로 변경 (#182)
* 출처가 확인되지 않은 소식의 처리 방식을 브리핑 제외로 변경 (#182)
* 대화창 응답 끝의 출처 미확인 보고 삭제 (#182)
* 항목별 세부 내용의 서술 순서를 기사 내용에 따른 순서로 변경 (결정이나 계획, 변화나 문제, 쟁점에 대한 답) (#182)
* 항목과 주간 특집의 내용을 확인된 사실로 변경 (업무상 의미는 시사점 및 전망에 서술) (#182)
* 일간 및 주간 브리핑의 제목을 "일간 브리핑", "주간 브리핑"으로 변경 (#183)
* 개요의 구성을 범위 한 줄과 사용자가 지정한 피드, 주제, 파일의 안내로 변경 (범위에는 브리핑에 수록한 영역이나 주제 기재) (#183)
* 개요에서 수집 과정의 안내 삭제 (본문을 읽은 범위, 소식을 수집한 세부 주제의 범위 포함) (#183)
* 요약용 본문의 범위를 검색 도구가 제공한 기사 본문까지로 변경 (본문에서 사건의 주체, 날짜, 행위가 확인되는 후보 채택) (#183)
* 수집 단계의 도구 호출 범위를 실행 환경이 허용하는 한도 전체로 변경 (한도가 부족한 경우 사용자가 지정한 주제의 소식을 먼저 수집) (#183)
* 시사점 및 전망으로 끝나는 월간 브리핑 템플릿 추가 (#183)
* 핵심 요약의 서술 순서를 대상 기간의 주요 상황, 변화나 문제, 대응이나 결과 순서로 변경 (전체 500자 이내, 쟁점에 대한 답을 전달하는 소식은 쟁점 및 확인된 답 추가) (#184)
* 항목별 세부 내용의 첫 단계를 이전 상황에서 변화나 문제가 발생한 상황으로 변경 (#184)
* 일간, 주간, 월간 브리핑의 제목을 "일간 뉴스 브리핑", "주간 뉴스 브리핑", "월간 뉴스 브리핑"으로 변경 (대화 제목에도 같은 명칭 적용) (#185)
* 일간, 주간, 월간 브리핑의 핵심 요약 삭제 (#186)
* 시사점 및 전망의 구성을 상황, 문제, 답으로 이어지는 하나의 이야기로 변경 (단계마다 한 줄 작성, 근거가 된 소식은 하위 불릿에 기재, 필요한 경우 질문 단계 추가) (#186)
* 시사점 및 전망의 수치 사용 범위를 이야기에 꼭 필요한 경우로 변경 (#186)
* 시사점의 내용을 변화의 영향을 받는 대상과 그 영향으로 변경 (#186)
* 전망의 필수 기재 항목에서 조건, 시기, 확인할 지표 삭제 (#186)
* 전체 시사점 및 전망의 내용을 한 영역의 변화가 다른 영역에 주는 영향으로 변경 (#186)
* 파일 요청 시 대화창의 핵심 요약 출력 삭제 (#186)
* 스킬 설명에서 환경분석 보고서와 단일 사실 확인 질문의 제외 문구 삭제 (#186)
* 브리핑 제목으로 쓰이는 세부 주제의 이름을 "주요 산업 기술", "주요 문화예술"로 변경 (기존 "그 밖의 산업 기술", "그 밖의 문화예술") (#190)
* 거래 구분 및 비교 평가 특집의 분류 이름을 "주요 상장", "주요 비교 평가 분야"로 변경 (기존 "그 밖의 상장", "그 밖의 분야") (#190)
* 항목 작성 직후의 항목 점검 추가 (사실, 근거, 항목 전체의 30초 이내 설명) (#192)
* 항목과 시사점 및 전망의 문장 점검 추가 (사실 및 근거, 참조 표현, 메타 서술, 대비 표현, 공학투, 격식, 관형절, 문법) (#192)
* 한국어 브리핑의 기본 문체를 개조식 명사형으로 변경 (사용자 지정 문체 우선 적용, 진행, 검토, 예정 단계는 종결부에 표기) (#192)
* 상위 불릿의 서술 범위를 행위의 대상 및 결과까지로 변경 (#192)
* 한국어판에서 글자 수 상한의 외국어 단어 수 환산 기준 삭제 (#192)
* 상위 불릿의 작성 기준을 날짜, 주체, 행위 순서의 5W1H 준수로 변경 (기존 주체, 날짜, 행위 순서) (#193)
* 상위 불릿의 예문을 금액의 변경 전후 비교로 변경 (기존 도시 이름 없는 도시 수 비교) (#194)

### clear-comm
- Added a check on the basis of each request, proposal and commitment (a sentence without a confirmed basis is deleted, and the user is asked outside the text whether to include it when the purpose of the text needs it) (#188)
- Changed the acceptance rule to replace statements that read as a responsibility or risk that is new and was not agreed on (previously any new responsibility or risk) (#188)
- Changed the name of the section "Requests and prior agreement" to "Responsibility and prior agreement" (#189)

* 요청, 제안, 약속의 근거 점검 추가 (근거 미확인 문장은 삭제, 글의 목적에 필요한 내용은 글 밖에서 사용자에게 포함 여부 질의) (#188)
* 공감에 관한 작성 규칙의 "기존에 없던 책임이나 위험"을 "기존에 없었고 협의되지 않은 책임이나 위험"으로 변경 (#188)
* 섹션 이름 "요청과 협의 여부"를 "책임과 협의 여부"로 변경 (#189)

### digest
- Added a rule that assigns work, responsibility, cost or schedule only with a confirmed basis such as an agreement, a decision, an instruction or an acceptance (indirect statements such as "Inclusion needs checking" included) (#191)
- Added a rule that writes open proposals, requests and opinions as such (for example "Pilot delay proposed") (#191)
- Added the owner of a settled action item to the question asked before writing minutes (only when the owner is not confirmed) (#191)
- Changed the next steps in the minutes from every item mentioned in the transcript to settled action items with a confirmed owner (an item whose owner is still not confirmed after the question is left out, and the section is left out when no item remains) (#191)
- Removed the items that need further checking from the takeaways in a briefing (#191)

* 업무, 책임, 비용, 일정 부과 서술의 근거 확인 규칙 추가 (합의, 결정, 지시, 수락 등을 근거로 인정, "반영 여부 확인 필요" 등 완곡한 서술 포함) (#191)
* 결정 전 제안, 요청, 의견의 서술어 규칙 추가 ("시범 도입 시기 연기 제안" 등 발언의 성격에 맞는 서술어 사용) (#191)
* 회의록 작성 전 질문에 후속 조치의 실행자 추가 (실행자가 확인되지 않은 경우에만 질의) (#191)
* 회의록의 향후 계획 수록 대상을 녹취록의 언급 항목에서 실행자가 확인된 결정 조치로 변경 (질의 후에도 실행자가 확인되지 않은 조치는 제외, 해당 조치가 없으면 섹션 생략) (#191)
* 브리핑의 시사점에서 추가 확인 과제 삭제 (#191)

### logical-write
- Changed the acceptance rule to replace statements that read as a responsibility or risk that is new and was not agreed on (previously any new responsibility or risk) (#188)

* 공감에 관한 작성 규칙의 "기존에 없던 책임이나 위험"을 "기존에 없었고 협의되지 않은 책임이나 위험"으로 변경 (#188)

### logical-write-lite
- Changed the acceptance rule to replace statements that read as a responsibility or risk that is new and was not agreed on (previously any new responsibility or risk) (#188)

* 공감에 관한 작성 규칙의 "기존에 없던 책임이나 위험"을 "기존에 없었고 협의되지 않은 책임이나 위험"으로 변경 (#188)

### pre-delivery-check
- Added a check on the basis of each request, proposal and commitment to disclosure suitability (the purpose of the document counts as a basis) (#188)
- Added statements without a confirmed request or agreement to the check before deletion (deleted by default when the user gives no answer) (#188)
- Changed the name of the check "Requests and prior agreement" in disclosure suitability to "Responsibility and prior agreement" (#189)

* 공개 적합성에 요청, 제안, 약속의 근거 점검 추가 (문서의 목적도 근거로 인정) (#188)
* 삭제 전 확인의 대상에 요청이나 협의 근거 미확인 서술 추가 (사용자의 답이 없으면 삭제) (#188)
* 공개 적합성의 점검 이름 "요청 및 협의 여부"를 "책임 및 협의 여부"로 변경 (#189)

### pref-architect
- Changed the acceptance rule of the write-standard module to replace statements that read as a responsibility or risk that is new and was not agreed on (previously any new responsibility or risk) (#188)
- Changed the metadata version of the skill from 1.31 to 1.32, with the generator-version set to 1.32 for the write-standard module (#188)

* write-standard 모듈의 공감에 관한 작성 규칙의 "기존에 없던 책임이나 위험"을 "기존에 없었고 협의되지 않은 책임이나 위험"으로 변경 (#188)
* 스킬의 metadata version을 1.31에서 1.32로 변경 (generator-version은 write-standard 모듈 1.32로 설정) (#188)

### skill-forge
- Added a criterion to Body Writing that keeps a sentence only when the model that runs the skill gets an action or a fact about the work from it (#187)
- Added a pass condition and a fix to the "So what" and "Why" check (a sentence passes when a third party who reads only that sentence can state the action, what it applies to and the condition, and the word that raised the question is replaced within the same sentence with the object, condition or quantity it points to) (#187)
- Added a fix to the writer-subject check (the sentence is rewritten as the action the skill's user takes, and a sentence with no action to convey is deleted) (#187)
- Added a rule that writes the body in the terms of the work the skill handles (the names, questions and results of the checks go in the report to the user) (#187)
- Changed the form of a reason to a fact about the work that the rule depends on or the effect of following the rule (#187)
- Changed the definition of a target state to what a third party checks at that place in the fixed output and the state it is in (a review instruction shows the form with an example) (#187)
- Added a search of the body for the checking terms of skill-forge and for contrast wording to the final check (#187)
- Changed the reasons in parentheses that described the opposite action or a comparison to the effect of following the rule (#187)

* 본문 작성의 문장 유지 기준 추가 (스킬을 실행하는 모델이 수행할 행동이나 판단에 사용할 업무 사실을 얻는 문장) (#187)
* "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가" 점검의 통과 조건과 수정 방식 추가 (문장 하나만 읽은 제3자가 행동, 대상, 적용 조건을 말할 수 있는 문장의 통과, 되물음을 일으킨 낱말의 같은 문장 안 대체) (#187)
* 작성자 주어 점검의 수정 방식 추가 (스킬 사용자가 수행할 행동을 서술하는 문장으로 수정, 전달할 행동이 없는 문장의 삭제) (#187)
* 본문의 업무 용어 서술 규칙 추가 (점검의 이름, 질문, 수행 내역은 사용자 보고에 기재) (#187)
* 이유의 서술 형태를 규칙이 의존하는 업무 사실이나 규칙을 따랐을 때의 효과로 변경 (#187)
* 목표 상태의 정의를 수정을 마친 산출물의 해당 위치에서 제3자가 확인할 대상과 그 상태로 변경 (검토 위임 지시에 작성 예시 포함) (#187)
* 최종 검사에 점검 용어와 대비 표현 후보의 본문 검색 추가 (#187)
* 반대 행동의 손실이나 다른 방법과의 비교를 서술한 괄호 이유를 규칙을 따랐을 때의 효과로 변경 (#187)

## 2026-12-28

### biz-news-brief
- Added the biz-news-brief skill that turns the latest domestic and international business news into a daily, weekly or monthly briefing with a link to each original, implications and an outlook (chat, Markdown, table file, document, slide and HTML dashboard output) (#180)
- Removed information about the collection process from the briefing and the chat reply (topics that were not searched, candidates that were not adopted, and the headings of weekly features and additional material types without an item) (#181)
- Added a rule that covers every subject the user names in the request (when the covered period has no news, another search with different keywords, search languages and source channels, then the most recent news with its publication date) (#181)
- Added a one-line note to the overview when a named subject is covered with news from before the covered period (#181)
- Changed the overview note on feeds that did not open to a one-line note on invalid RSS feeds the user named (#181)

* 국내외 최신 뉴스와 비즈니스 동향을 원문 링크, 시사점, 전망이 포함된 일간, 주간, 월간 브리핑으로 정리하는 biz-news-brief 스킬 추가 (대화창, 마크다운, 표 파일, 문서, 슬라이드, HTML 대시보드 산출 지원) (#180)
* 브리핑과 대화창 응답에서 수집 과정의 정보 삭제 (조사하지 못한 세부 주제, 채택하지 않은 후보, 소식이 없는 주간 특집과 추가 자료 유형의 제목 포함) (#181)
* 사용자가 요청 문구에서 지정한 주제의 전체 수록 규칙 추가 (대상 기간에 소식이 없는 경우 검색어, 검색 언어, 자료 경로를 바꾼 재검색 후 가장 최근 소식을 발행일과 함께 수록) (#181)
* 지정 주제에 대상 기간 이전의 소식을 수록한 경우의 한 줄 안내를 개요에 추가 (#181)
* 열리지 않은 피드의 개요 기재를 유효하지 않은 지정 RSS 피드의 한 줄 안내로 변경 (#181)

## 2026-12-25

### biz-code-style
- Added a rule that has instructions delegating a review ask for a target state in the positive form with each finding (#179)
- Changed the self-review to set a target state in the positive form for each weakness (#179)

* 검토를 위임하는 지시의 지적 사항별 긍정형 목표 상태 기재 규칙 추가 (#179)
* 자체 검토의 약점별 처리를 긍정형 목표 상태에 맞춘 수정으로 변경 (#179)

### biz-code-style-lite
- Added a rule that has instructions delegating a review ask for a target state in the positive form with each finding (#179)
- Changed the self-review to set a target state in the positive form for each weakness (#179)

* 검토를 위임하는 지시의 지적 사항별 긍정형 목표 상태 기재 규칙 추가 (#179)
* 자체 검토의 약점별 처리를 긍정형 목표 상태에 맞춘 수정으로 변경 (#179)

### clear-comm
- Changed the criticism rule to state the fix in the positive form (the action the reader can take and the state the work is to reach) (#179)

* 비판의 고칠 방향을 긍정형 서술로 변경 (상대가 할 행동과 작업물이 도달할 상태를 제시) (#179)

### environment-analysis
- Changed the review report of an existing analysis to give the location, the current state and a target state in the positive form for each failed item (items that share a target state merged) (#179)

* 기존 분석 점검 보고의 미통과 항목별 기재 내용을 위치, 현재 상태, 긍정형 목표 상태로 변경 (목표 상태가 동일한 항목은 통합) (#179)

### environment-analysis-lite
- Changed the self-review to set a target state in the positive form for each weakness (#179)

* 자체 검토의 약점별 처리를 긍정형 목표 상태에 맞춘 수정으로 변경 (#179)

### ground-up-thinking
- Added a target state in the positive form to the content of review results (#179)

* 점검 결과의 작성 항목에 긍정형 목표 상태 추가 (#179)

### lean-work
- Changed the short diagnosis of revised output to describe the content after the change in the positive form (#179)

* 교정 결과의 진단 요지를 변경 후 내용의 긍정형 설명으로 변경 (#179)

### logical-write
- Changed the diagnosis report to give the location, the current state and a target state in the positive form for each failed item (#179)
- Added a rule that sets a target state in the positive form for each place before revising it (#179)

* 진단 보고의 미통과 항목별 기재 내용을 위치, 현재 상태, 긍정형 목표 상태로 변경 (#179)
* 교정할 위치별 긍정형 목표 상태의 우선 설정 규칙 추가 (#179)

### logical-write-lite
- Changed the diagnosis report to give the location, the current state and a target state in the positive form for each failed item (#179)
- Added a rule that sets a target state in the positive form for each place before revising it (#179)

* 진단 보고의 미통과 항목별 기재 내용을 위치, 현재 상태, 긍정형 목표 상태로 변경 (#179)
* 교정할 위치별 긍정형 목표 상태의 우선 설정 규칙 추가 (#179)

### long-task-ledger
- Added a target state in the positive form to the FAIL report (derived from the pass condition of the failed cell) (#179)
- Changed the self-review to set a target state in the positive form for each weakness (#179)

* FAIL 보고에 긍정형 목표 상태 추가 (미통과 칸의 통과 조건에서 도출) (#179)
* 자체 검토의 약점별 처리를 긍정형 목표 상태에 맞춘 수정으로 변경 (#179)

### methodical-work
- Added a target state for each defect to the review (set before the fix, and stated in the result report for a defect that cannot be fixed) (#179)

* 검토 절차에 결함별 목표 상태 추가 (수정 전에 설정, 수정할 수 없는 결함은 결과 보고에 기재) (#179)

### no-meta-commentary
- Added a rule that sets a target state in the positive form for each sentence before correcting it (a sentence without information for the reader deleted) (#179)

* 교정할 문장별 긍정형 목표 상태의 우선 설정 규칙 추가 (전달할 정보가 원문에 없는 문장은 삭제) (#179)

### no-meta-commentary-lite
- Added a rule that sets a target state in the positive form for each sentence before correcting it (a sentence without information for the reader deleted) (#179)

* 교정할 문장별 긍정형 목표 상태의 우선 설정 규칙 추가 (전달할 정보가 원문에 없는 문장은 삭제) (#179)

### onto-mece
- Changed the review findings to give the location, the current state and a target state in the positive form with each problem (#179)

* 구조 검토 결과의 문제별 기재 내용을 위치, 현재 상태, 긍정형 목표 상태로 변경 (#179)

### ontology-modeling
- Changed the review findings to give the location, the current state and a target state in the positive form with each problem (#179)

* 구조 검토 결과의 문제별 기재 내용을 위치, 현재 상태, 긍정형 목표 상태로 변경 (#179)

### pre-delivery-check
- Changed the defect list of review mode to give a target state in the positive form with each suggested fix (defects that share a target state merged into one row) (#179)
- Added a rule to finalize mode that sets a target state in the positive form for each defect before the fix (#179)

* 검토 모드의 결함 목록을 긍정형 목표 상태와 수정 제안의 병기 형식으로 변경 (목표 상태가 동일한 결함은 한 행으로 통합) (#179)
* 탈고 모드의 결함별 긍정형 목표 상태 우선 설정 규칙 추가 (#179)

### pref-architect
- Added a rule to the code-standard module that has instructions delegating a review ask for a target state in the positive form with each finding (#179)
- Changed the self-review of the staged-work module to set a target state in the positive form for each weakness (#179)

* code-standard 모듈에 검토를 위임하는 지시의 지적 사항별 긍정형 목표 상태 기재 규칙 추가 (#179)
* staged-work 모듈의 자기 검토 약점별 처리를 긍정형 목표 상태에 맞춘 수정으로 변경 (#179)

### project-plan
- Added a target state in the positive form to each finding of an existing WBS review (#179)

* 기존 WBS 검토 결과의 항목별 기재 내용에 긍정형 목표 상태 추가 (#179)

### skill-forge
- Added a rule that writes instructions and review findings for other agents as target states in the positive form (a target state that directly states the state to reach, a missing or negative-form target state replaced with one derived from the purpose and completion criteria in the design, findings that share a target state fixed together, and matching checklist items) (#178)

* 다른 에이전트에 대한 지시와 검토 지적 사항의 긍정형 목표 상태 서술 규칙 추가 (도달할 상태를 직접 나타내는 목표 상태 서술, 누락되거나 부정형으로 기재된 목표 상태를 설계안의 목적과 완료 확인 기준에서 다시 도출, 목표 상태가 동일한 지적 사항의 일괄 수정, 점검 항목 추가) (#178)

### slop-proof
- Added a rule that sets a target state in the positive form for each expression before fixing it (an expression deleted when the original lacks the information the target state needs) (#179)

* 수정할 표현별 긍정형 목표 상태의 우선 설정 규칙 추가 (목표 상태에 필요한 정보가 원문에 없는 표현은 삭제) (#179)

### strategy-builder
- Added a target state in the positive form to the violation report of the step checks (derived from the check conditions of the step) (#179)

* 단계별 점검의 위반 보고에 긍정형 목표 상태 추가 (해당 단계의 점검 조건에서 도출) (#179)

### think-review
- Changed the improvement column of the findings table to give a target state in the positive form with each improvement (findings that share a target state merged) (#179)

* 검토 결과 표의 개선 열을 긍정형 목표 상태와 개선 내용의 병기 형식으로 변경 (목표 상태가 동일한 발견 사항은 통합) (#179)

### think-review-lite
- Changed the improvement column of the findings table to give a target state in the positive form with each improvement (findings that share a target state merged) (#179)

* 검토 결과 표의 개선 열을 긍정형 목표 상태와 개선 내용의 병기 형식으로 변경 (목표 상태가 동일한 발견 사항은 통합) (#179)

### tidy-grammar
- Added the form that conforms to the standard to the items that need confirmation in the correction summary (#179)

* 교정 요약의 확인 필요 항목에 규범에 부합하는 형태 추가 (#179)

### tidy-grammar-lite
- Added the form that conforms to the standard to the items that need confirmation in the correction summary (#179)

* 교정 요약의 확인 필요 항목에 규범에 부합하는 형태 추가 (#179)

## 2026-12-21

### biz-code-explainer
- Added the biz-code-explainer skill that explains source code from a business point of view with process and architecture diagrams and checks every element of a diagram against the lines of code it stands for (HTML, SVG and PPTX output) (#177)

* 소스 코드를 업무 관점의 프로세스 도식과 아키텍처 도식으로 해설하고 도식의 모든 요소를 코드 위치와 대조하는 biz-code-explainer 스킬 추가 (HTML, SVG, PPTX 산출 지원) (#177)

## 2026-12-19

### clear-comm
- Added a rule that writes the content and wording of a text so that the reader and third parties with a stake in the content can understand it and relate to it without taking offense (statements that read as discrimination or belittlement, exclusion from or replacement in a matter where they have a stake, an attack, a new responsibility or risk, or blame for a fault replaced with statements they can relate to, with a checklist item) (#176)

* 상대 및 글의 내용에 이해관계가 있는 제3자의 불쾌감 없는 이해와 공감을 위한 내용 및 표현 작성 규칙 추가 (차별이나 비하, 특정 이해관계에서의 배제나 대체, 공격, 기존에 없던 책임이나 위험의 발생, 잘못의 추궁 등으로 읽히는 서술의 대체 포함, 체크리스트 항목 추가) (#176)

### logical-write
- Added a rule that writes the content and wording of a text so that readers, counterparts and third parties with a stake in the content can understand it and relate to it without taking offense (statements that read as discrimination or belittlement, exclusion from or replacement in a matter where they have a stake, an attack, a new responsibility or risk, or blame for a fault replaced with statements they can relate to) (#176)

* 독자, 상대방, 글의 내용에 이해관계가 있는 제3자의 불쾌감 없는 이해와 공감을 위한 내용 및 표현 작성 규칙 추가 (차별이나 비하, 특정 이해관계에서의 배제나 대체, 공격, 기존에 없던 책임이나 위험의 발생, 잘못의 추궁 등으로 읽히는 서술의 대체 포함) (#176)

### logical-write-lite
- Added a rule that writes the content and wording of a text so that readers, counterparts and third parties with a stake in the content can understand it and relate to it without taking offense (statements that read as discrimination or belittlement, exclusion from or replacement in a matter where they have a stake, an attack, a new responsibility or risk, or blame for a fault replaced with statements they can relate to, in place of the sentence on blaming expressions) (#176)

* 독자, 상대방, 글의 내용에 이해관계가 있는 제3자의 불쾌감 없는 이해와 공감을 위한 내용 및 표현 작성 규칙 추가 (차별이나 비하, 특정 이해관계에서의 배제나 대체, 공격, 기존에 없던 책임이나 위험의 발생, 잘못의 추궁 등으로 읽히는 서술의 대체 포함, 상대를 탓하는 표현에 관한 기존 문장 대체) (#176)

### pref-architect
- Added a rule to the write-standard module that writes the content and wording of a text so that readers, counterparts and third parties with a stake in the content can understand it and relate to it without taking offense (statements that read as discrimination or belittlement, exclusion from or replacement in a matter where they have a stake, an attack, a new responsibility or risk, or blame for a fault replaced with statements they can relate to) (#176)
- Changed the metadata version of the skill from 1.29 to 1.30, with the generator-version set to 1.30 for the write-standard module (#176)

* write-standard 모듈에 독자, 상대방, 글의 내용에 이해관계가 있는 제3자의 불쾌감 없는 이해와 공감을 위한 내용 및 표현 작성 규칙 추가 (차별이나 비하, 특정 이해관계에서의 배제나 대체, 공격, 기존에 없던 책임이나 위험의 발생, 잘못의 추궁 등으로 읽히는 서술의 대체 포함) (#176)
* 스킬의 metadata version을 1.29에서 1.30으로 변경 (generator-version은 write-standard 모듈 1.30으로 설정) (#176)

## 2026-12-17

### paper-trail
- Removed the paper-trail skill for its low usefulness relative to its policy sensitivity (#174)

* paper-trail 스킬 삭제 (정책적 민감성 대비 낮은 활용도) (#174)

## 2026-12-16

### methodical-work
- Added the methodical-work skill that settles the task conditions (purpose, definitions, scope, criteria, premises and completion criteria) first, checks the output of each stage against evidence such as execution results or source text, and reviews the output before delivery (#173)

* 작업 조건의 선행 확정과 단계별 산출물 확인을 위한 작업 지침 스킬 추가 (목적, 정의, 범위, 기준, 전제, 완료 기준의 확정, 실행 결과와 원문 등 확인 자료와 산출물의 대조, 전달 전 산출물 검토 포함) (#173)

### paper-trail
- Added the paper-trail skill that finds literature, original document files, images and video lists on the web for planning, consulting, policy and academic research and keeps them as files with a collection list of sources, including tracing of reports, statistics and papers cited by secondary sources back to the originals (#173)

* 기획, 컨설팅, 정책 및 학술 리서치용 웹 자료 수집 스킬 추가 (문헌, 원본 문서 파일, 이미지, 동영상 목록의 파일 및 출처 기록 확보, 2차 자료가 인용한 보고서, 통계, 논문의 원문 추적 포함) (#173)

## 2026-12-13

### biz-code-style
- Added authoring principles for prompts, instructions and code that connect to an LLM (new code and instructions as a source of bugs and maintenance work, wording not limited to one execution environment or operating system, observations and measurements tied to one environment at one time written as run-time checks, instructions fixed in detail carrying a burden like that of code) (#166)
- Added a rule that uses the packages and programs the execution environment already has when they meet the requirements of the work (an unfit existing install kept and the required version installed in the project environment) (#167)
- Added dependence on a specific execution environment to the costs of new code and instructions named in the authoring principles (#169, #170)

* LLM 연계 프롬프트, 지침, 코드의 작성 원칙 추가 (새 코드와 지침의 버그 및 유지보수 소요, 특정 실행 환경와 운영체제에 한정되지 않는 서술, 특정 시점과 환경의 관찰 및 실측의 실행 시점 확인 절차 서술, 세부까지 고정한 지침의 코드 고정과 유사한 부담) (#166)
* 실행 환경의 기존 패키지와 프로그램 우선 사용 규칙 추가 (요구 조건 미충족 설치의 유지와 프로젝트 전용 환경 설치) (#167)
* 작성 원칙에서 새 코드와 지침의 비용 항목에 특정 실행 환경 의존성 추가 (#169, #170)

### biz-code-style-lite
- Added authoring principles for prompts, instructions and code that connect to an LLM (new code and instructions as a source of bugs and maintenance work, wording not limited to one execution tool or operating system, observations and measurements tied to one environment at one time written as run-time checks, instructions fixed in detail carrying a burden like that of code) (#166)
- Added a rule that uses the packages and programs the execution environment already has when they meet the requirements of the work (an unfit existing install kept and the required version installed in the project environment) (#167)
- Added dependence on a specific execution tool to the costs of new code and instructions named in the authoring principles (#169, #170)

* LLM 연계 프롬프트, 지침, 코드의 작성 원칙 추가 (새 코드와 지침의 버그 및 유지보수 소요, 특정 실행 도구와 운영체제에 한정되지 않는 서술, 특정 시점과 환경의 관찰 및 실측의 실행 시점 확인 절차 서술, 세부까지 고정한 지침의 코드 고정과 유사한 부담) (#166)
* 실행 환경의 기존 패키지와 프로그램 우선 사용 규칙 추가 (요구 조건 미충족 설치의 유지와 프로젝트 전용 환경 설치) (#167)
* 작성 원칙에서 새 코드와 지침의 비용 항목에 특정 실행 도구 의존성 추가 (#169, #170)

### chart
- Added a rule that uses the packages the execution environment already has when they meet the requirements (an unfit existing package kept and the required version installed in an isolated environment on a machine that persists) (#167)

* 실행 환경의 기존 패키지 우선 사용 규칙 추가 (세션 뒤에도 유지되는 환경의 요구 조건 미충족 패키지 유지와 격리 환경 설치) (#167)

### digest
- Fixed automatic language detection that read only the first 30 seconds of a recording by checking 30 seconds at a time up to the first five minutes until a window passes probability 0.5, so a near-silent opening no longer leads to another language (#163)
- Added a step that passes the language detected by `--probe` with `--language` when its probability is above 0.5 (#163)
- Added a note that the actual transcription time can exceed the `--probe` estimate (#163)
- Changed the python-hwpx requirement from the 6.12.0 pin to the range `"python-hwpx>=7.3.1,<8"` with `"python-hwpx-automation>=8.3.1,<9"` (HWPX converted with to_markdown of python-hwpx-automation first, the earlier second and third paths kept, a version outside the range reported in one `[WARN]` line before the next path is used) (#164)
- Added a `[WARN]` line when an HWPX result comes from a later path (the path used, the first-choice error, and a note that tables may not come out as Markdown tables, and the warning code `hwpx_table_fallback` in the result) (#164)
- Changed the HWPX conversion output to the escaped form that to_markdown writes for characters overlapping with Markdown syntax (`R&amp;D`, `3\~5` and the like, with a step that reads them as the original characters) (#164)
- Added steps for an HWPX conversion that fails with a python-hwpx error and for DeprecationWarning lines in the run output (reinstall of the lower-bound versions before a rerun, a fix limited to the failing call, the warning text quoted in the final report) (#164)
- Added HWP conversion with to_markdown first, then through an rhwp conversion to HWPX, then with pyhwp (tables written as Markdown tables by the first two paths, distribution documents converted through rhwp) (#164, #165)
- Action needed: install `"python-hwpx>=7.3.1,<8"` and `"python-hwpx-automation>=8.3.1,<9"` before converting HWPX (#164)
- Changed hwp5txt to run through the current Python with its output decoded as UTF-8 (#165)
- Added an rhwp setup step to the package installation for HWP input (an existing executable, then the release binary checked against the published SHA256 value and placed in `~/.local/bin`, then cargo install, each sub-step decided by its purpose, and a question to the user before running a binary without a checksum) (#165)
- Added a step for an unknown rhwp command or option (the command with the same function looked up in `rhwp --help`, and `RHWP_HWPX_COMMAND` or the rhwp call in the script fixed) (#165)
- Fixed hwp5txt failing in a fresh environment (six added to the pyhwp install command because pyhwp imports six without declaring it) (#165)
- Removed the olefile HWP reader, the `hwp_olefile_fallback` warning code and olefile in the install command (#165)
- Action needed: install six together with pyhwp before converting HWP (#165)
- Changed the install guide to say where to install by execution environment (the `--break-system-packages` advice removed, an isolated environment for the work, a system-level install run directly only in a disposable environment and after the user's consent on a machine that persists) (#166)
- Changed the rhwp setup step from the release binary and cargo order to principles (official origin, check of the current distribution, route choice by time needed, integrity and placement, with example addresses and a cargo install item) (#166)
- Added a rule that builds rhwp with the default profile and chooses a faster profile from the package manifest when the user asks for a fast build (#166)
- Changed the order for obtaining rhwp to a fixed order (the prebuilt executable of the official release first, then a package manager install, then a source build, with the release route counted as failed only after the tag lookup over the git protocol and the direct asset download) (#167)
- Changed the install guide to use the packages and programs the execution environment already has when they meet the requirements (a working existing rhwp used whatever its version, an unfit existing install kept and the required version installed in an isolated environment on a machine that persists) (#167)
- Changed the rhwp download to start at the release asset addresses (the checksum file first and then the asset named in it, a failure rule that lists the attempts in order with a record of the address and response of each attempt, attempts kept within the official repository addresses with the network settings left as they are) (#171)
- Changed the conversion script from `scripts/extract.py` to `scripts/parse.py`, the same script as md-parser (`--out-dir` with the default `parsed` in place of the `DIGEST_WORK_DIR` and `DIGEST_ACCEPT_LANGUAGE` environment variables, `<name>_parsed.md` for every file input) (#172)
- Fixed document conversion that dropped the leading indentation of nested lists and code blocks, left vertical bars unescaped in table cells, and repeated table text and misordered sections in the HWPX section XML fallback (#172)
- Added a separate full-text file (`fulltext_path`) for HWPX documents with text inside text boxes and other shapes (#172)
- Added a stop with the error code `zip_media` for a ZIP that holds audio or video, so markitdown does not send that audio to an external speech recognition service (#172)
- Changed local file support to follow markitdown (MSG, IPYNB, RSS, Atom and JSONL files converted) (#172)
- Changed web page extraction to the Markdown output of trafilatura (headings, lists and tables kept) (#172)
- Added a conversion route for environments that cannot run the script (documents and images read by the model, web addresses through the web reading tool of the environment, a caption file or transcript requested for audio) (#172)
- Changed the install guide to packages per input type (`python -m pip`, the `outlook` extra of markitdown, `--use-pep517` for pyhwp) (#172)
- Action needed: set the output folder with `--out-dir` (the `DIGEST_WORK_DIR` environment variable removed) (#172)

* 언어 자동 감지의 녹음 앞 30초 한정 오류 수정 (감지 확률 0.5 초과 구간이 나올 때까지 앞 5분 범위의 30초 단위 추가 확인, 앞부분 무음 녹음의 다른 언어 감지 방지) (#163)
* 감지 확률 0.5 초과 시 `--probe` 감지 언어의 `--language` 지정 단계 추가 (#163)
* 실제 전사 시간의 `--probe` 예상 시간 초과 가능성 안내 추가 (#163)
* python-hwpx 요구 버전을 6.12.0 고정에서 `"python-hwpx>=7.3.1,<8"`과 `"python-hwpx-automation>=8.3.1,<9"` 범위로 변경 (python-hwpx-automation의 to_markdown을 HWPX 변환 1순위로 적용, 기존 2순위와 3순위 변환 방법 유지, 범위 밖 버전에서 `[WARN]` 줄 출력 후 다음 변환 방법으로 진행) (#164)
* 1순위 외 변환 방법으로 변환한 HWPX 결과의 `[WARN]` 줄 출력 추가 (사용된 변환 방법, 1순위의 오류 문구, Markdown 표 미출력 가능성 안내, 결과의 경고 코드 `hwpx_table_fallback`) (#164)
* HWPX 변환 결과의 Markdown 문법 중복 글자를 to_markdown의 이스케이프 표기로 변경 (`R&amp;D`, `3\~5` 등, 원문 글자로 읽는 단계 추가) (#164)
* python-hwpx 오류에 따른 HWPX 변환 실패와 실행 출력의 DeprecationWarning 줄에 대한 대응 단계 추가 (하한 버전 재설치 후 재실행, 실패한 호출부 한정 수정, 경고 문구의 최종 보고 기재) (#164)
* HWP 변환에 to_markdown 직접 변환과 rhwp의 HWPX 변환 방법 추가 (앞의 두 방법의 Markdown 표 출력, rhwp를 통한 배포용 문서 변환, pyhwp의 마지막 변환 방법 유지) (#164, #165)
* HWPX 변환 전 `"python-hwpx>=7.3.1,<8"` 및 `"python-hwpx-automation>=8.3.1,<9"` 설치 필요 (#164)
* hwp5txt 실행 방식을 현재 파이썬 실행 및 UTF-8 출력 해독으로 변경 (#165)
* HWP 입력 시 패키지 설치 단계의 rhwp 확보 절차 추가 (기존 실행 파일, 공개 SHA256 값과 대조한 뒤 `~/.local/bin`에 배치하는 릴리스 바이너리, cargo 설치 순서, 단계별 목적 기준 판단, 체크섬 없는 실행 파일 사용 전 사용자 질의) (#165)
* rhwp의 알 수 없는 명령 또는 옵션 오류에 대한 대응 단계 추가 (`rhwp --help`의 같은 기능 명령 탐색, 스크립트의 `RHWP_HWPX_COMMAND` 값 또는 rhwp 호출부 수정) (#165)
* 새 환경의 hwp5txt 실행 실패 수정 (pyhwp가 의존 패키지로 선언하지 않은 six의 설치 명령 추가) (#165)
* olefile HWP 판독기, 경고 코드 `hwp_olefile_fallback`, 설치 명령의 olefile 삭제 (#165)
* HWP 변환 전 pyhwp와 함께 six 설치 필요 (#165)
* 설치 안내를 실행 환경별 설치 위치 기준으로 변경 (`--break-system-packages` 안내 삭제, 작업 전용 격리 환경 설치, 시스템 단위 설치의 일회용 환경 한정 즉시 수행, 세션 뒤에도 유지되는 환경의 사용자 허락 후 수행) (#166)
* rhwp 확보 절차를 릴리스 바이너리와 cargo 설치 순서에서 확보 원칙으로 변경 (공식 출처, 배포 상태 확인, 소요 시간 기준의 경로 선택, 무결성, 배치, 주소 예시와 cargo 설치 항목) (#166)
* rhwp의 기본 프로파일 빌드와 사용자 요청 시 매니페스트의 빠른 빌드 프로파일 선택 규칙 추가 (#166)
* rhwp 확보 순서를 고정 순서로 변경 (공식 릴리스의 사전 빌드 실행 파일, 패키지 관리자 설치, 소스 빌드 순, 태그 조회와 자산 직접 수신 이후의 릴리스 경로 실패 판단) (#167)
* 설치 안내를 실행 환경의 기존 패키지와 프로그램 우선 사용 기준으로 변경 (작동하는 기존 rhwp의 버전 무관 사용, 세션 뒤에도 유지되는 환경의 요구 조건 미충족 설치 유지와 격리 환경 설치) (#167)
* rhwp 내려받기의 시작 주소를 릴리스 자산 주소로 변경 (체크섬 파일 수신 후 자산 수신, 시도 순서를 정한 실패 기준과 시도별 주소 및 응답의 기록, 네트워크 설정을 유지한 공식 저장소 주소 범위의 시도) (#171)
* 변환 스크립트를 `scripts/extract.py`에서 md-parser와 같은 `scripts/parse.py`로 변경 (`DIGEST_WORK_DIR`, `DIGEST_ACCEPT_LANGUAGE` 환경변수의 `--out-dir` 옵션 대체와 기본값 `parsed`, 모든 파일 입력의 `<이름>_parsed.md` 결과 파일) (#172)
* 중첩 목록과 코드 블록의 줄 앞 들여쓰기 손실, 표 칸 세로선의 이스케이프 누락, HWPX 섹션 XML 대체 경로의 표 글자 중복과 구역 순서 오류 수정 (#172)
* 도형 안 글자 포함 HWPX의 전체 텍스트 파일(`fulltext_path`) 추가 (#172)
* 음성 또는 영상 포함 ZIP의 변환 중단 및 오류 코드 `zip_media` 추가 (markitdown의 외부 음성 인식 서비스 전송 방지) (#172)
* 로컬 파일의 지원 형식 판단을 markitdown 기준으로 변경 (MSG, IPYNB, RSS, Atom, JSONL 파일 변환) (#172)
* 웹 페이지 본문 추출을 trafilatura의 마크다운 출력으로 변경 (제목, 목록, 표 보존) (#172)
* 스크립트 실행 불가 환경의 변환 경로 추가 (모델의 문서 및 이미지 직접 읽기, 실행 환경의 웹 읽기 도구, 음성 입력의 자막 파일 또는 녹취록 요청) (#172)
* 설치 안내를 입력 종류별 패키지 설치로 변경 (`python -m pip`, markitdown의 `outlook` 추가 기능, pyhwp의 `--use-pep517`) (#172)
* 결과 폴더 지정 방식의 `--out-dir` 옵션 전환 필요 (`DIGEST_WORK_DIR` 환경변수 삭제) (#172)

### md-parser
- Changed audio transcription from the Google Web Speech API through markitdown to local faster-whisper transcription that keeps the audio on the user's machine and detects the language instead of fixing it to English (#163)
- Added ogg, opus, aac, flac, wma, webm, amr, mkv, avi and mov to the audio and video formats (#163)
- Added the `--probe`, `--model`, `--language`, `--beam-size`, `--start`, `--end` and `--timestamps` options and the transcription model choice steps based on the expected time per model (#163)
- Changed audio output to one Markdown paragraph per transcript segment with duration, language, language_probability, model and decoder in the YAML header (#163)
- Changed a ZIP file that contains audio or video to stop with exit code 2 so that each file is extracted and converted on its own (#163)
- Removed the `--allow-audio-upload` option and the markitdown audio-transcription extra from the installation (#163)
- Action needed: install faster-whisper and av<19 before converting audio and video (#163)
- Changed the python-hwpx requirement from the 6.12.0 pin to the range `"python-hwpx>=7.3.1,<8"` with `"python-hwpx-automation>=8.3.1,<9"` (HWPX converted with to_markdown of python-hwpx-automation first, the earlier second and third engines kept, a version outside the range reported in one `[WARN]` line before the next engine is used) (#164)
- Added a `[WARN]` line when an HWPX result comes from a later engine (the engine used, the first-choice error, and a note that tables may not come out as Markdown tables) (#164)
- Changed the HWPX conversion output to the escaped form that to_markdown writes for characters overlapping with Markdown syntax (`R&amp;D`, `3\~5` and the like, with a step that reads them as the original characters) (#164)
- Added steps for an HWPX conversion that fails with a python-hwpx error and for DeprecationWarning lines in the run output (reinstall of the lower-bound versions before a rerun, a fix limited to the failing call, the warning text quoted in the final report) (#164)
- Added HWP conversion with to_markdown first, then through an rhwp conversion to HWPX, then with pyhwp (tables written as Markdown tables by the first two engines, distribution documents converted through rhwp) (#164, #165)
- Added a section on converting HWP to HWPX and HWP or HWPX to PDF with rhwp (a note that the PDF can differ from the PDF export of the Hangul program, a check of the rendered pages, and rhwp taken from an existing executable, the release binary or cargo install in that order) (#164)
- Action needed: install `"python-hwpx>=7.3.1,<8"` and `"python-hwpx-automation>=8.3.1,<9"` before converting HWPX (#164)
- Added an rhwp setup step to the package installation for HWP input and for HWP or HWPX file conversion (an existing executable, then the release binary checked against the published SHA256 value and placed in `~/.local/bin`, then cargo install, each sub-step decided by its purpose, and a question to the user before running a binary without a checksum) (#165)
- Added a step for an unknown rhwp command or option (the command with the same function looked up in `rhwp --help`, and `RHWP_HWPX_COMMAND` or the rhwp call in the script fixed) (#165)
- Added a `[WARN]` line when pyhwp replaces the content of tables and figures with `<표>` and `<그림>` (#165)
- Fixed hwp5txt failing in a fresh environment (six added to the pyhwp install command because pyhwp imports six without declaring it) (#165)
- Removed the olefile HWP engine, the HWP `_fulltext.md` that it wrote and olefile in the install command (#165)
- Action needed: install six together with pyhwp before converting HWP (#165)
- Changed the install guide to say where to install by execution environment (the `--break-system-packages` advice removed, an isolated environment for the work, a system-level install run directly only in a disposable environment and after the user's consent on a machine that persists) (#166)
- Changed the rhwp setup step from the release binary and cargo order to principles (official origin, check of the current distribution, route choice by time needed, integrity and placement, with example addresses and a cargo install item) (#166)
- Added a rule that builds rhwp with the default profile and chooses a faster profile from the package manifest when the user asks for a fast build (#166)
- Changed the order for obtaining rhwp to a fixed order (the prebuilt executable of the official release first, then a package manager install, then a source build, with the release route counted as failed only after the tag lookup over the git protocol and the direct asset download) (#167)
- Changed the install guide to use the packages and programs the execution environment already has when they meet the requirements (a working existing rhwp used whatever its version, an unfit existing install kept and the required version installed in an isolated environment on a machine that persists) (#167)
- Added a step that builds a PDF from the page PNG output of rhwp when the user asks for PNG mode (#167)
- Fixed the PNG mode sentence that could be read as a mode for other input formats (the PDF conversion of an HWP or HWPX file named as its target) (#168)
- Changed the rhwp download to start at the release asset addresses (the checksum file first and then the asset named in it, a failure rule that lists the attempts in order with a record of the address and response of each attempt, attempts kept within the official repository addresses with the network settings left as they are) (#171)
- Changed the conversion script to the `scripts/parse.py` shared with digest (`--out-dir` with the default `parsed`, a JSON summary with warning codes on stdout) (#172)
- Added web page addresses through trafilatura (Markdown output, simple HTML fallback) (#172)
- Added SRT and VTT caption cleanup (timing lines, style tags and consecutive duplicate lines removed, `--start`, `--end` and `--timestamps` applied) (#172)
- Added the `text_empty` warning for results with almost no text (#172)
- Added a conversion route for environments that cannot run the script (documents and images read by the model, web addresses through the web reading tool of the environment, a caption file or transcript requested for audio) (#172)
- Changed the install guide to packages per input type (httpx, trafilatura, beautifulsoup4 and lxml added, a retry with `SETUPTOOLS_USE_DISTUTILS=stdlib` after a pyhwp build error) (#172)
- Action needed: set the output folder with `--out-dir` and read the result paths from the JSON summary (the output file path argument removed) (#172)

* 음성 전사 방식을 markitdown의 Google 웹 음성 API 전송에서 faster-whisper 로컬 전사로 변경 (사용자 기기 안의 음성 처리, 영어 고정 대신 언어 자동 감지) (#163)
* 음성 및 영상 형식에 ogg, opus, aac, flac, wma, webm, amr, mkv, avi, mov 추가 (#163)
* `--probe`, `--model`, `--language`, `--beam-size`, `--start`, `--end`, `--timestamps` 옵션 및 모델별 예상 시간 기반 전사 모델 선택 절차 추가 (#163)
* 음성 결과 형식을 전사 구간별 마크다운 문단으로 변경 (YAML 머리말의 duration, language, language_probability, model, decoder 기록) (#163)
* 음성이나 영상이 든 ZIP 파일의 처리를 종료 코드 2 중단 후 파일별 변환 안내로 변경 (#163)
* `--allow-audio-upload` 옵션 및 설치 명령의 markitdown audio-transcription 추가 기능 삭제 (#163)
* 음성 및 영상 변환 시 faster-whisper 및 av<19 설치 필요 (#163)
* python-hwpx 요구 버전을 6.12.0 고정에서 `"python-hwpx>=7.3.1,<8"`과 `"python-hwpx-automation>=8.3.1,<9"` 범위로 변경 (python-hwpx-automation의 to_markdown을 HWPX 변환 1순위로 적용, 기존 2순위와 3순위 엔진 유지, 범위 밖 버전에서 `[WARN]` 줄 출력 후 다음 엔진으로 진행) (#164)
* 1순위 외 엔진으로 변환한 HWPX 결과의 `[WARN]` 줄 출력 추가 (사용된 엔진, 1순위의 오류 문구, Markdown 표 미출력 가능성 안내) (#164)
* HWPX 변환 결과의 Markdown 문법 중복 글자를 to_markdown의 이스케이프 표기로 변경 (`R&amp;D`, `3\~5` 등, 원문 글자로 읽는 단계 추가) (#164)
* python-hwpx 오류에 따른 HWPX 변환 실패와 실행 출력의 DeprecationWarning 줄에 대한 대응 단계 추가 (하한 버전 재설치 후 재실행, 실패한 호출부 한정 수정, 경고 문구의 최종 보고 기재) (#164)
* HWP 변환에 to_markdown 직접 변환과 rhwp의 HWPX 변환 엔진 추가 (앞의 두 엔진의 Markdown 표 출력, rhwp를 통한 배포용 문서 변환, pyhwp의 마지막 엔진 유지) (#164, #165)
* rhwp를 사용한 HWP의 HWPX 변환과 HWP 및 HWPX의 PDF 변환 절 추가 (한/글 PDF 내보내기와의 차이 안내, 변환한 쪽의 글자 표시 확인, 기존 실행 파일과 릴리스 바이너리와 cargo 설치 순서의 rhwp 확보) (#164)
* HWPX 변환 전 `"python-hwpx>=7.3.1,<8"` 및 `"python-hwpx-automation>=8.3.1,<9"` 설치 필요 (#164)
* HWP 입력 및 HWP와 HWPX의 파일 변환 시 패키지 설치 단계의 rhwp 확보 절차 추가 (기존 실행 파일, 공개 SHA256 값과 대조한 뒤 `~/.local/bin`에 배치하는 릴리스 바이너리, cargo 설치 순서, 단계별 목적 기준 판단, 체크섬 없는 실행 파일 사용 전 사용자 질의) (#165)
* rhwp의 알 수 없는 명령 또는 옵션 오류에 대한 대응 단계 추가 (`rhwp --help`의 같은 기능 명령 탐색, 스크립트의 `RHWP_HWPX_COMMAND` 값 또는 rhwp 호출부 수정) (#165)
* pyhwp가 표와 그림 내용을 `<표>`, `<그림>`으로 대체한 결과의 `[WARN]` 줄 출력 추가 (#165)
* 새 환경의 hwp5txt 실행 실패 수정 (pyhwp가 의존 패키지로 선언하지 않은 six의 설치 명령 추가) (#165)
* olefile HWP 엔진, 이 엔진이 만들던 HWP `_fulltext.md`, 설치 명령의 olefile 삭제 (#165)
* HWP 변환 전 pyhwp와 함께 six 설치 필요 (#165)
* 설치 안내를 실행 환경별 설치 위치 기준으로 변경 (`--break-system-packages` 안내 삭제, 작업 전용 격리 환경 설치, 시스템 단위 설치의 일회용 환경 한정 즉시 수행, 세션 뒤에도 유지되는 환경의 사용자 허락 후 수행) (#166)
* rhwp 확보 절차를 릴리스 바이너리와 cargo 설치 순서에서 확보 원칙으로 변경 (공식 출처, 배포 상태 확인, 소요 시간 기준의 경로 선택, 무결성, 배치, 주소 예시와 cargo 설치 항목) (#166)
* rhwp의 기본 프로파일 빌드와 사용자 요청 시 매니페스트의 빠른 빌드 프로파일 선택 규칙 추가 (#166)
* rhwp 확보 순서를 고정 순서로 변경 (공식 릴리스의 사전 빌드 실행 파일, 패키지 관리자 설치, 소스 빌드 순, 태그 조회와 자산 직접 수신 이후의 릴리스 경로 실패 판단) (#167)
* 설치 안내를 실행 환경의 기존 패키지와 프로그램 우선 사용 기준으로 변경 (작동하는 기존 rhwp의 버전 무관 사용, 세션 뒤에도 유지되는 환경의 요구 조건 미충족 설치 유지와 격리 환경 설치) (#167)
* 사용자의 PNG 모드 요청 시 rhwp 쪽 PNG 출력으로 PDF를 구성하는 단계 추가 (#167)
* 다른 입력 형식의 처리 방식으로 읽힐 수 있는 PNG 모드 문장 수정 (적용 대상을 HWP와 HWPX의 PDF 변환으로 명시) (#168)
* rhwp 내려받기의 시작 주소를 릴리스 자산 주소로 변경 (체크섬 파일 수신 후 자산 수신, 시도 순서를 정한 실패 기준과 시도별 주소 및 응답의 기록, 네트워크 설정을 유지한 공식 저장소 주소 범위의 시도) (#171)
* 변환 스크립트를 digest와 같은 `scripts/parse.py`로 변경 (`--out-dir` 옵션과 기본값 `parsed`, 표준 출력의 JSON 결과 요약과 경고 코드) (#172)
* trafilatura 기반 웹 페이지 주소 변환 추가 (마크다운 출력, 단순 HTML 대체 추출) (#172)
* SRT 및 VTT 자막 정제 추가 (시간 정보, 서식 태그, 연속 중복 줄 삭제, `--start`, `--end`, `--timestamps` 적용) (#172)
* 글자 수 부족 결과의 `text_empty` 경고 추가 (#172)
* 스크립트 실행 불가 환경의 변환 경로 추가 (모델의 문서 및 이미지 직접 읽기, 실행 환경의 웹 읽기 도구, 음성 입력의 자막 파일 또는 녹취록 요청) (#172)
* 설치 안내를 입력 종류별 패키지 설치로 변경 (httpx, trafilatura, beautifulsoup4, lxml 추가, pyhwp 빌드 오류 시 `SETUPTOOLS_USE_DISTUTILS=stdlib` 재시도) (#172)
* 결과 폴더 지정 방식의 `--out-dir` 옵션 전환 및 JSON 결과 요약의 결과 경로 확인 필요 (출력 파일 경로 인수 삭제) (#172)

### network-analysis
- Changed `setup_font()` to only look for an installed font (the `install_if_missing` argument and the apt-get call removed, with a guide on installing NanumGothic by execution environment) (#166)
- Action needed: remove the `install_if_missing` argument from existing calls to `setup_font()` (#166)
- Added a rule that uses the packages the execution environment already has when they meet the requirements (an unfit existing package kept and the required version installed in an isolated environment on a machine that persists) (#167)

* `setup_font()`를 설치된 글꼴의 탐색 전용으로 변경 (`install_if_missing` 인자와 apt-get 호출 삭제, 실행 환경별 NanumGothic 설치 안내 추가) (#166)
* 기존 `setup_font()` 호출의 `install_if_missing` 인자 삭제 필요 (#166)
* 실행 환경의 기존 패키지 우선 사용 규칙 추가 (세션 뒤에도 유지되는 환경의 요구 조건 미충족 패키지 유지와 격리 환경 설치) (#167)

### network-analysis-lite
- Changed the install guide to say where to install by execution environment (the `--break-system-packages` advice removed, an isolated environment for the work, a system-level install run directly only in a disposable environment and after the user's consent on a machine that persists) (#166)
- Added a rule that uses the packages the execution environment already has when they meet the requirements (an unfit existing package kept and the required version installed in an isolated environment on a machine that persists) (#167)
- Removed the list of tested package versions from the setup section (#168)

* 설치 안내를 실행 환경별 설치 위치 기준으로 변경 (`--break-system-packages` 안내 삭제, 작업 전용 격리 환경 설치, 시스템 단위 설치의 일회용 환경 한정 즉시 수행, 세션 뒤에도 유지되는 환경의 사용자 허락 후 수행) (#166)
* 실행 환경의 기존 패키지 우선 사용 규칙 추가 (세션 뒤에도 유지되는 환경의 요구 조건 미충족 패키지 유지와 격리 환경 설치) (#167)
* 실행 준비 절의 동작 확인 버전 목록 삭제 (#168)

### offline-deps-builder
- Changed the rule on looking for another channel to apply to a channel blocked by the network policy (#168)
- Added a rule for a download command refused by the permission check of the execution environment (no further attempt to get the same file through another channel, and a question to the user about allowing it) (#168)

* 다른 획득 경로의 탐색 조건을 네트워크 정책에 따른 경로 실패로 변경 (#168)
* 실행 환경의 권한 검사가 거부한 내려받기 명령의 처리 규칙 추가 (같은 파일의 다른 경로 수신 중단, 사용자에게 허용 여부 질의) (#168)

### ontology-modeling
- Changed the install guide to say where to install by execution environment (the `--break-system-packages` advice removed, an isolated environment for the work, a system-level install run directly only in a disposable environment and after the user's consent on a machine that persists) (#166)
- Added a rule that uses the packages the execution environment already has when they meet the requirements (an unfit existing package kept and the required version installed in an isolated environment on a machine that persists) (#167)

* 설치 안내를 실행 환경별 설치 위치 기준으로 변경 (`--break-system-packages` 안내 삭제, 작업 전용 격리 환경 설치, 시스템 단위 설치의 일회용 환경 한정 즉시 수행, 세션 뒤에도 유지되는 환경의 사용자 허락 후 수행) (#166)
* 실행 환경의 기존 패키지 우선 사용 규칙 추가 (세션 뒤에도 유지되는 환경의 요구 조건 미충족 패키지 유지와 격리 환경 설치) (#167)

### practical-calc
- Added a rule that uses the packages the execution environment already has when they meet the requirements (an unfit existing package kept and the required version installed in an isolated environment on a machine that persists) (#167)

* 실행 환경의 기존 패키지 우선 사용 규칙 추가 (세션 뒤에도 유지되는 환경의 요구 조건 미충족 패키지 유지와 격리 환경 설치) (#167)

### practical-calc-lite
- Changed the python-hwpx requirement from the 6.12.0 pin to the range `"python-hwpx>=7.3.1,<8"` with `"python-hwpx-automation>=8.3.1,<9"` (HWPX converted with to_markdown of python-hwpx-automation first, the earlier second and third paths kept, a version outside the range reported in one `[WARN]` line before the next path is used) (#164)
- Added a `[WARN]` line when an HWPX result comes from a later path (the path used, the first-choice error, and a note that tables may not come out as Markdown tables) (#164)
- Changed the HWPX conversion output to the escaped form that to_markdown writes for characters overlapping with Markdown syntax (`R&amp;D`, `3\~5` and the like, with a step that reads them as the original characters) (#164)
- Added steps for an HWPX conversion that fails with a python-hwpx error and for DeprecationWarning lines in the run output (reinstall of the lower-bound versions before a rerun, a fix limited to the failing call, the warning text quoted in the final report) (#164)
- Action needed: install `"python-hwpx>=7.3.1,<8"` and `"python-hwpx-automation>=8.3.1,<9"` before converting HWPX (#164)
- Changed HWP conversion from the built-in olefile reader to to_markdown first, then an rhwp conversion to HWPX, then pyhwp (tables written as Markdown tables by the first two paths, distribution documents converted through rhwp, olefile removed from the install command) (#165)
- Added an rhwp setup step to the package installation for HWP input (an existing executable, then the release binary checked against the published SHA256 value and placed in `~/.local/bin`, then cargo install, each sub-step decided by its purpose, and a question to the user before running a binary without a checksum) (#165)
- Added a step for an unknown rhwp command or option (the command with the same function looked up in `rhwp --help`, and `RHWP_HWPX_COMMAND` or the rhwp call in the script fixed) (#165)
- Action needed: install pyhwp and six with `pip install --use-pep517 pyhwp six` before converting HWP (#165)
- Changed the rhwp setup step from the release binary and cargo order to principles (official origin, check of the current distribution, route choice by time needed, integrity and placement, with example addresses and a cargo install item) (#166)
- Added a rule that builds rhwp with the default profile and chooses a faster profile from the package manifest when the user asks for a fast build (#166)
- Changed the order for obtaining rhwp to a fixed order (the prebuilt executable of the official release first, then a package manager install, then a source build, with the release route counted as failed only after the tag lookup over the git protocol and the direct asset download) (#167)
- Changed the install guide to use the packages and programs the execution environment already has when they meet the requirements (a working existing rhwp used whatever its version, an unfit existing install kept and the required version installed in an isolated environment on a machine that persists) (#167)
- Changed the rhwp download to start at the release asset addresses (the checksum file first and then the asset named in it, a failure rule that lists the attempts in order with a record of the address and response of each attempt, attempts kept within the official repository addresses with the network settings left as they are) (#171)

* python-hwpx 요구 버전을 6.12.0 고정에서 `"python-hwpx>=7.3.1,<8"`과 `"python-hwpx-automation>=8.3.1,<9"` 범위로 변경 (python-hwpx-automation의 to_markdown을 HWPX 변환 1순위로 적용, 기존 2순위와 3순위 변환 방법 유지, 범위 밖 버전에서 `[WARN]` 줄 출력 후 다음 변환 방법으로 진행) (#164)
* 1순위 외 변환 방법으로 변환한 HWPX 결과의 `[WARN]` 줄 출력 추가 (사용된 변환 방법, 1순위의 오류 문구, Markdown 표 미출력 가능성 안내) (#164)
* HWPX 변환 결과의 Markdown 문법 중복 글자를 to_markdown의 이스케이프 표기로 변경 (`R&amp;D`, `3\~5` 등, 원문 글자로 읽는 단계 추가) (#164)
* python-hwpx 오류에 따른 HWPX 변환 실패와 실행 출력의 DeprecationWarning 줄에 대한 대응 단계 추가 (하한 버전 재설치 후 재실행, 실패한 호출부 한정 수정, 경고 문구의 최종 보고 기재) (#164)
* HWPX 변환 전 `"python-hwpx>=7.3.1,<8"` 및 `"python-hwpx-automation>=8.3.1,<9"` 설치 필요 (#164)
* HWP 변환 방식을 내장 olefile 판독기에서 to_markdown 직접 변환, rhwp의 HWPX 변환, pyhwp 순서로 변경 (앞의 두 방법의 Markdown 표 출력, rhwp를 통한 배포용 문서 변환, 설치 명령의 olefile 삭제) (#165)
* HWP 입력 시 패키지 설치 단계의 rhwp 확보 절차 추가 (기존 실행 파일, 공개 SHA256 값과 대조한 뒤 `~/.local/bin`에 배치하는 릴리스 바이너리, cargo 설치 순서, 단계별 목적 기준 판단, 체크섬 없는 실행 파일 사용 전 사용자 질의) (#165)
* rhwp의 알 수 없는 명령 또는 옵션 오류에 대한 대응 단계 추가 (`rhwp --help`의 같은 기능 명령 탐색, 스크립트의 `RHWP_HWPX_COMMAND` 값 또는 rhwp 호출부 수정) (#165)
* HWP 변환 전 `pip install --use-pep517 pyhwp six`로 pyhwp 및 six 설치 필요 (#165)
* rhwp 확보 절차를 릴리스 바이너리와 cargo 설치 순서에서 확보 원칙으로 변경 (공식 출처, 배포 상태 확인, 소요 시간 기준의 경로 선택, 무결성, 배치, 주소 예시와 cargo 설치 항목) (#166)
* rhwp의 기본 프로파일 빌드와 사용자 요청 시 매니페스트의 빠른 빌드 프로파일 선택 규칙 추가 (#166)
* rhwp 확보 순서를 고정 순서로 변경 (공식 릴리스의 사전 빌드 실행 파일, 패키지 관리자 설치, 소스 빌드 순, 태그 조회와 자산 직접 수신 이후의 릴리스 경로 실패 판단) (#167)
* 설치 안내를 실행 환경의 기존 패키지와 프로그램 우선 사용 기준으로 변경 (작동하는 기존 rhwp의 버전 무관 사용, 세션 뒤에도 유지되는 환경의 요구 조건 미충족 설치 유지와 격리 환경 설치) (#167)
* rhwp 내려받기의 시작 주소를 릴리스 자산 주소로 변경 (체크섬 파일 수신 후 자산 수신, 시도 순서를 정한 실패 기준과 시도별 주소 및 응답의 기록, 네트워크 설정을 유지한 공식 저장소 주소 범위의 시도) (#171)

### pref-architect
- Added authoring principles for always-on instructions and modules, in the design principles and the code-standard module (new code and instructions as a source of bugs and maintenance work, wording not limited to one tool or operating system, observations and measurements tied to one environment at one time written as run-time checks, instructions fixed in detail carrying a burden like that of code) (#166)
- Changed the install line of the code-standard module to say where to install by execution environment (the `--break-system-packages` example removed) (#166)
- Added dependence on a specific tool to the costs of new code and instructions named in the design principles and the code-standard module (#169, #170)

* 설계 원칙과 code-standard 모듈에 상시 지침 및 모듈의 작성 원칙 추가 (새 코드와 지침의 버그 및 유지보수 소요, 특정 도구와 운영체제에 한정되지 않는 서술, 특정 시점과 환경의 관찰 및 실측의 실행 시점 확인 절차 서술, 세부까지 고정한 지침의 코드 고정과 유사한 부담) (#166)
* code-standard 모듈의 설치 문장을 실행 환경별 설치 위치 기준으로 변경 (`--break-system-packages` 예시 삭제) (#166)
* 설계 원칙과 code-standard 모듈에서 새 코드와 지침의 비용 항목에 특정 도구 의존성 추가 (#169, #170)

### project-plan
- Changed the python-hwpx requirement from the 6.12.0 pin to the range `"python-hwpx>=7.3.1,<8"` with `"python-hwpx-automation>=8.3.1,<9"` (HWPX converted with to_markdown of python-hwpx-automation first, the earlier second and third paths kept, a version outside the range reported in one `[WARN]` line before the next path is used) (#164)
- Added a `[WARN]` line when an HWPX result comes from a later path (the path used, the first-choice error, and a note that tables may not come out as Markdown tables) (#164)
- Changed the HWPX conversion output to the escaped form that to_markdown writes for characters overlapping with Markdown syntax (`R&amp;D`, `3\~5` and the like, with a step that reads them as the original characters) (#164)
- Added steps for an HWPX conversion that fails with a python-hwpx error and for DeprecationWarning lines in the run output (reinstall of the lower-bound versions before a rerun, a fix limited to the failing call, the warning text quoted in the final report) (#164)
- Action needed: install `"python-hwpx>=7.3.1,<8"` and `"python-hwpx-automation>=8.3.1,<9"` before converting HWPX (#164)
- Added HWP conversion to to_md.py with to_markdown first, then an rhwp conversion to HWPX, then pyhwp (tables written as Markdown tables by the first two paths, and an HWPX or PDF copy requested when all three fail) (#165)
- Added an rhwp setup step to the package installation for HWP input (an existing executable, then the release binary checked against the published SHA256 value and placed in `~/.local/bin`, then cargo install, each sub-step decided by its purpose, and a question to the user before running a binary without a checksum) (#165)
- Added a step for an unknown rhwp command or option (the command with the same function looked up in `rhwp --help`, and `RHWP_HWPX_COMMAND` or the rhwp call in the script fixed) (#165)
- Action needed: install pyhwp and six with `pip install --use-pep517 pyhwp six` before converting HWP (#165)
- Changed the rhwp setup step from the release binary and cargo order to principles (official origin, check of the current distribution, route choice by time needed, integrity and placement, with example addresses and a cargo install item) (#166)
- Added a rule that builds rhwp with the default profile and chooses a faster profile from the package manifest when the user asks for a fast build (#166)
- Changed the order for obtaining rhwp to a fixed order (the prebuilt executable of the official release first, then a package manager install, then a source build, with the release route counted as failed only after the tag lookup over the git protocol and the direct asset download) (#167)
- Changed the install guide to use the packages and programs the execution environment already has when they meet the requirements (a working existing rhwp used whatever its version, an unfit existing install kept and the required version installed in an isolated environment on a machine that persists) (#167)
- Changed the rhwp download to start at the release asset addresses (the checksum file first and then the asset named in it, a failure rule that lists the attempts in order with a record of the address and response of each attempt, attempts kept within the official repository addresses with the network settings left as they are) (#171)

* python-hwpx 요구 버전을 6.12.0 고정에서 `"python-hwpx>=7.3.1,<8"`과 `"python-hwpx-automation>=8.3.1,<9"` 범위로 변경 (python-hwpx-automation의 to_markdown을 HWPX 변환 1순위로 적용, 기존 2순위와 3순위 변환 방법 유지, 범위 밖 버전에서 `[WARN]` 줄 출력 후 다음 변환 방법으로 진행) (#164)
* 1순위 외 변환 방법으로 변환한 HWPX 결과의 `[WARN]` 줄 출력 추가 (사용된 변환 방법, 1순위의 오류 문구, Markdown 표 미출력 가능성 안내) (#164)
* HWPX 변환 결과의 Markdown 문법 중복 글자를 to_markdown의 이스케이프 표기로 변경 (`R&amp;D`, `3\~5` 등, 원문 글자로 읽는 단계 추가) (#164)
* python-hwpx 오류에 따른 HWPX 변환 실패와 실행 출력의 DeprecationWarning 줄에 대한 대응 단계 추가 (하한 버전 재설치 후 재실행, 실패한 호출부 한정 수정, 경고 문구의 최종 보고 기재) (#164)
* HWPX 변환 전 `"python-hwpx>=7.3.1,<8"` 및 `"python-hwpx-automation>=8.3.1,<9"` 설치 필요 (#164)
* to_md.py의 HWP 변환 추가 (to_markdown 직접 변환, rhwp의 HWPX 변환, pyhwp 순서, 앞의 두 방법의 Markdown 표 출력, 세 방법 모두 실패 시 HWPX나 PDF 파일 요청) (#165)
* HWP 입력 시 패키지 설치 단계의 rhwp 확보 절차 추가 (기존 실행 파일, 공개 SHA256 값과 대조한 뒤 `~/.local/bin`에 배치하는 릴리스 바이너리, cargo 설치 순서, 단계별 목적 기준 판단, 체크섬 없는 실행 파일 사용 전 사용자 질의) (#165)
* rhwp의 알 수 없는 명령 또는 옵션 오류에 대한 대응 단계 추가 (`rhwp --help`의 같은 기능 명령 탐색, 스크립트의 `RHWP_HWPX_COMMAND` 값 또는 rhwp 호출부 수정) (#165)
* HWP 변환 전 `pip install --use-pep517 pyhwp six`로 pyhwp 및 six 설치 필요 (#165)
* rhwp 확보 절차를 릴리스 바이너리와 cargo 설치 순서에서 확보 원칙으로 변경 (공식 출처, 배포 상태 확인, 소요 시간 기준의 경로 선택, 무결성, 배치, 주소 예시와 cargo 설치 항목) (#166)
* rhwp의 기본 프로파일 빌드와 사용자 요청 시 매니페스트의 빠른 빌드 프로파일 선택 규칙 추가 (#166)
* rhwp 확보 순서를 고정 순서로 변경 (공식 릴리스의 사전 빌드 실행 파일, 패키지 관리자 설치, 소스 빌드 순, 태그 조회와 자산 직접 수신 이후의 릴리스 경로 실패 판단) (#167)
* 설치 안내를 실행 환경의 기존 패키지와 프로그램 우선 사용 기준으로 변경 (작동하는 기존 rhwp의 버전 무관 사용, 세션 뒤에도 유지되는 환경의 요구 조건 미충족 설치 유지와 격리 환경 설치) (#167)
* rhwp 내려받기의 시작 주소를 릴리스 자산 주소로 변경 (체크섬 파일 수신 후 자산 수신, 시도 순서를 정한 실패 기준과 시도별 주소 및 응답의 기록, 네트워크 설정을 유지한 공식 저장소 주소 범위의 시도) (#171)

### rfp-strategy
- Changed the python-hwpx requirement from the 6.12.0 pin to the range `"python-hwpx>=7.3.1,<8"` with `"python-hwpx-automation>=8.3.1,<9"` (HWPX converted with to_markdown of python-hwpx-automation first, the earlier second and third paths kept, a version outside the range reported in one `[WARN]` line before the next path is used) (#164)
- Added a `[WARN]` line when an HWPX result comes from a later path (the path used, the first-choice error, and a note that tables may not come out as Markdown tables) (#164)
- Changed the HWPX conversion output to the escaped form that to_markdown writes for characters overlapping with Markdown syntax (`R&amp;D`, `3\~5` and the like, with a step that reads them as the original characters) (#164)
- Added steps for an HWPX conversion that fails with a python-hwpx error and for DeprecationWarning lines in the run output (reinstall of the lower-bound versions before a rerun, a fix limited to the failing call, the warning text quoted in the final report) (#164)
- Action needed: install `"python-hwpx>=7.3.1,<8"` and `"python-hwpx-automation>=8.3.1,<9"` before converting HWPX (#164)
- Changed HWP conversion from pyhwp then olefile to to_markdown first, then an rhwp conversion to HWPX, then pyhwp (tables written as Markdown tables by the first two paths, distribution documents converted through rhwp, olefile removed from the reader and the install command) (#165)
- Changed hwp5txt to run through the current Python with its output decoded as UTF-8 (#165)
- Added an rhwp setup step to the package installation for HWP input (an existing executable, then the release binary checked against the published SHA256 value and placed in `~/.local/bin`, then cargo install, each sub-step decided by its purpose, and a question to the user before running a binary without a checksum) (#165)
- Added a step for an unknown rhwp command or option (the command with the same function looked up in `rhwp --help`, and `RHWP_HWPX_COMMAND` or the rhwp call in the script fixed) (#165)
- Changed the rhwp setup step from the release binary and cargo order to principles (official origin, check of the current distribution, route choice by time needed, integrity and placement, with example addresses and a cargo install item) (#166)
- Added a rule that builds rhwp with the default profile and chooses a faster profile from the package manifest when the user asks for a fast build (#166)
- Changed the order for obtaining rhwp to a fixed order (the prebuilt executable of the official release first, then a package manager install, then a source build, with the release route counted as failed only after the tag lookup over the git protocol and the direct asset download) (#167)
- Changed the install guide to use the packages and programs the execution environment already has when they meet the requirements (a working existing rhwp used whatever its version, an unfit existing install kept and the required version installed in an isolated environment on a machine that persists) (#167)
- Changed the rhwp download to start at the release asset addresses (the checksum file first and then the asset named in it, a failure rule that lists the attempts in order with a record of the address and response of each attempt, attempts kept within the official repository addresses with the network settings left as they are) (#171)

* python-hwpx 요구 버전을 6.12.0 고정에서 `"python-hwpx>=7.3.1,<8"`과 `"python-hwpx-automation>=8.3.1,<9"` 범위로 변경 (python-hwpx-automation의 to_markdown을 HWPX 변환 1순위로 적용, 기존 2순위와 3순위 변환 방법 유지, 범위 밖 버전에서 `[WARN]` 줄 출력 후 다음 변환 방법으로 진행) (#164)
* 1순위 외 변환 방법으로 변환한 HWPX 결과의 `[WARN]` 줄 출력 추가 (사용된 변환 방법, 1순위의 오류 문구, Markdown 표 미출력 가능성 안내) (#164)
* HWPX 변환 결과의 Markdown 문법 중복 글자를 to_markdown의 이스케이프 표기로 변경 (`R&amp;D`, `3\~5` 등, 원문 글자로 읽는 단계 추가) (#164)
* python-hwpx 오류에 따른 HWPX 변환 실패와 실행 출력의 DeprecationWarning 줄에 대한 대응 단계 추가 (하한 버전 재설치 후 재실행, 실패한 호출부 한정 수정, 경고 문구의 최종 보고 기재) (#164)
* HWPX 변환 전 `"python-hwpx>=7.3.1,<8"` 및 `"python-hwpx-automation>=8.3.1,<9"` 설치 필요 (#164)
* HWP 변환 방식을 pyhwp와 olefile 순서에서 to_markdown 직접 변환, rhwp의 HWPX 변환, pyhwp 순서로 변경 (앞의 두 방법의 Markdown 표 출력, rhwp를 통한 배포용 문서 변환, 판독기와 설치 명령의 olefile 삭제) (#165)
* hwp5txt 실행 방식을 현재 파이썬 실행 및 UTF-8 출력 해독으로 변경 (#165)
* HWP 입력 시 패키지 설치 단계의 rhwp 확보 절차 추가 (기존 실행 파일, 공개 SHA256 값과 대조한 뒤 `~/.local/bin`에 배치하는 릴리스 바이너리, cargo 설치 순서, 단계별 목적 기준 판단, 체크섬 없는 실행 파일 사용 전 사용자 질의) (#165)
* rhwp의 알 수 없는 명령 또는 옵션 오류에 대한 대응 단계 추가 (`rhwp --help`의 같은 기능 명령 탐색, 스크립트의 `RHWP_HWPX_COMMAND` 값 또는 rhwp 호출부 수정) (#165)
* rhwp 확보 절차를 릴리스 바이너리와 cargo 설치 순서에서 확보 원칙으로 변경 (공식 출처, 배포 상태 확인, 소요 시간 기준의 경로 선택, 무결성, 배치, 주소 예시와 cargo 설치 항목) (#166)
* rhwp의 기본 프로파일 빌드와 사용자 요청 시 매니페스트의 빠른 빌드 프로파일 선택 규칙 추가 (#166)
* rhwp 확보 순서를 고정 순서로 변경 (공식 릴리스의 사전 빌드 실행 파일, 패키지 관리자 설치, 소스 빌드 순, 태그 조회와 자산 직접 수신 이후의 릴리스 경로 실패 판단) (#167)
* 설치 안내를 실행 환경의 기존 패키지와 프로그램 우선 사용 기준으로 변경 (작동하는 기존 rhwp의 버전 무관 사용, 세션 뒤에도 유지되는 환경의 요구 조건 미충족 설치 유지와 격리 환경 설치) (#167)
* rhwp 내려받기의 시작 주소를 릴리스 자산 주소로 변경 (체크섬 파일 수신 후 자산 수신, 시도 순서를 정한 실패 기준과 시도별 주소 및 응답의 기록, 네트워크 설정을 유지한 공식 저장소 주소 범위의 시도) (#171)

### skill-forge
- Added authoring principles for skills and agent instructions (new code and instructions as a source of bugs and maintenance work, wording not limited to one harness or operating system, observations and measurements tied to one environment at one time written as run-time checks, instructions fixed in detail carrying a burden like that of code) (#166)
- Changed the authoring rules so that commands are handled in the default-value rule only (a default command with the criteria for changing it by execution environment, in place of fixing commands and of describing install commands by purpose and criteria) (#168)
- Added an authoring rule for a program that a skill downloads and runs (the official source named, and the file compared with the published checksum or signature before the run when that value can be obtained) (#168)
- Added dependence on a specific harness to the costs of new code and instructions named in the authoring principles (#169, #170)

* 스킬과 에이전트 지침의 작성 원칙 추가 (새 코드와 지침의 버그 및 유지보수 소요, 특정 하네스와 운영체제에 한정되지 않는 서술, 특정 시점과 환경의 관찰 및 실측의 실행 시점 확인 절차 서술, 세부까지 고정한 지침의 코드 고정과 유사한 부담) (#166)
* 작성 규칙의 명령 서술 위치를 기본값 규칙으로 변경 (기본 명령과 실행 환경별 변경 기준 제시, 명령 고정 지시와 설치 명령의 목적 및 판단 기준 서술 지시 삭제) (#168)
* 스킬이 내려받아 실행하는 프로그램의 작성 규칙 추가 (공식 출처 지정, 공개된 체크섬이나 서명의 확보 시 실행 전 대조) (#168)
* 작성 원칙에서 새 코드와 지침의 비용 항목에 특정 하네스 의존성 추가 (#169, #170)

## 2026-12-12

### biz-code-style
- Added a rule that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)
- Added a rule that keeps numbers in headers and parenthetical subtitles to a minimum and writes them in qualitative terms first (number announcements and numbers unrelated to the key message treated as noise, a number kept after a conservative judgment when removing it would change what the header refers to or weaken the key message, and only the symbols and numbers a header needs in the output check) (#157, #158)
- Changed the tilde ban to a rule for tilde use (a tilde written so that it displays as a literal character by a backslash escape and so on, the strikethrough that two or more tildes in one paragraph or item can cause in Markdown given as the reason, and a check after writing that every tilde displays literally and that the syntax of Markdown, other markup languages and code is intact) (#159)
- Changed the rule for middle dots, slashes and joining hyphens to the rule for joining symbols shared across the writing skills (words and sentences built as if the middle dot, the slash and the joining hyphen that list or link words did not exist, official notation written as in the original of an official name in any kind of text, conventional notation used rarely and only in documents formally submitted outside the organization after a conservative judgment, and everyday and communicative text written without joining symbols except in official notation) (#160)
- Changed the tilde rule to follow the display format of the text (the backslash escape example removed, a tilde written in the way that fits the display format such as rendered Markdown, plain text, a document file and code, the differing handling of the tilde across display formats given as the reason, and the strikethrough that two or more tildes in one paragraph or item can cause stated for rendered Markdown) (#161)

* 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)
* 헤더와 괄호 소제목의 숫자 사용 최소화와 정성적 표현 우선 작성 규칙 추가 (핵심 메시지와 무관한 숫자 및 숫자 선언의 노이즈 판단, 지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 숫자 사용, 결과물 점검 항목의 기호 및 숫자 기준) (#157, #158)
* 물결표 금지 규칙을 물결표 사용 규칙으로 변경 (백슬래시 이스케이프 등을 통한 물결표의 문자 그대로 표시, 같은 문단이나 항목 안의 물결표 둘 이상에 따른 마크다운 취소선 표시 가능성, 작성 후 물결표의 표시 상태 및 마크다운, 그 밖의 마크업 언어, 코드 등의 문법 유지 여부 확인) (#159)
* 가운뎃점, 빗금, 연결 하이픈 규칙을 글쓰기 스킬 공통의 연결 기호 규칙으로 변경 (낱말을 나열하거나 연결하는 가운뎃점, 빗금, 하이픈 없는 낱말 및 문장 구성, 글의 종류와 무관한 공식 명칭 원문 표기의 유지, 보수적 판단에 따른 외부 공식 제출 문서의 관행 표기 사용, 공식 표기를 제외한 일상 글 및 소통 글의 연결 기호 미사용) (#160)
* 물결표 사용 규칙을 글의 표시 형식 기준으로 변경 (백슬래시 이스케이프 예시의 삭제, 마크다운 렌더링, 일반 텍스트, 문서 파일, 코드 등 글의 표시 형식에 맞는 표기 방법의 사용, 표시 형식별 물결표 처리 방식의 차이, 마크다운 렌더링에 한정한 물결표 둘 이상의 취소선 표시 가능성) (#161)

### biz-code-style-lite
- Added a rule that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)
- Added a rule that keeps numbers in headers and parenthetical subtitles to a minimum and writes them in qualitative terms first (number announcements and numbers unrelated to the key message treated as noise, a number kept after a conservative judgment when removing it would change what the header refers to or weaken the key message, and only the symbols and numbers a header needs in the output check) (#157, #158)
- Changed the tilde ban to a rule for tilde use (a tilde written so that it displays as a literal character by a backslash escape and so on, the strikethrough that two or more tildes in one paragraph or item can cause in Markdown given as the reason, and a check after writing that every tilde displays literally and that the syntax of Markdown, other markup languages and code is intact) (#159)
- Changed the rule for middle dots, slashes and joining hyphens to the rule for joining symbols shared across the writing skills (words and sentences built as if the middle dot, the slash and the joining hyphen that list or link words did not exist, official notation written as in the original of an official name in any kind of text, conventional notation used rarely and only in documents formally submitted outside the organization after a conservative judgment, and everyday and communicative text written without joining symbols except in official notation) (#160)
- Changed the tilde rule to follow the display format of the text (the backslash escape example removed, a tilde written in the way that fits the display format such as rendered Markdown, plain text, a document file and code, the differing handling of the tilde across display formats given as the reason, and the strikethrough that two or more tildes in one paragraph or item can cause stated for rendered Markdown) (#161)

* 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)
* 헤더와 괄호 소제목의 숫자 사용 최소화와 정성적 표현 우선 작성 규칙 추가 (핵심 메시지와 무관한 숫자 및 숫자 선언의 노이즈 판단, 지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 숫자 사용, 결과물 점검 항목의 기호 및 숫자 기준) (#157, #158)
* 물결표 금지 규칙을 물결표 사용 규칙으로 변경 (백슬래시 이스케이프 등을 통한 물결표의 문자 그대로 표시, 같은 문단이나 항목 안의 물결표 둘 이상에 따른 마크다운 취소선 표시 가능성, 작성 후 물결표의 표시 상태 및 마크다운, 그 밖의 마크업 언어, 코드 등의 문법 유지 여부 확인) (#159)
* 가운뎃점, 빗금, 연결 하이픈 규칙을 글쓰기 스킬 공통의 연결 기호 규칙으로 변경 (낱말을 나열하거나 연결하는 가운뎃점, 빗금, 하이픈 없는 낱말 및 문장 구성, 글의 종류와 무관한 공식 명칭 원문 표기의 유지, 보수적 판단에 따른 외부 공식 제출 문서의 관행 표기 사용, 공식 표기를 제외한 일상 글 및 소통 글의 연결 기호 미사용) (#160)
* 물결표 사용 규칙을 글의 표시 형식 기준으로 변경 (백슬래시 이스케이프 예시의 삭제, 마크다운 렌더링, 일반 텍스트, 문서 파일, 코드 등 글의 표시 형식에 맞는 표기 방법의 사용, 표시 형식별 물결표 처리 방식의 차이, 마크다운 렌더링에 한정한 물결표 둘 이상의 취소선 표시 가능성) (#161)

### clear-comm
- Changed the symbol rule to restrict only tildes at the end of a sentence (other tildes such as those in ranges left outside the rule) (#159)
- Changed the symbol rule to build words and sentences without joining symbols (the middle dot, the slash and the joining hyphen that list or link words treated as characters that do not exist, and official notation written as in the original of an official name after a conservative judgment) (#160)

* 기호 규칙의 물결표 제한 대상을 문장 끝의 물결표로 변경 (범위 표기 등 그 밖의 물결표는 제한 대상에서 제외) (#159)
* 기호 규칙을 연결 기호 없는 낱말 및 문장 구성 기준으로 변경 (낱말을 나열하거나 연결하는 가운뎃점, 빗금, 붙임표의 미사용, 보수적 판단에 따른 공식 명칭 원문 표기의 유지) (#160)

### digest
- Added a rule that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)
- Added a rule that keeps numbers in headers and parenthetical subtitles to a minimum and writes them in qualitative terms first (number announcements and numbers unrelated to the key message treated as noise, a number kept after a conservative judgment when removing it would change what the header refers to or weaken the key message, and only the symbols and numbers a header needs in the output check) (#157, #158)
- Changed the tilde ban to a rule for tilde use (a tilde written so that it displays as a literal character by a backslash escape and so on, the strikethrough that two or more tildes in one paragraph or item can cause in Markdown given as the reason, and a check after writing that every tilde displays literally and that the syntax of Markdown, other markup languages and code is intact) (#159)
- Changed the tilde rule to follow the display format of the text (the backslash escape example removed, a tilde written in the way that fits the display format such as rendered Markdown, plain text, a document file and code, the differing handling of the tilde across display formats given as the reason, and the strikethrough that two or more tildes in one paragraph or item can cause stated for rendered Markdown) (#161)

* 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)
* 헤더와 괄호 소제목의 숫자 사용 최소화와 정성적 표현 우선 작성 규칙 추가 (핵심 메시지와 무관한 숫자 및 숫자 선언의 노이즈 판단, 지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 숫자 사용, 결과물 점검 항목의 기호 및 숫자 기준) (#157, #158)
* 물결표 금지 규칙을 물결표 사용 규칙으로 변경 (백슬래시 이스케이프 등을 통한 물결표의 문자 그대로 표시, 같은 문단이나 항목 안의 물결표 둘 이상에 따른 마크다운 취소선 표시 가능성, 작성 후 물결표의 표시 상태 및 마크다운, 그 밖의 마크업 언어, 코드 등의 문법 유지 여부 확인) (#159)
* 물결표 사용 규칙을 글의 표시 형식 기준으로 변경 (백슬래시 이스케이프 예시의 삭제, 마크다운 렌더링, 일반 텍스트, 문서 파일, 코드 등 글의 표시 형식에 맞는 표기 방법의 사용, 표시 형식별 물결표 처리 방식의 차이, 마크다운 렌더링에 한정한 물결표 둘 이상의 취소선 표시 가능성) (#161)

### environment-analysis
- Added a rule that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)
- Added a rule that keeps numbers in headers and parenthetical subtitles to a minimum and writes them in qualitative terms first (number announcements and numbers unrelated to the key message treated as noise, a number kept after a conservative judgment when removing it would change what the header refers to or weaken the key message, and only the symbols and numbers a header needs in the output check) (#157, #158)
- Changed the tilde ban to a rule for tilde use (a tilde written so that it displays as a literal character by a backslash escape and so on, the strikethrough that two or more tildes in one paragraph or item can cause in Markdown given as the reason, and a check after writing that every tilde displays literally and that the syntax of Markdown, other markup languages and code is intact) (#159)
- Changed the tilde rule to follow the display format of the text (the backslash escape example removed, a tilde written in the way that fits the display format such as rendered Markdown, plain text, a document file and code, the differing handling of the tilde across display formats given as the reason, and the strikethrough that two or more tildes in one paragraph or item can cause stated for rendered Markdown) (#161)

* 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)
* 헤더와 괄호 소제목의 숫자 사용 최소화와 정성적 표현 우선 작성 규칙 추가 (핵심 메시지와 무관한 숫자 및 숫자 선언의 노이즈 판단, 지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 숫자 사용, 결과물 점검 항목의 기호 및 숫자 기준) (#157, #158)
* 물결표 금지 규칙을 물결표 사용 규칙으로 변경 (백슬래시 이스케이프 등을 통한 물결표의 문자 그대로 표시, 같은 문단이나 항목 안의 물결표 둘 이상에 따른 마크다운 취소선 표시 가능성, 작성 후 물결표의 표시 상태 및 마크다운, 그 밖의 마크업 언어, 코드 등의 문법 유지 여부 확인) (#159)
* 물결표 사용 규칙을 글의 표시 형식 기준으로 변경 (백슬래시 이스케이프 예시의 삭제, 마크다운 렌더링, 일반 텍스트, 문서 파일, 코드 등 글의 표시 형식에 맞는 표기 방법의 사용, 표시 형식별 물결표 처리 방식의 차이, 마크다운 렌더링에 한정한 물결표 둘 이상의 취소선 표시 가능성) (#161)

### environment-analysis-lite
- Added a rule that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)
- Added a rule that keeps numbers in headers and parenthetical subtitles to a minimum and writes them in qualitative terms first (number announcements and numbers unrelated to the key message treated as noise, a number kept after a conservative judgment when removing it would change what the header refers to or weaken the key message, and only the symbols and numbers a header needs in the output check) (#157, #158)
- Changed the tilde ban to a rule for tilde use (a tilde written so that it displays as a literal character by a backslash escape and so on, the strikethrough that two or more tildes in one paragraph or item can cause in Markdown given as the reason, and a check after writing that every tilde displays literally and that the syntax of Markdown, other markup languages and code is intact) (#159)
- Changed the tilde rule to follow the display format of the text (the backslash escape example removed, a tilde written in the way that fits the display format such as rendered Markdown, plain text, a document file and code, the differing handling of the tilde across display formats given as the reason, and the strikethrough that two or more tildes in one paragraph or item can cause stated for rendered Markdown) (#161)

* 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)
* 헤더와 괄호 소제목의 숫자 사용 최소화와 정성적 표현 우선 작성 규칙 추가 (핵심 메시지와 무관한 숫자 및 숫자 선언의 노이즈 판단, 지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 숫자 사용, 결과물 점검 항목의 기호 및 숫자 기준) (#157, #158)
* 물결표 금지 규칙을 물결표 사용 규칙으로 변경 (백슬래시 이스케이프 등을 통한 물결표의 문자 그대로 표시, 같은 문단이나 항목 안의 물결표 둘 이상에 따른 마크다운 취소선 표시 가능성, 작성 후 물결표의 표시 상태 및 마크다운, 그 밖의 마크업 언어, 코드 등의 문법 유지 여부 확인) (#159)
* 물결표 사용 규칙을 글의 표시 형식 기준으로 변경 (백슬래시 이스케이프 예시의 삭제, 마크다운 렌더링, 일반 텍스트, 문서 파일, 코드 등 글의 표시 형식에 맞는 표기 방법의 사용, 표시 형식별 물결표 처리 방식의 차이, 마크다운 렌더링에 한정한 물결표 둘 이상의 취소선 표시 가능성) (#161)

### five-forces
- Added a rule that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)

* 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)

### grand-viz-style
- Added a rule that keeps numbers in head messages to a minimum and states their judgment in qualitative terms (a number kept after a conservative judgment when rewording would change what the head message refers to or weaken the key message, and only the figures the head message needs in the output check) (#157)
- Removed the head message number rule added in #157, returning the head message and its output check item to their earlier wording (#162)

* 헤드메시지의 수치 사용 최소화와 정성적 표현의 판단 서술 규칙 추가 (지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 수치 사용, 결과물 점검 항목의 필요 수치 기준) (#157)
* #157의 헤드메시지 수치 규칙 삭제 (헤드메시지 항목 및 결과물 점검 항목의 이전 문구 복원) (#162)

### logical-write
- Added a rule that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)
- Added a rule that keeps numbers in headers and parenthetical subtitles to a minimum and writes them in qualitative terms first (number announcements and numbers unrelated to the key message treated as noise, a number kept after a conservative judgment when removing it would change what the header refers to or weaken the key message, and only the symbols and numbers a header needs in the output check) (#157, #158)
- Changed the tilde ban to a rule for tilde use (a tilde written so that it displays as a literal character by a backslash escape and so on, the strikethrough that two or more tildes in one paragraph or item can cause in Markdown given as the reason, and a check after writing that every tilde displays literally and that the syntax of Markdown, other markup languages and code is intact, with the output check item and the tilde row of the common notation table changed to match) (#159)
- Changed the rule for middle dots, slashes and joining hyphens to the rule for joining symbols shared across the writing skills (words and sentences built as if the middle dot, the slash and the joining hyphen that list or link words did not exist, official notation written as in the original of an official name in any kind of text, conventional notation used rarely and only in documents formally submitted outside the organization after a conservative judgment, and everyday and communicative text written without joining symbols except in official notation) (#160)
- Changed the tilde rule to follow the display format of the text (the backslash escape example removed, a tilde written in the way that fits the display format such as rendered Markdown, plain text, a document file and code, the differing handling of the tilde across display formats given as the reason, and the strikethrough that two or more tildes in one paragraph or item can cause stated for rendered Markdown, with the tilde row of the common notation table changed to match) (#161)

* 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)
* 헤더와 괄호 소제목의 숫자 사용 최소화와 정성적 표현 우선 작성 규칙 추가 (핵심 메시지와 무관한 숫자 및 숫자 선언의 노이즈 판단, 지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 숫자 사용, 결과물 점검 항목의 기호 및 숫자 기준) (#157, #158)
* 물결표 금지 규칙을 물결표 사용 규칙으로 변경 (백슬래시 이스케이프 등을 통한 물결표의 문자 그대로 표시, 같은 문단이나 항목 안의 물결표 둘 이상에 따른 마크다운 취소선 표시 가능성, 작성 후 물결표의 표시 상태 및 마크다운, 그 밖의 마크업 언어, 코드 등의 문법 유지 여부 확인, 산출 전 점검 항목 및 공통 표기 표의 물결표 기준 동일 변경) (#159)
* 가운뎃점, 빗금, 연결 하이픈 규칙을 글쓰기 스킬 공통의 연결 기호 규칙으로 변경 (낱말을 나열하거나 연결하는 가운뎃점, 빗금, 하이픈 없는 낱말 및 문장 구성, 글의 종류와 무관한 공식 명칭 원문 표기의 유지, 보수적 판단에 따른 외부 공식 제출 문서의 관행 표기 사용, 공식 표기를 제외한 일상 글 및 소통 글의 연결 기호 미사용) (#160)
* 물결표 사용 규칙을 글의 표시 형식 기준으로 변경 (백슬래시 이스케이프 예시의 삭제, 마크다운 렌더링, 일반 텍스트, 문서 파일, 코드 등 글의 표시 형식에 맞는 표기 방법의 사용, 표시 형식별 물결표 처리 방식의 차이, 마크다운 렌더링에 한정한 물결표 둘 이상의 취소선 표시 가능성, 공통 표기 표의 물결표 처리 기준 동일 변경) (#161)

### logical-write-lite
- Added a rule that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)
- Added a rule that keeps numbers in headers and parenthetical subtitles to a minimum and writes them in qualitative terms first (number announcements and numbers unrelated to the key message treated as noise, a number kept after a conservative judgment when removing it would change what the header refers to or weaken the key message, and only the symbols and numbers a header needs in the output check) (#157, #158)
- Changed the tilde ban to a rule for tilde use (a tilde written so that it displays as a literal character by a backslash escape and so on, the strikethrough that two or more tildes in one paragraph or item can cause in Markdown given as the reason, and a check after writing that every tilde displays literally and that the syntax of Markdown, other markup languages and code is intact) (#159)
- Changed the rule for middle dots, slashes and joining hyphens to the rule for joining symbols shared across the writing skills (words and sentences built as if the middle dot, the slash and the joining hyphen that list or link words did not exist, official notation written as in the original of an official name in any kind of text, conventional notation used rarely and only in documents formally submitted outside the organization after a conservative judgment, and everyday and communicative text written without joining symbols except in official notation) (#160)
- Changed the tilde rule to follow the display format of the text (the backslash escape example removed, a tilde written in the way that fits the display format such as rendered Markdown, plain text, a document file and code, the differing handling of the tilde across display formats given as the reason, and the strikethrough that two or more tildes in one paragraph or item can cause stated for rendered Markdown) (#161)

* 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)
* 헤더와 괄호 소제목의 숫자 사용 최소화와 정성적 표현 우선 작성 규칙 추가 (핵심 메시지와 무관한 숫자 및 숫자 선언의 노이즈 판단, 지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 숫자 사용, 결과물 점검 항목의 기호 및 숫자 기준) (#157, #158)
* 물결표 금지 규칙을 물결표 사용 규칙으로 변경 (백슬래시 이스케이프 등을 통한 물결표의 문자 그대로 표시, 같은 문단이나 항목 안의 물결표 둘 이상에 따른 마크다운 취소선 표시 가능성, 작성 후 물결표의 표시 상태 및 마크다운, 그 밖의 마크업 언어, 코드 등의 문법 유지 여부 확인) (#159)
* 가운뎃점, 빗금, 연결 하이픈 규칙을 글쓰기 스킬 공통의 연결 기호 규칙으로 변경 (낱말을 나열하거나 연결하는 가운뎃점, 빗금, 하이픈 없는 낱말 및 문장 구성, 글의 종류와 무관한 공식 명칭 원문 표기의 유지, 보수적 판단에 따른 외부 공식 제출 문서의 관행 표기 사용, 공식 표기를 제외한 일상 글 및 소통 글의 연결 기호 미사용) (#160)
* 물결표 사용 규칙을 글의 표시 형식 기준으로 변경 (백슬래시 이스케이프 예시의 삭제, 마크다운 렌더링, 일반 텍스트, 문서 파일, 코드 등 글의 표시 형식에 맞는 표기 방법의 사용, 표시 형식별 물결표 처리 방식의 차이, 마크다운 렌더링에 한정한 물결표 둘 이상의 취소선 표시 가능성) (#161)

### pre-delivery-check
- Added a criterion for numbers in titles to the necessity check (numbers in a title that are not needed deleted and the title reworded in qualitative terms, and a number kept after a conservative judgment when rewording would change what the title refers to or weaken the key message) (#157)

* 필요성 점검에 제목의 수치 기준 추가 (필요 없는 수치의 삭제와 정성적 표현으로 수정, 지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 수치 유지) (#157)

### pref-architect
- Added a rule to the write-standard module that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)
- Changed the metadata version of the skill from 1.23 to 1.24, with the generator-version set to 1.24 for the write-standard module (#156)
- Added a rule to the write-standard module that keeps numbers in headers and parenthetical subtitles to a minimum and writes them in qualitative terms first (number announcements and numbers unrelated to the key message treated as noise, a number kept after a conservative judgment when removing it would change what the header refers to or weaken the key message, and only the symbols and numbers a header needs in the output check) (#157, #158)
- Changed the metadata version of the skill from 1.24 to 1.26, with the generator-version set to 1.26 for the write-standard module (#157, #158)
- Changed the tilde ban in the write-standard and code-standard modules to a rule for tilde use (a tilde written so that it displays as a literal character by a backslash escape and so on, the strikethrough that two or more tildes in one paragraph or item can cause in Markdown given as the reason, and a check after writing that every tilde displays literally and that the syntax of Markdown, other markup languages and code is intact) (#159)
- Changed the metadata version of the skill from 1.26 to 1.27, with the generator-version set to 1.27 for the write-standard and code-standard modules (#159)
- Changed the rule for middle dots, slashes and joining hyphens in the write-standard module to the rule for joining symbols shared across the writing skills (words and sentences built as if the middle dot, the slash and the joining hyphen that list or link words did not exist, official notation written as in the original of an official name in any kind of text, conventional notation used rarely and only in documents formally submitted outside the organization after a conservative judgment, and everyday and communicative text written without joining symbols except in official notation) (#160)
- Changed the metadata version of the skill from 1.27 to 1.28, with the generator-version set to 1.28 for the write-standard module (#160)
- Changed the tilde rule in the write-standard and code-standard modules to follow the display format of the text (the backslash escape example removed, a tilde written in the way that fits the display format such as rendered Markdown, plain text, a document file and code, the differing handling of the tilde across display formats given as the reason, and the strikethrough that two or more tildes in one paragraph or item can cause stated for rendered Markdown) (#161)

* write-standard 모듈에 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)
* 스킬의 metadata version을 1.23에서 1.24로 변경 (generator-version은 write-standard 모듈 1.24로 설정) (#156)
* write-standard 모듈에 헤더와 괄호 소제목의 숫자 사용 최소화와 정성적 표현 우선 작성 규칙 추가 (핵심 메시지와 무관한 숫자 및 숫자 선언의 노이즈 판단, 지칭 대상 변경 또는 핵심 메시지 약화 시 보수적 판단에 따른 숫자 사용, 결과물 점검 항목의 기호 및 숫자 기준) (#157, #158)
* 스킬의 metadata version을 1.24에서 1.26으로 변경 (generator-version은 write-standard 모듈 1.26으로 설정) (#157, #158)
* write-standard 및 code-standard 모듈의 물결표 금지 규칙을 물결표 사용 규칙으로 변경 (백슬래시 이스케이프 등을 통한 물결표의 문자 그대로 표시, 같은 문단이나 항목 안의 물결표 둘 이상에 따른 마크다운 취소선 표시 가능성, 작성 후 물결표의 표시 상태 및 마크다운, 그 밖의 마크업 언어, 코드 등의 문법 유지 여부 확인) (#159)
* 스킬의 metadata version을 1.26에서 1.27로 변경 (generator-version은 write-standard 및 code-standard 모듈 1.27로 설정) (#159)
* write-standard 모듈의 가운뎃점, 빗금, 연결 하이픈 규칙을 글쓰기 스킬 공통의 연결 기호 규칙으로 변경 (낱말을 나열하거나 연결하는 가운뎃점, 빗금, 하이픈 없는 낱말 및 문장 구성, 글의 종류와 무관한 공식 명칭 원문 표기의 유지, 보수적 판단에 따른 외부 공식 제출 문서의 관행 표기 사용, 공식 표기를 제외한 일상 글 및 소통 글의 연결 기호 미사용) (#160)
* 스킬의 metadata version을 1.27에서 1.28로 변경 (generator-version은 write-standard 모듈 1.28로 설정) (#160)
* write-standard 및 code-standard 모듈의 물결표 사용 규칙을 글의 표시 형식 기준으로 변경 (백슬래시 이스케이프 예시의 삭제, 마크다운 렌더링, 일반 텍스트, 문서 파일, 코드 등 글의 표시 형식에 맞는 표기 방법의 사용, 표시 형식별 물결표 처리 방식의 차이, 마크다운 렌더링에 한정한 물결표 둘 이상의 취소선 표시 가능성) (#161)

### rfp-strategy
- Added a rule that cites one representative source when several sources carry the same information (sources of the same information when a sentence is supported well enough whichever of them is cited, the most reliable source selected first, and among equally reliable sources the one that covers the widest range of the cited content) (#156)

* 같은 정보의 출처에 대표 출처 1개만 표기하는 규칙 추가 (어느 출처를 표기해도 문장의 근거가 충분한 경우의 같은 정보 판단, 신뢰도가 가장 높은 출처의 선정, 신뢰도가 같은 경우 인용 내용의 수록 범위가 가장 넓은 출처의 선정) (#156)

### skill-forge
- Changed the tilde ban to a rule for tilde use (a tilde written so that it displays as a literal character by a backslash escape and so on, the strikethrough that two or more tildes in one paragraph or item can cause in Markdown given as the reason, and a check after writing that every tilde displays literally and that the syntax of Markdown, other markup languages and code is intact) (#159)
- Changed the tilde rule to follow the display format of the text (the backslash escape example removed, a tilde written in the way that fits the display format such as rendered Markdown, plain text, a document file and code, the differing handling of the tilde across display formats given as the reason, and the strikethrough that two or more tildes in one paragraph or item can cause stated for rendered Markdown) (#161)

* 물결표 금지 규칙을 물결표 사용 규칙으로 변경 (백슬래시 이스케이프 등을 통한 물결표의 문자 그대로 표시, 같은 문단이나 항목 안의 물결표 둘 이상에 따른 마크다운 취소선 표시 가능성, 작성 후 물결표의 표시 상태 및 마크다운, 그 밖의 마크업 언어, 코드 등의 문법 유지 여부 확인) (#159)
* 물결표 사용 규칙을 글의 표시 형식 기준으로 변경 (백슬래시 이스케이프 예시의 삭제, 마크다운 렌더링, 일반 텍스트, 문서 파일, 코드 등 글의 표시 형식에 맞는 표기 방법의 사용, 표시 형식별 물결표 처리 방식의 차이, 마크다운 렌더링에 한정한 물결표 둘 이상의 취소선 표시 가능성) (#161)

### slop-proof
- Changed the rule for middle dots, slashes and joining hyphens to the rule for joining symbols shared across the writing skills (words and sentences built as if the middle dot, the slash and the joining hyphen that list or link words did not exist, official notation written as in the original of an official name in any kind of text, conventional notation used rarely and only in documents formally submitted outside the organization after a conservative judgment, and everyday and communicative text written without joining symbols except in official notation) (#160)

* 가운뎃점, 빗금, 연결 하이픈 규칙을 글쓰기 스킬 공통의 연결 기호 규칙으로 변경 (낱말을 나열하거나 연결하는 가운뎃점, 빗금, 하이픈 없는 낱말 및 문장 구성, 글의 종류와 무관한 공식 명칭 원문 표기의 유지, 보수적 판단에 따른 외부 공식 제출 문서의 관행 표기 사용, 공식 표기를 제외한 일상 글 및 소통 글의 연결 기호 미사용) (#160)

### source-check
- Changed approval mode to approve every source and every cited item (the choice between quantitative data approval and approval of every citation by whether the output can still be corrected is removed, requests such as "get my approval on the numbers before writing" run the same citation approval, and filter mode stays the default) (#156)
- Added representative source selection that cites one source when several sources carry the same information (sources of the same information when a sentence in the output is supported well enough whichever of them is cited, selection by filtering grade, original source and coverage of the cited content, selection without asking the user, only the selected sources in the approval request, and a matching item in the output check) (#156)

* 승인 모드의 승인 대상을 인용할 모든 출처와 인용 내용으로 변경 (수정 가능성에 따른 정량 데이터 승인과 모든 인용 승인의 선택 삭제, "숫자는 승인받고 써줘" 등의 요청에 같은 인용 승인 절차 적용, 필터 모드의 기본값 유지) (#156)
* 같은 정보의 출처에 대표 출처 1개만 표기하는 대표 출처 선정 절차 추가 (어느 출처를 표기해도 결과물 문장의 근거가 충분한 경우의 같은 정보 판단, 선별 등급과 원출처 여부 및 인용 내용의 수록 범위 순서의 선정, 사용자 질의 없는 선정, 승인 요청에 선정한 대표 출처만 제시, 결과물 점검의 대응 항목) (#156)

## 2026-12-11

### biz-code-style
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence) (#149, #151)
- Added rules on the register and example lists of prompts and instructions for models (formal written language that follows the spelling and grammar rules, the referent's name in place of placeholder nouns such as 것, 점 and 부분, and example lists that end with 등 in Korean or carry "such as" or "and so on" in English) (#153)
- Removed the meaning test and the keep exception from the adnominal clause (관형절) rule (conversion only when the meaning stays the same, keeping a clause that limits the modified noun, and the matching wording in the final check) (#155)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체) (#149, #151)
* 모델용 프롬프트와 지침의 문체 규칙 및 예시 목록 규칙 추가 (어문 규범에 부합하는 격식 있는 문어체 작성, 빈자리 명사를 지칭 대상의 명칭으로 표기, 예시 목록 끝에 '등' 추가, 영어판의 "such as" 및 "and so on" 표시) (#153)
* 관형절 최소화 규칙의 판별 조건 및 유지 예외 삭제 (의미 보존 여부에 따른 전환 판단, 수식 대상을 한정하는 관형절의 유지, 최종 점검의 대응 문구) (#155)

### biz-code-style-lite
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence) (#149, #151)
- Added rules on the register and example lists of prompts and instructions for models (formal written language that follows the spelling and grammar rules, the referent's name in place of placeholder nouns such as 것, 점 and 부분, and example lists that end with 등 in Korean or carry "such as" or "and so on" in English) (#153)
- Removed the meaning test and the keep exception from the adnominal clause (관형절) rule (conversion only when the meaning stays the same, keeping a clause that limits the modified noun, and the matching wording in the final check) (#155)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체) (#149, #151)
* 모델용 프롬프트와 지침의 문체 규칙 및 예시 목록 규칙 추가 (어문 규범에 부합하는 격식 있는 문어체 작성, 빈자리 명사를 지칭 대상의 명칭으로 표기, 예시 목록 끝에 '등' 추가, 영어판의 "such as" 및 "and so on" 표시) (#153)
* 관형절 최소화 규칙의 판별 조건 및 유지 예외 삭제 (의미 보존 여부에 따른 전환 판단, 수식 대상을 한정하는 관형절의 유지, 최종 점검의 대응 문구) (#155)

### digest
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence, and a matching rule on relative clauses in the English edition) (#149, #151)
- Removed the keep exception from the adnominal clause (관형절) rule (keeping a clause that limits the modified noun, and the matching relative clause exception in the English edition) (#155)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체, 영어판의 관계절 대응 규칙) (#149, #151)
* 관형절 최소화 규칙의 유지 예외 삭제 (수식 대상을 한정하는 관형절의 유지, 영어판의 관계절 유지 예외) (#155)

### environment-analysis
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence, and a matching rule on relative clauses in the English edition) (#149, #151)
- Added a rule that sets the industry as the Five Forces analysis target (scoping on the industry that the subject belongs to or supports even when the request names an individual, agency, company, business or similar entity, the subject's competitiveness and differentiation in the internal status module and the implications, and a matching check) (#152)
- Removed the meaning test and the keep exception from the adnominal clause (관형절) rule (conversion only when the meaning stays the same, keeping a clause that limits the modified noun, the matching relative clause exception in the English edition, and the matching wording in the final check) (#155)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체, 영어판의 관계절 대응 규칙) (#149, #151)
* 5-Forces 분석 대상을 산업으로 설정하는 규칙 추가 (개인, 기관, 기업, 사업 등을 지칭하는 요청에도 주체가 속하거나 지원하는 산업 기준의 범위 설정, 내부현황 모듈과 시사점에서 주체의 경쟁력과 차별성 서술, 대응 점검 항목) (#152)
* 관형절 최소화 규칙의 판별 조건 및 유지 예외 삭제 (의미 보존 여부에 따른 전환 판단, 수식 대상을 한정하는 관형절의 유지, 영어판의 관계절 유지 예외, 최종 점검의 대응 문구) (#155)

### environment-analysis-lite
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence, and a matching rule on relative clauses in the English edition) (#149, #151)
- Added a rule that sets the industry as the Five Forces analysis target (the industry that the subject belongs to or supports when the request names an individual, agency, company, business or similar entity, the subject's competitiveness and differentiation in the internal capability module and the implications, and a matching item in the final check) (#152)
- Removed the keep exception from the adnominal clause (관형절) rule (keeping a clause that limits the modified noun, and the matching relative clause exception in the English edition) (#155)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체, 영어판의 관계절 대응 규칙) (#149, #151)
* 5-Forces 분석 대상을 산업으로 설정하는 규칙 추가 (개인, 기관, 기업, 사업 등을 지칭하는 요청에서 해당 주체가 속하거나 지원하는 산업 분석, 내부역량 모듈과 시사점에서 분석 주체의 경쟁력과 차별성 서술, 최종 점검의 대응 항목) (#152)
* 관형절 최소화 규칙의 유지 예외 삭제 (수식 대상을 한정하는 관형절의 유지, 영어판의 관계절 유지 예외) (#155)

### five-forces
- Added a rule that sets the industry as the Five Forces analysis target (a proposal of the industry that the entity belongs to or supports when the request names an individual, agency, company, business or similar entity, a review of the entity's competitiveness and differentiation in later work such as internal capability analysis or strategy work, and a check that the analysis target and headings point to an industry or a market) (#152)

* 5-Forces 분석 대상을 산업으로 설정하는 규칙 추가 (개인, 기관, 기업, 사업 등에 대한 분석 요청 시 해당 주체가 속하거나 지원하는 산업 제안, 내부역량 분석과 전략 수립 등의 후속 단계에서 주체의 경쟁력과 차별성 검토, 분석 대상과 제목의 산업이나 시장 지칭 여부 점검) (#152)

### grand-viz-style
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence) (#149, #151)
- Removed the rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the skill restored to its state before #149 and #151) (#154)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체) (#149, #151)
* 한국어 명사형 종결 문장의 관형절 최소화 규칙 삭제 (#149 및 #151 이전 상태로 복원) (#154)

### logical-write
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence) (#149, #151)
- Added a rule that sets the industry that the organization belongs to or supports as the target when Five Forces is chosen in the micro environment stage (#152)
- Removed the meaning test and the keep exception from the adnominal clause (관형절) rule (conversion only when the meaning stays the same, keeping a clause that limits the modified noun, and the matching wording in the final check) (#155)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체) (#149, #151)
* 미시환경 단계의 5-Forces 선택 시 대상 조직이 속하거나 지원하는 산업을 분석 대상으로 설정하는 규칙 추가 (#152)
* 관형절 최소화 규칙의 판별 조건 및 유지 예외 삭제 (의미 보존 여부에 따른 전환 판단, 수식 대상을 한정하는 관형절의 유지, 최종 점검의 대응 문구) (#155)

### logical-write-lite
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence) (#149, #151)
- Removed the meaning test and the keep exception from the adnominal clause (관형절) rule (conversion only when the meaning stays the same, keeping a clause that limits the modified noun, and the matching wording in the final check) (#155)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체) (#149, #151)
* 관형절 최소화 규칙의 판별 조건 및 유지 예외 삭제 (의미 보존 여부에 따른 전환 판단, 수식 대상을 한정하는 관형절의 유지, 최종 점검의 대응 문구) (#155)

### network-analysis
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence, and a matching rule on relative clauses in the English edition) (#149, #151)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체, 영어판의 관계절 대응 규칙) (#149, #151)

### pre-delivery-check
- Added a check that keeps adnominal clauses (관형절) to a minimum in Korean itemized drafts (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence) (#149, #150, #151)
- Removed the keep exception from the adnominal clause (관형절) rule (keeping a clause that limits the modified noun) (#155)

* 한국어 개조식 원고의 관형절 최소화 점검 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체) (#149, #150, #151)
* 관형절 최소화 규칙의 유지 예외 삭제 (수식 대상을 한정하는 관형절의 유지) (#155)

### pref-architect
- Added a rule to the write-standard module that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence) (#149, #151)
- Changed the metadata version of the skill from 1.19 to 1.23, with the generator-version set to 1.23 for the write-standard module and 1.22 for the code-standard module (#149, #151, #153, #155)
- Added rules on the register and example lists of prompts and instructions to the code-standard module and to the writing principles for always-on instructions (formal written language that follows the spelling and grammar rules, the referent's name in place of placeholder nouns such as 것, 점 and 부분, and example lists that end with 등 in Korean or carry "such as" or "and so on" in English) (#153)
- Removed the keep exception from the adnominal clause (관형절) rule of the write-standard module (keeping a clause that limits the modified noun) (#155)

* write-standard 모듈에 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체) (#149, #151)
* 스킬의 metadata version을 1.19에서 1.23으로 변경 (generator-version은 write-standard 모듈 1.23 및 code-standard 모듈 1.22로 설정) (#149, #151, #153, #155)
* code-standard 모듈과 상시 지침 작성 원칙에 프롬프트와 지침의 문체 규칙 및 예시 목록 규칙 추가 (어문 규범에 부합하는 격식 있는 문어체 작성, 빈자리 명사를 지칭 대상의 명칭으로 표기, 예시 목록 끝에 '등' 추가, 영어판의 "such as" 및 "and so on" 표시) (#153)
* write-standard 모듈 관형절 최소화 규칙의 유지 예외 삭제 (수식 대상을 한정하는 관형절의 유지) (#155)

### project-plan
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence, and a matching rule on relative clauses in the English edition) (#149, #151)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체, 영어판의 관계절 대응 규칙) (#149, #151)

### rfp-strategy
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence, and a matching rule on relative clauses in the English edition) (#149, #151)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체, 영어판의 관계절 대응 규칙) (#149, #151)

### skill-forge
- Added rules on the register and example lists of skill and agent instructions (formal written language that follows the spelling and grammar rules, the referent's name in place of placeholder nouns such as 것, 점 and 부분, and example lists that end with 등 in Korean or carry "such as" or "and so on" in English) (#153)

* 스킬과 에이전트 지침의 문체 규칙 및 예시 목록 규칙 추가 (어문 규범에 부합하는 격식 있는 문어체 작성, 빈자리 명사를 지칭 대상의 명칭으로 표기, 예시 목록 끝에 '등' 추가, 영어판의 "such as" 및 "and so on" 표시) (#153)

### slop-proof
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence) (#149, #151)
- Removed the meaning test and the keep exception from the adnominal clause (관형절) rule (conversion only when the meaning stays the same, keeping a clause that limits the modified noun, and the matching wording in the final check) (#155)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체) (#149, #151)
* 관형절 최소화 규칙의 판별 조건 및 유지 예외 삭제 (의미 보존 여부에 따른 전환 판단, 수식 대상을 한정하는 관형절의 유지, 최종 점검의 대응 문구) (#155)

### strategy-builder
- Added a rule that keeps adnominal clauses (관형절) to a minimum in Korean noun-ending text (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles, another expression for a form that does not restore to a natural sentence, and a matching rule on relative clauses in the English edition) (#149, #151)
- Added a rule that sets the industry as the target when Five Forces is selected for the micro environment (the industry that the subject belongs to or supports, the subject's own competitiveness and differentiation in Step 3 internal status, and the industry name in the micro environment headings) (#152)

* 한국어 명사형 종결 문장의 관형절 최소화 규칙 추가 (명사절이나 서술성 명사구로 전환, 제목의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체, 영어판의 관계절 대응 규칙) (#149, #151)
* 미시환경의 5-Forces 선택 시 분석 대상을 산업으로 설정하는 규칙 추가 (주체가 속하거나 지원하는 산업 분석, 3단계 내부현황에서 주체의 경쟁력과 차별성 서술, 미시환경 제목에 산업 명칭 표기) (#152)

### tidy-grammar
- Added a criterion that keeps adnominal clauses (관형절) to a minimum in Korean itemized items, applied in correction mode as well (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles and item names, another expression for a form that does not restore to a natural sentence) (#149, #151)
- Removed the alternative revision in the ending restoration test that kept the adnominal clause (목적을 달성할 필요가 있음) (#149)
- Removed the meaning test and the keep exception from the adnominal clause (관형절) rule (conversion only when the meaning stays the same, keeping a clause that limits the modified noun) (#155)

* 한국어 개조식 항목의 관형절 최소화 기준 추가 (명사절이나 서술성 명사구로 전환, 제목과 항목 이름의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체, 교정 모드에도 적용) (#149, #151)
* 종결 복원 테스트의 관형절 유지 대안 수정안 삭제 (목적을 달성할 필요가 있음) (#149)
* 관형절 최소화 규칙의 판별 조건 및 유지 예외 삭제 (의미 보존 여부에 따른 전환 판단, 수식 대상을 한정하는 관형절의 유지) (#155)

### tidy-grammar-lite
- Added a criterion that keeps adnominal clauses (관형절) to a minimum in Korean itemized items, applied in correction mode as well (the same content written as a nominal clause or a predicate noun phrase, no modifier with an adnominal ending in titles and item names, another expression for a form that does not restore to a natural sentence) (#149, #151)
- Removed the alternative revision in the ending restoration test that kept the adnominal clause (목적을 달성할 필요가 있음) (#149)
- Removed the meaning test and the keep exception from the adnominal clause (관형절) rule (conversion only when the meaning stays the same, keeping a clause that limits the modified noun) (#155)

* 한국어 개조식 항목의 관형절 최소화 기준 추가 (명사절이나 서술성 명사구로 전환, 제목과 항목 이름의 관형사형 어미 수식어 미사용, 자연스러운 복원이 어려운 형태의 표현 대체, 교정 모드에도 적용) (#149, #151)
* 종결 복원 테스트의 관형절 유지 대안 수정안 삭제 (목적을 달성할 필요가 있음) (#149)
* 관형절 최소화 규칙의 판별 조건 및 유지 예외 삭제 (의미 보존 여부에 따른 전환 판단, 수식 대상을 한정하는 관형절의 유지) (#155)

## 2026-12-09

### biz-code-style
- Changed the completion check rule for prompts, instructions, code, and other outputs that hand work to LLMs and agents to a criterion that holds in any execution environment (completion criteria that a third party can check from the work's results alone) (#144)
- Added a rule that adjacent sentences start with different words and end with different words (overlapping content merged into one sentence, a common element stated once in the parent item or in one sentence) (#145)
- Changed the completion check rule for prompts, instructions, code, and other outputs that hand work to LLMs and agents to a rule that allows for variance in how models follow instructions (high-compliance instructions and the verification steps the work needs) (#147)

* 프롬프트, 지침, 코드 등 LLM 및 에이전트에 작업을 맡기는 산출물의 완료 여부 확인 규칙을 실행 환경과 무관한 기준으로 변경 (제3자가 작업 결과만으로 확인할 수 있는 완료 기준 제시) (#144)
* 인접한 문장을 서로 다른 단어로 시작하고 종결하는 문장 작성 규칙 추가 (겹치는 내용은 한 문장으로 병합, 공통 요소는 상위 항목이나 한 문장에 한 번만 배치) (#145)
* 프롬프트, 지침, 코드 등 LLM 및 에이전트에 작업을 맡기는 산출물의 완료 여부 확인 규칙을 지시 이행 편차를 고려한 작성 규칙으로 변경 (이행률이 높은 지시문 및 필요한 검증 단계 작성) (#147)

### biz-code-style-lite
- Changed the completion check rule for prompts, instructions, code, and other outputs that hand work to LLMs and agents to a criterion that holds in any execution environment (completion criteria that a third party can check from the work's results alone) (#144)
- Added a rule that adjacent sentences start with different words and end with different words (overlapping content merged into one sentence, a common element stated once in the parent item or in one sentence) (#145)
- Changed the completion check rule for prompts, instructions, code, and other outputs that hand work to LLMs and agents to a rule that allows for variance in how models follow instructions (high-compliance instructions and the verification steps the work needs) (#147)

* 프롬프트, 지침, 코드 등 LLM 및 에이전트에 작업을 맡기는 산출물의 완료 여부 확인 규칙을 실행 환경과 무관한 기준으로 변경 (제3자가 작업 결과만으로 확인할 수 있는 완료 기준 제시) (#144)
* 인접한 문장을 서로 다른 단어로 시작하고 종결하는 문장 작성 규칙 추가 (겹치는 내용은 한 문장으로 병합, 공통 요소는 상위 항목이나 한 문장에 한 번만 배치) (#145)
* 프롬프트, 지침, 코드 등 LLM 및 에이전트에 작업을 맡기는 산출물의 완료 여부 확인 규칙을 지시 이행 편차를 고려한 작성 규칙으로 변경 (이행률이 높은 지시문 및 필요한 검증 단계 작성) (#147)

### clear-comm
- Added a rule that sentences in a row start with different words (overlapping content merged into one sentence, a common element stated once in one sentence) (#145)
- Added a rule that writing and revising start after a review of the surrounding context (the conversation with the user, earlier messages exchanged with the reader, and the whole target text reviewed, the context around the place being worked on understood) (#146)

* 이어진 문장을 서로 다른 단어로 시작하는 문장 작성 규칙 추가 (겹치는 내용은 한 문장으로 병합, 공통 요소는 한 문장에 한 번만 배치) (#145)
* 작성 및 수정 전의 앞뒤 문맥 파악 규칙 추가 (사용자와의 대화 경과, 상대와 주고받은 이전 글, 대상 글 전체의 확인 및 작업 위치의 앞뒤 문맥 파악) (#146)

### logical-write
- Added a rule that adjacent sentences start with different words and end with different words (overlapping content merged into one sentence, a common element stated once in the parent item or in one sentence) (#145)
- Added a rule that writing, revising, and diagnosing start after a review of the surrounding context (the conversation so far and the whole target text reviewed, the context around the place being worked on understood) (#146)
- Changed the English sentence-mode names to simple-sentence mode and linking mode, shared with logical-write-lite (with "simple sentences" as the English request phrase for 단문으로) (#148)

* 인접한 문장을 서로 다른 단어로 시작하고 종결하는 문장 작성 규칙 추가 (겹치는 내용은 한 문장으로 병합, 공통 요소는 상위 항목이나 한 문장에 한 번만 배치) (#145)
* 작성, 교정, 진단 전의 앞뒤 문맥 파악 규칙 추가 (대화 경과 및 대상 글 전체의 확인, 작업 위치의 앞뒤 문맥 파악) (#146)
* 영어판의 문장 모드 명칭을 logical-write-lite와 같은 simple-sentence mode 및 linking mode로 변경 ("단문으로" 요청의 영어 표현은 "simple sentences") (#148)

### logical-write-lite
- Added a rule that adjacent sentences start with different words and end with different words (overlapping content merged into one sentence, a common element stated once in the parent item or in one sentence) (#145)
- Added a rule that writing, revising, and diagnosing start after a review of the surrounding context (the conversation so far and the whole target text reviewed, the context around the place being worked on understood) (#146)
- Changed the sentence-mode names to 단문 모드 and 연결 모드, shared with logical-write (simple-sentence mode and linking mode in the English edition, with "simple sentences" as the English request phrase for 단문으로) (#148)
- Changed the name of the write, revise, and diagnose split to 작업 모드, shared with logical-write (Task modes in the English edition) (#148)

* 인접한 문장을 서로 다른 단어로 시작하고 종결하는 문장 작성 규칙 추가 (겹치는 내용은 한 문장으로 병합, 공통 요소는 상위 항목이나 한 문장에 한 번만 배치) (#145)
* 작성, 교정, 진단 전의 앞뒤 문맥 파악 규칙 추가 (대화 경과 및 대상 글 전체의 확인, 작업 위치의 앞뒤 문맥 파악) (#146)
* 문장 모드 명칭을 logical-write와 같은 단문 모드 및 연결 모드로 변경 (영어판은 simple-sentence mode 및 linking mode, "단문으로" 요청의 영어 표현은 "simple sentences") (#148)
* 작성, 교정, 진단 구분의 명칭을 logical-write와 같은 작업 모드로 변경 (영어판은 Task modes) (#148)

### pre-delivery-check
- Added a rhythm item to the reader acceptance check that revises adjacent sentences to start with different words and end with different words (overlapping content merged into one sentence, a common element stated once in the parent item or in one sentence, the original meaning and terms kept) (#145)
- Added a rule to the working conditions that writing, checking, and revising start after a review of the surrounding context (the conversation so far and the whole draft reviewed, the context around the place being worked on understood) (#146)

* 독자 수용성 점검에 인접한 문장의 첫 단어 및 종결 반복을 수정하는 리듬 항목 추가 (겹치는 내용은 한 문장으로 병합, 공통 요소는 상위 항목이나 한 문장에 한 번만 배치, 원래의 뜻 및 용어 유지) (#145)
* 작업 조건 파악에 작성, 점검, 수정 전의 앞뒤 문맥 파악 규칙 추가 (대화 경과 및 원고 전체의 확인, 작업 위치의 앞뒤 문맥 파악) (#146)

### pref-architect
- Changed the completion check rule in the code-standard module for prompts, instructions, code, and other outputs that hand work to LLMs and agents to a criterion that holds in any execution environment (completion criteria that a third party can check from the work's results alone) (#144)
- Changed the metadata version of the skill from 1.15 to 1.16, with the generator-version of the write-standard and code-standard modules set to 1.16 (#144)
- Added a rule to the write-standard module that adjacent sentences start with different words and end with different words (overlapping content merged into one sentence, a common element stated once in the parent item or in one sentence) (#145)
- Changed the metadata version of the skill from 1.16 to 1.17, with the generator-version of the write-standard and code-standard modules set to 1.17 (#145)
- Added a rule to the write-standard module that writing and revising text start after a review of the surrounding context (the conversation so far and the whole target text reviewed, the context around the place being worked on understood) (#146)
- Added a rule to the code-standard module that writing and changing code start after a review of the surrounding code (the conversation so far and all related code reviewed, the code around the place being worked on understood) (#146)
- Changed the metadata version of the skill from 1.17 to 1.18, with the generator-version of the write-standard and code-standard modules set to 1.18 (#146)
- Changed the completion check rule in the code-standard module for prompts, instructions, code, and other outputs that hand work to LLMs and agents to a rule that allows for variance in how models follow instructions (high-compliance instructions and the verification steps the work needs) (#147)
- Changed the metadata version of the skill from 1.18 to 1.19, with the generator-version of the code-standard module set to 1.19 (#147)

* code-standard 모듈의 프롬프트, 지침, 코드 등 LLM 및 에이전트에 작업을 맡기는 산출물의 완료 여부 확인 규칙을 실행 환경과 무관한 기준으로 변경 (제3자가 작업 결과만으로 확인할 수 있는 완료 기준 제시) (#144)
* 스킬의 metadata version을 1.15에서 1.16으로 변경 (write-standard와 code-standard 모듈의 generator-version은 1.16으로 일치) (#144)
* write-standard 모듈에 인접한 문장을 서로 다른 단어로 시작하고 종결하는 문장 작성 규칙 추가 (겹치는 내용은 한 문장으로 병합, 공통 요소는 상위 항목이나 한 문장에 한 번만 배치) (#145)
* 스킬의 metadata version을 1.16에서 1.17로 변경 (write-standard와 code-standard 모듈의 generator-version은 1.17로 일치) (#145)
* write-standard 모듈에 글의 작성 및 수정 전의 앞뒤 문맥 파악 규칙 추가 (대화 경과 및 대상 글 전체의 확인, 작업 위치의 앞뒤 문맥 파악) (#146)
* code-standard 모듈에 코드의 작성 및 수정 전의 앞뒤 코드 파악 규칙 추가 (대화 경과 및 관련 코드 전체의 확인, 작업 위치의 앞뒤 코드 파악) (#146)
* 스킬의 metadata version을 1.17에서 1.18로 변경 (write-standard와 code-standard 모듈의 generator-version은 1.18로 일치) (#146)
* code-standard 모듈의 프롬프트, 지침, 코드 등 LLM 및 에이전트에 작업을 맡기는 산출물의 완료 여부 확인 규칙을 지시 이행 편차를 고려한 작성 규칙으로 변경 (이행률이 높은 지시문 및 필요한 검증 단계 작성) (#147)
* 스킬의 metadata version을 1.18에서 1.19로 변경 (code-standard 모듈의 generator-version은 1.19로 일치) (#147)

### skill-forge
- Changed the multi-step check item in body writing to a criterion that holds in any execution environment (pass criteria that a third party can check from each step's results alone) (#144)
- Changed the multi-step check item in body writing to a rule that allows for variance in how models follow instructions (high-compliance instructions and the verification steps the work needs) (#147)

* 본문 작성의 여러 단계 작업 점검 항목을 실행 환경과 무관한 기준으로 변경 (제3자가 단계 결과만으로 확인할 수 있는 통과 기준 제시) (#144)
* 본문 작성의 여러 단계 작업 점검 항목을 지시 이행 편차를 고려한 작성 규칙으로 변경 (이행률이 높은 지시문 및 필요한 검증 단계 작성) (#147)

### slop-proof
- Added the repeated first or last word pattern to structural monotony (adjacent sentences that start with the same word or end with the same word, corrected by merging overlapping content into one sentence and stating a common element once) (#145)

* 구조적 단조성에 첫 단어 및 마지막 단어 반복 패턴 추가 (같은 단어로 시작하거나 종결하는 인접한 문장, 겹치는 내용의 병합 및 공통 요소의 1회 배치로 교정) (#145)

## 2026-12-08

### biz-code-style
- Added a rule that replaces defensive expressions (rebutting an imagined objection set up as a straw man, conceding only half of a claim, offering an unrequested remedy, lowering commitment with passive wording, reluctantly following outside conditions such as requirements and constraints, and so on) and self-deprecating expressions (exposing an unrequested weakness, lowering the claim through modesty) with positive phrasing that states the claim, the evidence, and the scope in which the claim holds (#141, #143)
- Added a rule that prompts, instructions, code, and other outputs that hand work to LLMs and agents include a completion check (on evidence apart from the model's own report, with user confirmation and similar checks where code cannot run) (#142)
- Added a rule that prompts and instructions handed to LLMs and agents are written so that the model can follow them without omission (one action per instruction, completion criteria that can be checked, each instruction placed in the step where it applies, and so on) (#143)

* 방어적 표현(허수아비로 제시한 가상의 반론 반박, 주장의 절반 인정, 요청받지 않은 보완 방안, 실행 의지를 낮추는 소극적 서술, 외부 조건에 마지못해 따르는 서술 등) 및 자기비하적 표현(요청받지 않은 약점 노출, 겸양에 따른 주장의 가치 저하)의 긍정형 표현 대체 규칙 추가 (#141, #143)
* 프롬프트, 지침, 코드 등 LLM 및 에이전트에 작업을 맡기는 산출물의 완료 여부 확인 규칙 추가 (모델의 보고와 별개인 증거로 확인, 코드 실행이 불가한 환경은 사용자 확인 등으로 대체) (#142)
* 누락 없는 이행을 위한 LLM 및 에이전트용 지시문 작성 규칙 추가 (지시 하나에 행동 하나 배정, 확인 가능한 완료 기준 제시, 지시가 적용되는 단계 안에 지시 배치 등) (#143)

### biz-code-style-lite
- Added a rule that replaces defensive expressions (rebutting an imagined objection set up as a straw man, conceding only half of a claim, offering an unrequested remedy, lowering commitment with passive wording, reluctantly following outside conditions such as requirements and constraints, and so on) and self-deprecating expressions (exposing an unrequested weakness, lowering the claim through modesty) with positive phrasing that states the claim, the evidence, and the scope in which the claim holds (#141, #143)
- Added a rule that prompts, instructions, code, and other outputs that hand work to LLMs and agents include a completion check (on evidence apart from the model's own report, with user confirmation and similar checks where code cannot run) (#142)
- Added a rule that prompts and instructions handed to LLMs and agents are written so that the model can follow them without omission (one action per instruction, completion criteria that can be checked, each instruction placed in the step where it applies, and so on) (#143)

* 방어적 표현(허수아비로 제시한 가상의 반론 반박, 주장의 절반 인정, 요청받지 않은 보완 방안, 실행 의지를 낮추는 소극적 서술, 외부 조건에 마지못해 따르는 서술 등) 및 자기비하적 표현(요청받지 않은 약점 노출, 겸양에 따른 주장의 가치 저하)의 긍정형 표현 대체 규칙 추가 (#141, #143)
* 프롬프트, 지침, 코드 등 LLM 및 에이전트에 작업을 맡기는 산출물의 완료 여부 확인 규칙 추가 (모델의 보고와 별개인 증거로 확인, 코드 실행이 불가한 환경은 사용자 확인 등으로 대체) (#142)
* 누락 없는 이행을 위한 LLM 및 에이전트용 지시문 작성 규칙 추가 (지시 하나에 행동 하나 배정, 확인 가능한 완료 기준 제시, 지시가 적용되는 단계 안에 지시 배치 등) (#143)

### clear-comm
- Added defensive wording to the expressions to avoid (rebutting an objection the reader never raised, conceding only half, adding a weakness or a remedy the reader did not ask about, lowering commitment with passive wording, reluctantly following outside conditions such as requirements and constraints, and so on), which is replaced with positive sentences that state the claim, the evidence, and the scope in which the claim holds (#141, #143)

* 지양할 표현에 방어 표현(상대가 제기하지 않은 반론 반박, 절반 인정, 상대가 묻지 않은 약점이나 보완 방안의 추가, 실행 의지를 낮추는 소극적 문장, 외부 조건에 마지못해 따르는 문장 등) 추가 (주장, 근거, 성립 범위를 서술하는 긍정형 문장으로 대체) (#141, #143)

### logical-write
- Added a rule that replaces defensive expressions (rebutting an imagined objection set up as a straw man, conceding only half of a claim, offering an unrequested remedy, lowering commitment with passive wording, reluctantly following outside conditions such as requirements and constraints, and so on) and self-deprecating expressions (exposing an unrequested weakness, lowering the claim through modesty) with positive phrasing that states the claim, the evidence, and the scope in which the claim holds (#141, #143)

* 방어적 표현(허수아비로 제시한 가상의 반론 반박, 주장의 절반 인정, 요청받지 않은 보완 방안, 실행 의지를 낮추는 소극적 서술, 외부 조건에 마지못해 따르는 서술 등) 및 자기비하적 표현(요청받지 않은 약점 노출, 겸양에 따른 주장의 가치 저하)의 긍정형 표현 대체 규칙 추가 (#141, #143)

### logical-write-lite
- Added a rule that replaces defensive expressions (rebutting an imagined objection set up as a straw man, conceding only half of a claim, offering an unrequested remedy, lowering commitment with passive wording, reluctantly following outside conditions such as requirements and constraints, and so on) and self-deprecating expressions (exposing an unrequested weakness, lowering the claim through modesty) with positive phrasing that states the claim, the evidence, and the scope in which the claim holds (#141, #143)

* 방어적 표현(허수아비로 제시한 가상의 반론 반박, 주장의 절반 인정, 요청받지 않은 보완 방안, 실행 의지를 낮추는 소극적 서술, 외부 조건에 마지못해 따르는 서술 등) 및 자기비하적 표현(요청받지 않은 약점 노출, 겸양에 따른 주장의 가치 저하)의 긍정형 표현 대체 규칙 추가 (#141, #143)

### pre-delivery-check
- Added a reader acceptance check that replaces defensive expressions (rebutting an imagined objection set up as a straw man, conceding only half of a claim, offering an unrequested remedy, lowering commitment with passive wording, reluctantly following outside conditions such as requirements and constraints, and so on) and self-deprecating expressions (exposing an unrequested weakness, lowering the claim through modesty) with positive phrasing that states the claim, the evidence, and the scope in which the claim holds (#141, #143)

* 독자 수용성 점검에 방어적 표현(허수아비로 제시한 가상의 반론 반박, 주장의 절반 인정, 요청받지 않은 보완 방안, 실행 의지를 낮추는 소극적 서술, 외부 조건에 마지못해 따르는 서술 등) 및 자기비하적 표현(요청받지 않은 약점 노출, 겸양에 따른 주장의 가치 저하)의 긍정형 표현 대체 기준 추가 (#141, #143)

### pref-architect
- Added a rule that replaces defensive expressions (rebutting an imagined objection set up as a straw man, conceding only half of a claim, offering an unrequested remedy, lowering commitment with passive wording, reluctantly following outside conditions such as requirements and constraints, and so on) and self-deprecating expressions (exposing an unrequested weakness, lowering the claim through modesty) with positive phrasing that states the claim, the evidence, and the scope in which the claim holds (#141, #143)
- Added a rule to the code-standard module that prompts, instructions, code, and other outputs that hand work to LLMs and agents include a completion check (on evidence apart from the model's own report, with user confirmation and similar checks where code cannot run) (#142)
- Changed the metadata version of the skill from 1.13 to 1.15, with the generator-version of the write-standard and code-standard modules set to 1.15 (#142, #143)
- Added a rule to the code-standard module that prompts and instructions handed to LLMs and agents are written so that the model can follow them without omission (one action per instruction, completion criteria that can be checked, each instruction placed in the step where it applies, and so on) (#143)

* 방어적 표현(허수아비로 제시한 가상의 반론 반박, 주장의 절반 인정, 요청받지 않은 보완 방안, 실행 의지를 낮추는 소극적 서술, 외부 조건에 마지못해 따르는 서술 등) 및 자기비하적 표현(요청받지 않은 약점 노출, 겸양에 따른 주장의 가치 저하)의 긍정형 표현 대체 규칙 추가 (#141, #143)
* code-standard 모듈에 프롬프트, 지침, 코드 등 LLM 및 에이전트에 작업을 맡기는 산출물의 완료 여부 확인 규칙 추가 (모델의 보고와 별개인 증거로 확인, 코드 실행이 불가한 환경은 사용자 확인 등으로 대체) (#142)
* 스킬의 metadata version을 1.13에서 1.15로 변경 (write-standard와 code-standard 모듈의 generator-version은 1.15로 일치) (#142, #143)
* code-standard 모듈에 누락 없는 이행을 위한 LLM 및 에이전트용 지시문 작성 규칙 추가 (지시 하나에 행동 하나 배정, 확인 가능한 완료 기준 제시, 지시가 적용되는 단계 안에 지시 배치 등) (#143)

### skill-forge
- Changed the multi-step check item in body writing so that each step passes on evidence apart from the model's own report (files, code run results, and so on by default, with user confirmation and similar checks where code cannot run) (#142)
- Added to the multi-step check item in body writing a guideline that keeps instructions easy to follow without omission (one action per instruction, each instruction placed in the step where it applies, and so on) (#143)

* 본문 작성의 여러 단계 작업 점검 항목을 모델의 보고와 별개인 증거 기준으로 변경 (기본 증거로 파일과 코드 실행 결과 등 사용, 코드 실행이 불가한 환경은 사용자 확인 등으로 대체) (#142)
* 본문 작성의 여러 단계 작업 점검 항목에 누락 없는 이행을 위한 지시문 작성 기준 추가 (지시 하나에 행동 하나 배정, 지시가 적용되는 단계 안에 지시 배치 등) (#143)

### slop-proof
- Added a stock phrase entry that replaces defensive and self-deprecating phrases (rebutting an imagined objection set up as a straw man, offering an unrequested remedy, lowering commitment with passive wording, reluctantly following outside conditions such as requirements and constraints, exposing an unrequested weakness of the subject, and so on) with positive phrasing that states the claim, the evidence, and the scope in which the claim holds (#141, #143)

* 상투 어구에 방어 및 자기비하 표현(허수아비로 제시한 가상의 반론 반박, 요청받지 않은 보완 방안, 실행 의지를 낮추는 소극적 서술, 외부 조건에 마지못해 따르는 서술, 서술 대상의 약점 노출 등)의 긍정형 표현 대체 항목 추가 (#141, #143)

### source-check
- Changed the default behavior to filter mode, which applies the base rules and source quality filtering without asking the user anything (approval mode runs only when the user asks for an approval procedure, with quantitative data approval and approval of every citation as its approval scopes) (#141)
- Removed the check level numbers, the level notice, and the level adjustment steps (#141)

* 기본 동작 변경 (사용자 질의 없이 기본 규칙 및 출처 품질 선별을 적용하는 필터 모드의 기본값 지정, 사용자가 승인 절차를 요청한 경우의 승인 모드 작동, 승인 범위의 정량 데이터 승인 및 모든 인용 승인 구분) (#141)
* 확인 레벨 번호, 레벨 알림, 레벨 조정 절차 삭제 (#141)

## 2026-12-07

### biz-code-style
- Added a provision citation rule for domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a provision whose original text cannot be obtained is not written) (#139)
- Added a rule that replaces a verb-form colloquialism, an action stated with a native verb in place of a predicative noun, with the predicative noun of the same meaning, and added 넓히다 (확대) and 줄이다 (축소, 절감) to the colloquial word list (#140)
- Changed the authority substitution check to cover any sentence that presents a source as the ground for a conclusion (the conclusion states the evidence the source presents, and the source is marked in the text's own citation style) (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 인용 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항의 미기재) (#139)
* 동사형 구어(서술성 명사 대신 고유어 동사로 행위를 서술한 표현)의 서술성 명사 대체 규칙 추가 (구어 어휘 목록의 넓히다와 줄이다 포함) (#140)
* 권위 대체 논증의 판정 범위 변경 (출처를 결론의 근거로 내세운 서술의 결함 판정, 출처가 제시한 근거의 서술, 글의 방식에 따른 출처 표기) (#140)

### biz-code-style-lite
- Added a provision citation rule for domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a provision whose original text cannot be obtained is not written) (#139)
- Added a rule that replaces a verb-form colloquialism, an action stated with a native verb in place of a predicative noun, with the predicative noun of the same meaning, and added 넓히다 (확대) and 줄이다 (축소, 절감) to the colloquial word list (#140)
- Added a fix to the authority substitution rule (the conclusion states the evidence the source presents, and the source is marked in the text's own citation style) (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 인용 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항의 미기재) (#139)
* 동사형 구어(서술성 명사 대신 고유어 동사로 행위를 서술한 표현)의 서술성 명사 대체 규칙 추가 (구어 어휘 목록의 넓히다와 줄이다 포함) (#140)
* 권위 대체 논증 규칙의 처리 방법 추가 (출처가 제시한 근거의 서술, 글의 방식에 따른 출처 표기) (#140)

### clear-comm
- Added a provision citation rule for domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a provision whose original text cannot be obtained is not written) (#139)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 인용 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항의 미기재) (#139)

### digest
- Added a rule for provisions carried over from the source document, covering domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name, the provision number, and key terms are kept as the source document writes them and confirmed by string matching in code) (#139)
- Added a rule that replaces colloquial verbs with formal words of the same meaning (the Korean edition covers verb-form colloquialisms such as 씀 and 줄이다 and double-consonant colloquialisms such as 뽑다 and 짝, and the English edition covers phrasal verbs that have a formal one-word equivalent, such as reduce in place of cut down) (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 표기 규칙 추가 (원문에 수록된 규범 명칭, 조항 번호, 핵심어의 표기 유지, 코드 기반 문자열 대조) (#139)
* 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝)의 격식 어휘 대체 규칙 추가 (영어판은 격식 단일 동사가 있는 구동사의 대체) (#140)

### environment-analysis
- Added a recording rule for facts that cite provisions of domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a fact that rests only on a provision whose original text cannot be obtained is not recorded) (#139)
- Added a rule that replaces colloquial verbs with formal words of the same meaning (the Korean edition covers verb-form colloquialisms such as 씀 and 줄이다 and double-consonant colloquialisms such as 뽑다 and 짝, and the English edition covers phrasal verbs that have a formal one-word equivalent, such as reduce in place of cut down) (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항을 인용하는 팩트의 기록 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항에만 의존하는 팩트의 미기록) (#139)
* 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝)의 격식 어휘 대체 규칙 추가 (영어판은 격식 단일 동사가 있는 구동사의 대체) (#140)

### environment-analysis-lite
- Added a recording rule for facts that cite provisions of domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a fact that rests only on a provision whose original text cannot be obtained is not recorded) (#139)
- Added a rule that replaces colloquial verbs with formal words of the same meaning (the Korean edition covers verb-form colloquialisms such as 씀 and 줄이다 and double-consonant colloquialisms such as 뽑다 and 짝, and the English edition covers phrasal verbs that have a formal one-word equivalent, such as reduce in place of cut down) (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항을 인용하는 팩트의 기록 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항에만 의존하는 팩트의 미기록) (#139)
* 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝)의 격식 어휘 대체 규칙 추가 (영어판은 격식 단일 동사가 있는 구동사의 대체) (#140)

### logical-write
- Added a provision citation rule for domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a provision whose original text cannot be obtained is not written) (#139)
- Added a rule that replaces a verb-form colloquialism, an action stated with a native verb in place of a predicative noun, with the predicative noun of the same meaning, and added 넓히다 (확대) and 줄이다 (축소, 절감) to the colloquial word list (#140)
- Changed the authority substitution check to cover any sentence that presents a source as the ground for a conclusion (the conclusion states the evidence the source presents, and the source is marked in the text's own citation style) (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 인용 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항의 미기재) (#139)
* 동사형 구어(서술성 명사 대신 고유어 동사로 행위를 서술한 표현)의 서술성 명사 대체 규칙 추가 (구어 어휘 목록의 넓히다와 줄이다 포함) (#140)
* 권위 대체 논증의 판정 범위 변경 (출처를 결론의 근거로 내세운 서술의 결함 판정, 출처가 제시한 근거의 서술, 글의 방식에 따른 출처 표기) (#140)

### logical-write-lite
- Added a provision citation rule for domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a provision whose original text cannot be obtained is not written) (#139)
- Added a rule that replaces a verb-form colloquialism, an action stated with a native verb in place of a predicative noun, with the predicative noun of the same meaning, and added 넓히다 (확대) and 줄이다 (축소, 절감) to the colloquial word list (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 인용 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항의 미기재) (#139)
* 동사형 구어(서술성 명사 대신 고유어 동사로 행위를 서술한 표현)의 서술성 명사 대체 규칙 추가 (구어 어휘 목록의 넓히다와 줄이다 포함) (#140)

### network-analysis
- Added a rule that replaces colloquial verbs with formal words of the same meaning (the Korean edition covers verb-form colloquialisms such as 씀 and 줄이다 and double-consonant colloquialisms such as 뽑다 and 짝, and the English edition covers phrasal verbs that have a formal one-word equivalent, such as reduce in place of cut down) (#140)

* 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝)의 격식 어휘 대체 규칙 추가 (영어판은 격식 단일 동사가 있는 구동사의 대체) (#140)

### no-jargon
- Added a rule that replaces colloquial verbs with formal words of the same meaning (the Korean edition covers verb-form colloquialisms such as 씀 and 줄이다 and double-consonant colloquialisms such as 뽑다 and 짝, and the English edition covers phrasal verbs that have a formal one-word equivalent, such as reduce in place of cut down) (#140)
- Added numbers or codes assigned within the text (task 2-1, S1-T2) and source names given without their content to the words that need explanation (the item name and the content the reader needs are stated in place) (#140)

* 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝)의 격식 어휘 대체 규칙 추가 (영어판은 격식 단일 동사가 있는 구동사의 대체) (#140)
* 글 안에서 부여한 번호나 코드(2-1 과제, S1-T2) 및 내용 없이 제시한 문헌명의 설명 필요 용어 분류 추가 (항목 이름 및 독자에게 필요한 내용의 서술) (#140)

### pre-delivery-check
- Added a comparison with the current original text to the fact check for statements that cite provisions of domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the original provision, and key terms are confirmed in the original text by string matching in code or one by one beside the original text where code cannot be run) (#139)
- Added verb-form colloquialisms (씀, 넓힘, 박음, 쑤심, 줄이다) and double-consonant colloquialisms (뽑다, 빼다, 짝) to the colloquial wording check (each is replaced with a predicative noun or a formal word of the same meaning, and tense and grammar endings such as 하였음 and 있음 are kept) (#140)
- Added a check for reference-dependent wording, in which a source name, number, code, abbreviation, summary phrase, or location replaces the content (the content the reader needs is stated in place, and numbers, codes, and sources written with a name or content are kept) (#140)

* 사실 확인에 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항을 인용한 서술의 현행 원문 대조 추가 (규범 명칭 및 조항 번호의 원문 대조, 핵심어의 코드 기반 문자열 대조, 코드 실행 도구가 없는 환경의 수동 대조) (#139)
* 구어체 점검 대상의 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝) 예시 추가 (같은 뜻의 서술성 명사 및 격식 어휘로의 대체, 하였음과 있음 등 시제 및 문법 표현의 유지) (#140)
* 문헌명, 번호, 코드, 약칭, 요약 문구, 위치 표현으로 내용을 대신한 참조 의존 서술의 점검 추가 (독자에게 필요한 내용의 서술, 이름이나 내용과 함께 표기한 번호, 코드, 출처의 유지) (#140)

### pref-architect
- Added a provision citation rule for domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a provision whose original text cannot be obtained is not written) (#139)
- Added a rule that replaces a verb-form colloquialism, an action stated with a native verb in place of a predicative noun, with the predicative noun of the same meaning, and added 넓히다 (확대) and 줄이다 (축소, 절감) to the colloquial word list (#140)
- Added a fix to the authority substitution rule (the conclusion states the evidence the source presents, and the source is marked in the text's own citation style) (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 인용 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항의 미기재) (#139)
* 동사형 구어(서술성 명사 대신 고유어 동사로 행위를 서술한 표현)의 서술성 명사 대체 규칙 추가 (구어 어휘 목록의 넓히다와 줄이다 포함) (#140)
* 권위 대체 논증 규칙의 처리 방법 추가 (출처가 제시한 근거의 서술, 글의 방식에 따른 출처 표기) (#140)

### project-plan
- Added a provision citation rule for domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a provision whose original text cannot be obtained is not written) (#139)
- Added a rule that replaces colloquial verbs with formal words of the same meaning (the Korean edition covers verb-form colloquialisms such as 씀 and 줄이다 and double-consonant colloquialisms such as 뽑다 and 짝, and the English edition covers phrasal verbs that have a formal one-word equivalent, such as reduce in place of cut down) (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 인용 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항의 미기재) (#139)
* 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝)의 격식 어휘 대체 규칙 추가 (영어판은 격식 단일 동사가 있는 구동사의 대체) (#140)

### rfp-strategy
- Added provisions of domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards to the law article citation rule (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a provision whose original text cannot be obtained is not written) (#139)
- Added a rule that replaces colloquial verbs with formal words of the same meaning (the Korean edition covers verb-form colloquialisms such as 씀 and 줄이다 and double-consonant colloquialisms such as 뽑다 and 짝, and the English edition covers phrasal verbs that have a formal one-word equivalent, such as reduce in place of cut down) (#140)

* 법령 조문 인용 규칙의 적용 대상에 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항의 미기재) (#139)
* 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝)의 격식 어휘 대체 규칙 추가 (영어판은 격식 단일 동사가 있는 구동사의 대체) (#140)

### slop-proof
- Added a rule that replaces a verb-form colloquialism, an action stated with a native verb in place of a predicative noun, with the predicative noun of the same meaning, and added 넓히다 (확대) and 줄이다 (축소, 절감) to the colloquial word list (#140)
- Added a check for reference-dependent wording, in which a source name, number, code, abbreviation, summary phrase, or location replaces the content (the content the reader needs is stated in place, and numbers, codes, and sources written with a name or content are kept) (#140)
- Changed the authority substitution check to cover any sentence that presents a source as the ground for a conclusion (the conclusion states the evidence the source presents, and the source is marked in the text's own citation style) (#140)

* 동사형 구어(서술성 명사 대신 고유어 동사로 행위를 서술한 표현)의 서술성 명사 대체 규칙 추가 (구어 어휘 목록의 넓히다와 줄이다 포함) (#140)
* 문헌명, 번호, 코드, 약칭, 요약 문구, 위치 표현으로 내용을 대신한 참조 의존 서술의 점검 추가 (독자에게 필요한 내용의 서술, 이름이나 내용과 함께 표기한 번호, 코드, 출처의 유지) (#140)
* 권위 대체 논증의 판정 범위 변경 (출처를 결론의 근거로 내세운 서술의 결함 판정, 출처가 제시한 근거의 서술, 글의 방식에 따른 출처 표기) (#140)

### source-check
- Added a provision citation procedure for domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the original text in force is obtained from submitted materials or an official publication, the rule name and the provision number are compared with the original provision, key terms are confirmed in the original text by string matching in code, the meaning of the citing sentence is compared with the provision, and a provision whose original text cannot be obtained is not written) (#139)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 인용 절차 추가 (제출 자료나 공식 게시본에서 시행 중인 원문 확보, 규범 명칭 및 조항 번호의 원문 대조, 핵심어의 코드 기반 문자열 대조, 인용 문장과 조항의 의미 대조, 원문을 확보하지 못한 조항의 미기재) (#139)

### strategy-builder
- Added a provision citation rule for domestic or foreign rules that set compliance duties, such as statutes, administrative rules, guidelines, and certification standards (the rule name and the provision number are compared with the current original text, key terms are confirmed in the original text by string matching in code, and a provision whose original text cannot be obtained is not written) (#139)
- Added a rule that replaces colloquial verbs with formal words of the same meaning (the Korean edition covers verb-form colloquialisms such as 씀 and 줄이다 and double-consonant colloquialisms such as 뽑다 and 짝, and the English edition covers phrasal verbs that have a formal one-word equivalent, such as reduce in place of cut down) (#140)

* 준수 의무를 정한 국내외 규범(법령, 행정규칙, 지침, 인증 기준 등)의 조항 인용 규칙 추가 (규범 명칭 및 조항 번호의 현행 원문 대조, 핵심어의 코드 기반 문자열 대조, 원문을 확보하지 못한 조항의 미기재) (#139)
* 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝)의 격식 어휘 대체 규칙 추가 (영어판은 격식 단일 동사가 있는 구동사의 대체) (#140)

### think-review
- Added a rule that replaces colloquial verbs with formal words of the same meaning (the Korean edition covers verb-form colloquialisms such as 씀 and 줄이다 and double-consonant colloquialisms such as 뽑다 and 짝, and the English edition covers phrasal verbs that have a formal one-word equivalent, such as reduce in place of cut down) (#140)
- Added numbers or codes assigned within the text (task 2-1, S1-T2) and source names given without their content to the words that need explanation (the item name and the content the reader needs are stated in place) (#140)

* 동사형 구어(씀, 넓힘, 박음, 쑤심, 줄이다) 및 쌍자음 구어(뽑다, 빼다, 짝)의 격식 어휘 대체 규칙 추가 (영어판은 격식 단일 동사가 있는 구동사의 대체) (#140)
* 글 안에서 부여한 번호나 코드(2-1 과제, S1-T2) 및 내용 없이 제시한 문헌명의 설명 필요 용어 분류 추가 (항목 이름 및 독자에게 필요한 내용의 서술) (#140)

## 2026-12-06

### biz-code-style
- Added the reason to the number declaration rule (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)
- Added the reason to the modifier rule (an overdone modifier can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific) (#138)
- Added the reason to the rule that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)
- Added ribbon markers placed before titles or items to the patterns to avoid, with ribbon decorations covered in both the horizontal and the vertical direction (the overuse of rectangular bands and vertical accent bars counts together with shapes that imitate a real ribbon) (#138)

* 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)
* 수식어 규칙에 이유 추가 (과잉 수식어는 내용을 더 구체화해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* 피할 패턴에 제목이나 항목 앞의 리본 표지 추가 (가로 및 세로 방향의 리본 장식 포함, 직사각형 띠와 세로 강조 막대의 남발 및 실제 리본을 모방한 형태 포함) (#138)

### biz-code-style-lite
- Added the reason to the number declaration rule (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)
- Added the reason to the modifier rule (an overdone modifier can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific) (#138)
- Added the reason to the rule that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)
- Added ribbon markers placed before titles or items to the patterns to avoid, with ribbon decorations covered in both the horizontal and the vertical direction (the overuse of rectangular bands and vertical accent bars counts together with shapes that imitate a real ribbon) (#138)

* 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)
* 수식어 규칙에 이유 추가 (과잉 수식어는 내용을 더 구체화해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* 피할 패턴에 제목이나 항목 앞의 리본 표지 추가 (가로 및 세로 방향의 리본 장식 포함, 직사각형 띠와 세로 강조 막대의 남발 및 실제 리본을 모방한 형태 포함) (#138)

### clear-comm
- Added the reason to the rule that keeps content from being replaced with numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)

* 내용을 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

### digest
- Added the reason to the number declaration rule (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)
- Added the reason to the modifier rule (an overdone modifier can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific) (#138)
- Added the reason to the rule that keeps content from being replaced with the original's numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original) (#138)

* 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)
* 수식어 규칙에 이유 추가 (과잉 수식어는 내용을 더 구체화해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* 내용을 원문의 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문을 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

### environment-analysis
- Added the reason to the number declaration rule (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)
- Added the reason to the modifier rule (an overdone modifier can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific) (#138)
- Added the reason to the rule that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)

* 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)
* 수식어 규칙에 이유 추가 (과잉 수식어는 내용을 더 구체화해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

### environment-analysis-lite
- Changed the length of SKILL.md to 500 lines in the Korean edition and 501 lines in the English edition, with every rule kept (#134)
- Added the reason to the number declaration rule (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)
- Added the reason to the modifier rule (an overdone modifier can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific) (#138)
- Added the reason to the rule that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)

* SKILL.md 분량을 한국어판 500줄 및 영어판 501줄로 변경 (규칙 내용 유지) (#134)
* 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)
* 수식어 규칙에 이유 추가 (과잉 수식어는 내용을 더 구체화해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

### grand-viz-style
- Changed the length of SKILL.md to 500 lines in the Korean edition and 502 lines in the English edition, with every rule kept (#135)
- Added a head message rule that keeps commas and other symbols to a minimum (#136)
- Added a head message rule that keeps grammar with particles included (#136)
- Added a slide copy rule that holds back on number declarations such as '3대 과제' (#136)
- Changed the ribbon marker pattern in the patterns to avoid to cover the horizontal and the vertical direction (the overuse of rectangular bands and vertical accent bars counts together with shapes that imitate a real ribbon) (#138)

* SKILL.md 분량을 한국어판 500줄 및 영어판 502줄로 변경 (규칙 내용 유지) (#135)
* 헤드메시지의 쉼표 등 기호 사용 최소화 규칙 추가 (#136)
* 헤드메시지의 조사 등 문법 준수 규칙 추가 (#136)
* 장표 문구의 숫자 선언('3대 과제' 등) 자제 규칙 추가 (#136)
* 지양 패턴의 리본 표지 항목을 가로 및 세로 방향 포함으로 변경 (직사각형 띠와 세로 강조 막대의 남발 및 실제 리본을 모방한 형태 포함) (#138)

### logical-write
- Added the reason to the number declaration rule (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)
- Added the reason to the modifier rule (an overdone modifier can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific) (#138)
- Added the reason to the rule that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)

* 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)
* 수식어 규칙에 이유 추가 (과잉 수식어는 내용을 더 구체화해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

### logical-write-lite
- Changed the length of SKILL.md to 500 lines in the Korean edition and 504 lines in the English edition, with every rule kept (#134)
- Added the reason to the number declaration rule (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)
- Added the reason to the modifier rule (an overdone modifier can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific) (#138)
- Added the reason to the rule that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)

* SKILL.md 분량을 한국어판 500줄 및 영어판 504줄로 변경 (규칙 내용 유지) (#134)
* 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)
* 수식어 규칙에 이유 추가 (과잉 수식어는 내용을 더 구체화해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

### pre-delivery-check
- Changed the length of SKILL.md to 500 lines in the Korean edition and 502 lines in the English edition, with every rule kept (#133)
- Added the reason to the number declaration rule (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)

* SKILL.md 분량을 한국어판 500줄 및 영어판 502줄로 변경 (규칙 내용 유지) (#133)
* 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)

### pref-architect
- Added the reason to the number declaration rule of the write-standard module (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)
- Added the reason to the modifier rule of the write-standard module (an adjective without grounds can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific) (#138)
- Added the reason to the rule of the write-standard module that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)
- Added horizontal and vertical ribbon markers and ribbon decorations to the design patterns to avoid of the code-standard module (the overuse of rectangular bands and vertical accent bars counts together with shapes that imitate a real ribbon) (#138)

* write-standard 모듈의 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)
* write-standard 모듈의 수식어 규칙에 이유 추가 (근거 없는 형용사는 내용을 더 구체화해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* write-standard 모듈의 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)
* code-standard 모듈의 지양 디자인 패턴에 가로 및 세로 방향의 리본 표지와 리본 장식 요소 추가 (직사각형 띠와 세로 강조 막대의 남발 및 실제 리본을 모방한 형태 포함) (#138)

### project-plan
- Added the reason to the rule that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)

* 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

### rfp-strategy
- Added the reason to the rule that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults the original or that location) (#138)

* 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 원문이나 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

### slop-proof
- Added the reason to the number declaration rule (a number declaration can answer "So what does it mean?" and "Why can you say that?" only after it is broken down further into its sub-items) (#137)
- Added the reason to the inflated vocabulary rule (an inflated word can answer "So what does it mean?" and "Why can you say that?" only after the content is made more specific) (#138)

* 숫자 선언 규칙에 이유 추가 (숫자 선언은 하위 항목으로 더 분해해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#137)
* 부풀린 어휘 규칙에 이유 추가 (부풀린 어휘는 내용을 더 구체화해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

### strategy-builder
- Changed the length of SKILL.md to 500 lines in the Korean and English editions, with every rule kept (#134)
- Added the reason to the rule that keeps content from being replaced with codes, numbers, abbreviations, or summary labels (such a replacement can answer "So what does it mean?" and "Why can you say that?" only after the reader consults that location) (#138)

* SKILL.md 분량을 한국어판 및 영어판 500줄로 변경 (규칙 내용 유지) (#134)
* 내용을 코드, 번호, 약칭, 요약 문구로 치환하지 않는 규칙에 이유 추가 (치환한 표현은 해당 위치를 확인해야 "그래서 무엇을 의미하는가"와 "왜 그렇게 말할 수 있는가"에 답할 수 있음) (#138)

## 2026-12-05

### pre-delivery-check
- Added the pre-delivery-check skill that checks and fixes a draft before delivery in the order of structure, logic, evidence, expression and disclosure suitability, including a review mode that reports a defect list (#130)
- Added a checking stance that runs every check as a cynical reader who sees the draft for the first time, with the reader's attitudes, the challenge raised in each area and a matching item in the final checklist (#131)
- Added a formality check that compares colloquial and informal wording with the register the document type requires (#132)
- Added an empty noun check for nouns that stand in for the name of what they point to (#132)
- Added framework and tool names to the meta statement check, with a matching item in the final checklist (#132)
- Changed the flow check into the storyline check that describes a stage order defect as earlier and later stages being mixed (#132)

* 제출을 앞둔 원고를 구성, 논리, 근거, 표현, 공개 적합성 순서로 점검하여 수정하는 탈고 스킬 추가 (결함 목록을 보고하는 검토 모드 포함) (#130)
* 원고를 처음 읽는 냉소적인 독자의 관점으로 모든 분야를 점검하는 점검 관점 추가 (독자의 태도, 분야별 반문, 산출 전 점검 항목 포함) (#131)
* 문서 종류가 요구하는 격식을 기준으로 구어체 및 비격식체를 점검하는 격식 점검 추가 (#132)
* 가리키는 대상의 이름 대신 사용한 명사를 점검하는 빈자리 명사 점검 추가 (#132)
* 메타 서술 점검에 프레임워크 및 도구 이름 노출 기준 추가 (산출 전 점검 항목 포함) (#132)
* 흐름 점검을 스토리라인 점검으로 변경 (단계 순서 결함을 단계의 앞뒤 혼재로 서술) (#132)

## 2026-12-04

### biz-code-style
- Added a rule that asks for a formal written style to the writing rules (#128)
- Added itemized sentence rules to the writing rules and a matching item to the checklist (one bullet holds one sentence, and sentences stay within the set hierarchy of levels) (#128)
- Added a rule that describes the relation between concepts in words in place of formula-style notation joined with operator symbols ("security + operations = trust" and so on), with real formulas such as numeric calculations kept as they are (#128)
- Added a scope rule that fits the scope and method of problem solving to the limits of the available resources and breaks them down into units that can be carried out (#128)

* 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 작성 규칙과 점검 목록에 개조식 문장 규칙 추가 (불릿 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)
* 연산 기호로 개념을 연결한 산식형 표기("보안 + 운영 = 신뢰" 등)를 풀어서 서술하는 규칙 추가 (수치 계산식 등 실제 수식은 그대로 사용) (#128)
* 문제 해결의 범위와 방법을 가용 가능한 자원의 한계에 맞추어 설정하는 규칙 추가 (#128)

### biz-code-style-lite
- Added a rule that asks for a formal written style to the writing rules (#128)
- Added itemized sentence rules to the writing rules and a matching item to the checklist (one bullet holds one sentence, and sentences stay within the set hierarchy of levels) (#128)
- Added a rule that describes the relation between concepts in words in place of formula-style notation joined with operator symbols ("security + operations = trust" and so on), with real formulas such as numeric calculations kept as they are (#128)
- Added a scope rule that fits the scope and method of problem solving to the limits of the available resources and breaks them down into units that can be carried out (#128)

* 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 작성 규칙과 점검 목록에 개조식 문장 규칙 추가 (불릿 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)
* 연산 기호로 개념을 연결한 산식형 표기("보안 + 운영 = 신뢰" 등)를 풀어서 서술하는 규칙 추가 (수치 계산식 등 실제 수식은 그대로 사용) (#128)
* 문제 해결의 범위와 방법을 가용 가능한 자원의 한계에 맞추어 설정하는 규칙 추가 (#128)

### digest
- Added itemized sentence rules to the writing rules (one bullet holds one sentence, and sentences stay within the set hierarchy of levels) (#128)
- Added a rule that describes the relation between concepts in words in place of formula-style notation joined with operator symbols ("security + operations = trust" and so on), with real formulas such as numeric calculations kept as they are (#128)

* 작성 규칙에 개조식 문장 규칙 추가 (불릿 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)
* 연산 기호로 개념을 연결한 산식형 표기("보안 + 운영 = 신뢰" 등)를 풀어서 서술하는 규칙 추가 (수치 계산식 등 실제 수식은 그대로 사용) (#128)

### environment-analysis
- Added a rule that asks for a formal written style to the writing rules (#128)
- Added itemized sentence rules to the writing rules and a matching item to the checklist (one bullet holds one sentence, and sentences stay within the set hierarchy of levels) (#128)
- Added a rule that describes the relation between concepts in words in place of formula-style notation joined with operator symbols ("security + operations = trust" and so on), with real formulas such as numeric calculations kept as they are (#128)

* 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 작성 규칙과 점검 목록에 개조식 문장 규칙 추가 (불릿 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)
* 연산 기호로 개념을 연결한 산식형 표기("보안 + 운영 = 신뢰" 등)를 풀어서 서술하는 규칙 추가 (수치 계산식 등 실제 수식은 그대로 사용) (#128)

### environment-analysis-lite
- Added a rule that asks for a formal written style to the writing rules (#128)
- Added itemized sentence rules to the writing rules and a matching item to the checklist (one statement item holds one sentence, and sentences stay within the set hierarchy of levels) (#128)
- Added a rule that describes the relation between concepts in words in place of formula-style notation joined with operator symbols ("security + operations = trust" and so on), with real formulas such as numeric calculations kept as they are (#128)

* 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 작성 규칙과 점검 목록에 개조식 문장 규칙 추가 (서술 항목 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)
* 연산 기호로 개념을 연결한 산식형 표기("보안 + 운영 = 신뢰" 등)를 풀어서 서술하는 규칙 추가 (수치 계산식 등 실제 수식은 그대로 사용) (#128)

### lean-work
- Added a scope rule to the work design mode that fits the scope and method of the work to the limits of the available resources (#128)

* 작업 설계 모드에 작업의 범위 및 방법을 가용 가능한 자원의 한계에 맞추어 설정하는 규칙 추가 (#128)

### logical-write
- Added a rule that asks for a formal written style to the writing rules (#128)
- Added itemized sentence rules to the writing rules and a matching item to the checklist (one item holds one sentence, and sentences stay within the set hierarchy of levels) (#128)
- Added a rule that describes the relation between concepts in words in place of formula-style notation joined with operator symbols ("security + operations = trust" and so on), with real formulas such as numeric calculations kept as they are (#128)

* 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 작성 규칙과 점검 목록에 개조식 문장 규칙 추가 (항목 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)
* 연산 기호로 개념을 연결한 산식형 표기("보안 + 운영 = 신뢰" 등)를 풀어서 서술하는 규칙 추가 (수치 계산식 등 실제 수식은 그대로 사용) (#128)

### logical-write-lite
- Added a rule that asks for a formal written style to the writing rules (#128)
- Added itemized sentence rules to the writing rules and a matching item to the checklist (one bullet holds one sentence, and sentences stay within the set hierarchy of levels) (#128)
- Added a rule that describes the relation between concepts in words in place of formula-style notation joined with operator symbols ("security + operations = trust" and so on), with real formulas such as numeric calculations kept as they are (#128)

* 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 작성 규칙과 점검 목록에 개조식 문장 규칙 추가 (불릿 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)
* 연산 기호로 개념을 연결한 산식형 표기("보안 + 운영 = 신뢰" 등)를 풀어서 서술하는 규칙 추가 (수치 계산식 등 실제 수식은 그대로 사용) (#128)

### network-analysis
- Added a rule that asks for a formal written style to the writing rules of the report template (#128)
- Added itemized sentence rules to the writing rules of the report template (one item holds one sentence, and sentences stay within the set hierarchy of levels) (#128)

* 보고서 양식의 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 보고서 양식의 작성 규칙에 개조식 문장 규칙 추가 (항목 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)

### ontology-modeling
- Added a scope rule that fits the scope and method of modeling to the purpose of the work (the competency questions to answer, the judgment to make and so on) (#128)

* 모델링의 범위 및 방법을 작업 목적(답해야 하는 역량 질문, 내려야 하는 판단 등)에 맞추어 설정하는 규칙 추가 (#128)

### practical-stats
- Added a scope rule that fits the scope and method of the survey and analysis to the limits of the available resources (#128)

* 조사와 분석의 범위 및 방법을 가용 가능한 자원의 한계에 맞추어 설정하는 규칙 추가 (#128)

### pref-architect
- Added a rule that asks for a formal written style to the write-standard and code-standard modules (#128)
- Added itemized sentence rules and a matching checklist item to the write-standard and code-standard modules (one bullet holds one sentence, and sentences stay within the set hierarchy of levels; the write-standard module applies them when the bullet levels are two) (#128)
- Added a rule to the write-standard and code-standard modules that describes the relation between concepts in words in place of formula-style notation joined with operator symbols ("security + operations = trust" and so on), with real formulas such as numeric calculations kept as they are (#128)
- Added a scope rule to the write-standard and code-standard modules that fits the scope and method of problem solving to the limits of the available resources and breaks them down into units that can be carried out (#128)

* write-standard 및 code-standard 모듈에 격식 있는 문어체 작성 규칙 추가 (#128)
* write-standard 및 code-standard 모듈에 개조식 문장 규칙과 점검 항목 추가 (불릿 하나에 문장 하나 작성, 정해진 계위 체계 준수, write-standard 모듈은 불릿 단계가 2단인 경우에 적용) (#128)
* write-standard 및 code-standard 모듈에 연산 기호로 개념을 연결한 산식형 표기("보안 + 운영 = 신뢰" 등)를 풀어서 서술하는 규칙 추가 (수치 계산식 등 실제 수식은 그대로 사용) (#128)
* write-standard 및 code-standard 모듈에 문제 해결의 범위와 방법을 가용 가능한 자원의 한계에 맞추어 설정하는 규칙 추가 (#128)

### project-plan
- Added a rule that asks for a formal written style to the writing rules (#128)
- Added a scope rule to the design principles that fits the scope and method of the work to the limits of the available resources (#128)

* 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 설계 원칙에 작업의 범위 및 방법을 가용 가능한 자원의 한계에 맞추어 설정하는 규칙 추가 (#128)

### rfp-strategy
- Added a rule that asks for a formal written style to the writing rules (#128)
- Added itemized sentence rules to the writing rules (one item holds one sentence, and sentences stay within the set hierarchy of levels) (#128)
- Added a scope rule to the modules reference that fits the scope and method of modules and Tasks to the limits of the available resources (#128)

* 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 작성 규칙에 개조식 문장 규칙 추가 (항목 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)
* 모듈 참조 문서에 모듈과 Task의 범위 및 방법을 가용 가능한 자원의 한계에 맞추어 설정하는 규칙 추가 (#128)

### slop-proof
- Added formula-style notation that joins concepts with operator symbols ("security + operations = trust" and so on) to the symbol patterns and the checklist, with real formulas such as numeric calculations kept as they are (#128)

* 기호 패턴과 점검 목록에 연산 기호로 개념을 연결한 산식형 표기("보안 + 운영 = 신뢰" 등) 추가 (수치 계산식 등 실제 수식은 그대로 사용) (#128)

### strategy-builder
- Added a rule that asks for a formal written style to the writing rules (#128)
- Added itemized sentence rules to the writing rules (one item holds one sentence, and sentences stay within the set hierarchy of levels) (#128)
- Added a scope rule that optimizes the scope and method of strategic tasks and implementation tasks to suit the strategy owner, considering their feasibility with the available resources (#128)

* 작성 규칙에 격식 있는 문어체 작성 규칙 추가 (#128)
* 작성 규칙에 개조식 문장 규칙 추가 (항목 하나에 문장 하나 작성, 정해진 계위 체계 준수) (#128)
* 전략과제와 이행과제의 범위 및 방법을 전략 주체에 적합하게 최적화하는 규칙 추가 (가용 가능한 자원에 따른 실행 가능성 고려) (#128)

## 2026-12-03

### biz-code-style
- Added header rules to the writing rules and a matching item to the checklist (a header uses a symbol only when convention or grammar requires it, states the higher concept that covers all its sub-items, and is not repeated at the level below) (#127)

* 작성 규칙과 점검 목록에 헤더 규칙 추가 (관행이나 문법이 요구하는 기호만 사용, 하위 항목 전체를 포괄하는 상위 개념 제시, 하위 계위에서 헤더 내용의 반복 지양) (#127)

### biz-code-style-lite
- Added header rules to the writing rules and a matching item to the checklist (a header uses a symbol only when convention or grammar requires it, states the higher concept that covers all its sub-items, and is not repeated at the level below) (#127)

* 작성 규칙과 점검 목록에 헤더 규칙 추가 (관행이나 문법이 요구하는 기호만 사용, 하위 항목 전체를 포괄하는 상위 개념 제시, 하위 계위에서 헤더 내용의 반복 지양) (#127)

### digest
- Added heading rules to the writing rules and a matching item to the checklist (a heading uses a symbol only when convention or grammar requires it, states the higher concept that covers all its sub-items, and is not repeated at the level below) (#127)

* 작성 규칙과 점검 목록에 헤더 규칙 추가 (관행이나 문법이 요구하는 기호만 사용, 하위 항목 전체를 포괄하는 상위 개념 제시, 하위 계위에서 헤더 내용의 반복 지양) (#127)

### environment-analysis
- Added header rules to the writing rules and a matching item to the checklist (a header uses a symbol only when convention or grammar requires it, states the higher concept that covers all its sub-items, and is not repeated at the level below) (#127)

* 작성 규칙과 점검 목록에 헤더 규칙 추가 (관행이나 문법이 요구하는 기호만 사용, 하위 항목 전체를 포괄하는 상위 개념 제시, 하위 계위에서 헤더 내용의 반복 지양) (#127)

### environment-analysis-lite
- Added heading rules to the writing rules and a matching item to the checklist (a heading uses a symbol only when convention or grammar requires it, states the higher concept that covers all its sub-items, and is not repeated at the level below) (#127)

* 작성 규칙과 점검 목록에 헤더 규칙 추가 (관행이나 문법이 요구하는 기호만 사용, 하위 항목 전체를 포괄하는 상위 개념 제시, 하위 계위에서 헤더 내용의 반복 지양) (#127)

### logical-write
- Added heading rules to the writing rules and a matching item to the checklist (a heading uses a symbol only when convention or grammar requires it, states the higher concept that covers all its sub-items, and is not repeated at the level below) (#127)

* 작성 규칙과 점검 목록에 헤더 규칙 추가 (관행이나 문법이 요구하는 기호만 사용, 하위 항목 전체를 포괄하는 상위 개념 제시, 하위 계위에서 헤더 내용의 반복 지양) (#127)

### logical-write-lite
- Added header rules to the writing rules and a matching item to the checklist (a header uses a symbol only when convention or grammar requires it, states the higher concept that covers all its sub-items, and is not repeated at the level below) (#127)

* 작성 규칙과 점검 목록에 헤더 규칙 추가 (관행이나 문법이 요구하는 기호만 사용, 하위 항목 전체를 포괄하는 상위 개념 제시, 하위 계위에서 헤더 내용의 반복 지양) (#127)

### pref-architect
- Added header rules to the write-standard module and a matching item to its checklist (a header uses a symbol only when convention or grammar requires it, states the higher concept that covers all its sub-items, and is not repeated at the level below) (#127)
- Changed the metadata version of the skill from 1.11 to 1.12, with the generator-version of the write-standard and code-standard modules set to 1.12 (#127)

* write-standard 모듈의 작성 규칙과 점검 목록에 헤더 규칙 추가 (관행이나 문법이 요구하는 기호만 사용, 하위 항목 전체를 포괄하는 상위 개념 제시, 하위 계위에서 헤더 내용의 반복 지양) (#127)
* 스킬의 metadata version을 1.11에서 1.12로 변경 (write-standard와 code-standard 모듈의 generator-version은 1.12로 일치) (#127)

## 2026-12-02

### biz-code-style
- Changed the three-step grammar check for natural-language sentences of text other than code to a four-step grammar check that runs restoration, agreement, tense and parallelism in order (the added tense step confirms that the tense of each predicate matches the time of the event it describes, with the past tense for a completed event, the present tense for an event in progress and a future expression for a scheduled event) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole document and that deleting it would weaken the message) (#126)

* 코드 외 텍스트의 자연어 문장을 대상으로 하는 3단계 문법 점검을 복원, 호응, 시제, 병렬 순서의 4단계 문법 점검으로 변경 (추가한 시제 단계는 서술어의 시제와 사건 시점의 일치 확인, 완료된 사건의 과거 시제 작성, 진행 중인 사건의 현재 시제 작성, 예정된 사건의 미래 표현 작성) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 글 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### biz-code-style-lite
- Changed the three-step grammar check for natural-language sentences of text other than code to a four-step grammar check that runs restoration, agreement, tense and parallelism in order (the added tense step confirms that the tense of each predicate matches the time of the event it describes, with the past tense for a completed event, the present tense for an event in progress and a future expression for a scheduled event) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole report and that deleting it would weaken the message) (#126)

* 코드 외 텍스트의 자연어 문장을 대상으로 하는 3단계 문법 점검을 복원, 호응, 시제, 병렬 순서의 4단계 문법 점검으로 변경 (추가한 시제 단계는 서술어의 시제와 사건 시점의 일치 확인, 완료된 사건의 과거 시제 작성, 진행 중인 사건의 현재 시제 작성, 예정된 사건의 미래 표현 작성) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 보고서 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### clear-comm
- Added a tense rule to the grammar writing rule for polite prose (the tense of each predicate matches the time of the event it describes) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole text and that deleting it would weaken the message) (#126)

* 존댓말 산문의 문법 작성 규칙에 시제 규칙 추가 (서술어의 시제와 서술하는 사건 시점의 일치) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 글 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### digest
- Added a tense rule to the grammar writing rule (the tense of each predicate matches the time of the event it describes) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole output and that deleting it would weaken the message) (#126)

* 문법 작성 규칙에 시제 규칙 추가 (서술어의 시제와 서술하는 사건 시점의 일치) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 산출물 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### environment-analysis
- Changed the three-step grammar check to a four-step grammar check that runs restoration, agreement, tense and parallelism in order (the added tense step confirms that the tense of each predicate matches the time of the event it describes, with the past tense for a completed event, the present tense for an event in progress and a future expression for a scheduled event) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole text and that deleting it would weaken the message) (#126)

* 3단계 문법 점검을 복원, 호응, 시제, 병렬 순서의 4단계 문법 점검으로 변경 (추가한 시제 단계는 서술어의 시제와 사건 시점의 일치 확인, 완료된 사건의 과거 시제 작성, 진행 중인 사건의 현재 시제 작성, 예정된 사건의 미래 표현 작성) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 글 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### environment-analysis-lite
- Changed the three-step grammar check to a four-step grammar check that runs restoration, agreement, tense and parallelism in order (the added tense step confirms that the tense of each predicate matches the time of the event it describes, with the past tense for a completed event, the present tense for an event in progress and a future expression for a scheduled event) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole output and that deleting it would weaken the message) (#126)

* 3단계 문법 점검을 복원, 호응, 시제, 병렬 순서의 4단계 문법 점검으로 변경 (추가한 시제 단계는 서술어의 시제와 사건 시점의 일치 확인, 완료된 사건의 과거 시제 작성, 진행 중인 사건의 현재 시제 작성, 예정된 사건의 미래 표현 작성) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 결과물 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### five-forces
- Added a tense rule to the grammar writing rule (the tense of each predicate matches the time of the event it describes) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole output and that deleting it would weaken the message) (#126)

* 문법 작성 규칙에 시제 규칙 추가 (서술어의 시제와 서술하는 사건 시점의 일치) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 산출물 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### logical-write
- Changed the three-step grammar check to a four-step grammar check that runs restoration, agreement, tense and parallelism in order (the added tense step confirms that the tense of each predicate matches the time of the event it describes, with the past tense for a completed event, the present tense for an event in progress and a future expression for a scheduled event) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole text and that deleting it would weaken the message) (#126)

* 3단계 문법 점검을 복원, 호응, 시제, 병렬 순서의 4단계 문법 점검으로 변경 (추가한 시제 단계는 서술어의 시제와 사건 시점의 일치 확인, 완료된 사건의 과거 시제 작성, 진행 중인 사건의 현재 시제 작성, 예정된 사건의 미래 표현 작성) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 글 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### logical-write-lite
- Changed the three-step grammar check to a four-step grammar check that runs restoration, agreement, tense and parallelism in order (the added tense step confirms that the tense of each predicate matches the time of the event it describes, with the past tense for a completed event, the present tense for an event in progress and a future expression for a scheduled event) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole text and that deleting it would weaken the message) (#126)

* 3단계 문법 점검을 복원, 호응, 시제, 병렬 순서의 4단계 문법 점검으로 변경 (추가한 시제 단계는 서술어의 시제와 사건 시점의 일치 확인, 완료된 사건의 과거 시제 작성, 진행 중인 사건의 현재 시제 작성, 예정된 사건의 미래 표현 작성) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 글 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### network-analysis
- Added a tense rule to the grammar writing rule (the tense of each predicate matches the time of the event it describes) (#125)

* 문법 작성 규칙에 시제 규칙 추가 (서술어의 시제와 서술하는 사건 시점의 일치) (#125)

### pref-architect
- Changed the three-step grammar check of the write-standard and code-standard modules to a four-step grammar check that runs restoration, agreement, tense and parallelism in order (the added tense step confirms that the tense of each predicate matches the time of the event it describes, with the past tense for a completed event, the present tense for an event in progress and a future expression for a scheduled event) (#125)
- Changed the metadata version of the skill from 1.9 to 1.10, with the generator-version of the write-standard and code-standard modules set to 1.10 (#125)
- Added a number rule to the write-standard and code-standard modules and a matching item to their checklists (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole text and that deleting it would weaken the message) (#126)
- Changed the metadata version of the skill from 1.10 to 1.11, with the generator-version of the write-standard and code-standard modules set to 1.11 (#126)

* write-standard와 code-standard 모듈의 3단계 문법 점검을 복원, 호응, 시제, 병렬 순서의 4단계 문법 점검으로 변경 (추가한 시제 단계는 서술어의 시제와 사건 시점의 일치 확인, 완료된 사건의 과거 시제 작성, 진행 중인 사건의 현재 시제 작성, 예정된 사건의 미래 표현 작성) (#125)
* 스킬의 metadata version을 1.9에서 1.10으로 변경 (write-standard와 code-standard 모듈의 generator-version은 1.10으로 일치) (#125)
* write-standard와 code-standard 모듈의 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 글 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)
* 스킬의 metadata version을 1.10에서 1.11로 변경 (write-standard와 code-standard 모듈의 generator-version은 1.11로 일치) (#126)

### project-plan
- Added a tense rule to the grammar writing rule (the tense of each predicate matches the time of the event it describes) (#125)
- Added a number rule to the writing rules and a matching item to the checklist (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole overview and that deleting it would weaken the message) (#126)

* 문법 작성 규칙에 시제 규칙 추가 (서술어의 시제와 서술하는 사건 시점의 일치) (#125)
* 작성 규칙과 점검 목록에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 오버뷰 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인) (#126)

### rfp-strategy
- Added a tense rule to the grammar writing rule (the tense of each predicate matches the time of the event it describes) (#125)

* 문법 작성 규칙에 시제 규칙 추가 (서술어의 시제와 서술하는 사건 시점의 일치) (#125)

### skill-forge
- Added a tense rule to the grammar writing rule for skill instruction sentences (the tense of each predicate matches the time of the event it describes) (#125)

* 스킬 지시 문장의 문법 작성 규칙에 시제 규칙 추가 (서술어의 시제와 서술하는 사건 시점의 일치) (#125)

### slop-proof
- Changed the three-step grammar check to a four-step grammar check that runs restoration, agreement, tense and parallelism in order (the added tense step confirms that the tense of each predicate matches the time of the event it describes, with the past tense for a completed event, the present tense for an event in progress and a future expression for a scheduled event) (#125)

* 3단계 문법 점검을 복원, 호응, 시제, 병렬 순서의 4단계 문법 점검으로 변경 (추가한 시제 단계는 서술어의 시제와 사건 시점의 일치 확인, 완료된 사건의 과거 시제 작성, 진행 중인 사건의 현재 시제 작성, 예정된 사건의 미래 표현 작성) (#125)

### strategy-builder
- Added a tense rule to the grammar writing rule (the tense of each predicate matches the time of the event it describes) (#125)
- Added a number rule to the writing rules (before using a number, the writer identifies which part of the message it supports and confirms that it fits the content of the whole deliverable and that deleting it would weaken the message, then checks every number against the same conditions again after writing) (#126)

* 문법 작성 규칙에 시제 규칙 추가 (서술어의 시제와 서술하는 사건 시점의 일치) (#125)
* 작성 원칙에 숫자의 메시지 규칙 추가 (숫자 사용 전 메시지 지지 부분, 산출물 전체 내용과의 부합, 삭제 시 메시지 전달의 약화 여부 확인 및 작성 후 재점검) (#126)

### tidy-grammar
- Added tense errors to the correction targets (a tense that does not match the time of the event it describes is a grammar error, a tense test joins the restoration, pairing and parallelism tests, and the frontmatter description lists tense among the common checks) (#125)
- Added the evidence for the time of an event to the tense test (time expressions in the same sentence, time expressions in the surrounding sentences, headings, and a year or a date compared with the time the output was written) (#125)
- Changed the Korean rule on time expressions and tense to a tense section (forms of the sentence-final predicate and the adnominal ending for past, present and future events, the reference point for the event of an adnominal clause, and five examples) (#125)
- Added a rule to Korean itemized-style grammar that matches tense markers and nouns of aspect to the time of the event (three examples) (#125)
- Added an event time and tense rule to English grammar (the past tense for a completed event, the present tense for an event in progress, a future expression for a scheduled event, and two examples) (#125)
- Changed the English list phrase that starts with a past-tense verb to apply to completed events (items for events in progress and scheduled events become complete sentences) (#125)
- Removed the instructions to keep the original and to list the location under "needs confirmation" from the word form rule, the modifier scope rules and the strict mode scope of correction (#125)

* 교정 대상에 시제 오류 추가 (서술하는 사건의 시점과 일치하지 않는 시제를 문법 오류로 정의, 복원, 호응, 병렬 테스트에 시제 테스트 추가, frontmatter description의 공통 점검 목록에 시제 추가) (#125)
* 시제 테스트에 사건 시점의 확인 근거 추가 (같은 문장의 시간 표현, 앞뒤 문장의 시간 표현, 표제, 산출물 작성 시점과 비교한 연도 및 날짜) (#125)
* 한국어 문장 문법의 시간 표현과 시제 규칙을 시제 섹션으로 변경 (과거, 현재, 미래 사건별 종결 서술어와 관형사형 어미, 관형절 사건의 시점 구분 기준, 예시 5건) (#125)
* 한국어 개조식 문법에 시제 표시 및 상을 나타내는 명사의 사건 시점 일치 규칙 추가 (예시 3건) (#125)
* 영어 문법에 사건 시점과 시제 규칙 추가 (완료된 사건의 과거 시제, 진행 중인 사건의 현재 시제, 예정된 사건의 미래 표현, 예시 2건) (#125)
* 영어 목록에서 과거형 동사로 시작하는 구의 적용 대상을 완료된 사건으로 변경 (진행 중인 사건과 예정된 사건의 항목은 완전한 문장으로 변환) (#125)
* 단어 형태 규칙, 수식 범위 규칙, 엄격 모드 수정 범위의 원문 유지 및 확인 필요 기재 지시 삭제 (#125)

### tidy-grammar-lite
- Added tense errors to the correction targets (a tense that does not match the time of the event it describes is a grammar error, a tense test joins the restoration, pairing and parallelism tests, and the frontmatter description lists tense among the common checks) (#125)
- Added the evidence for the time of an event to the tense test (time expressions in the same sentence, time expressions in the surrounding sentences, headings, and a year or a date compared with the time the output was written) (#125)
- Changed the Korean rule on time expressions and tense to a tense section (forms of the sentence-final predicate and the adnominal ending for past, present and future events, the reference point for the event of an adnominal clause, and five examples) (#125)
- Added a rule to Korean itemized-style grammar that matches tense markers and nouns of aspect to the time of the event (three examples) (#125)
- Added an event time and tense rule to English grammar (the past tense for a completed event, the present tense for an event in progress, a future expression for a scheduled event, and two examples) (#125)
- Changed the English list phrase that starts with a past-tense verb to apply to completed events (items for events in progress and scheduled events become complete sentences) (#125)
- Removed the instructions to keep the original and to list the location under "needs confirmation" from the word form rule, the modifier scope rules and the strict mode scope of correction (#125)

* 교정 대상에 시제 오류 추가 (서술하는 사건의 시점과 일치하지 않는 시제를 문법 오류로 정의, 복원, 호응, 병렬 테스트에 시제 테스트 추가, frontmatter description의 공통 점검 목록에 시제 추가) (#125)
* 시제 테스트에 사건 시점의 확인 근거 추가 (같은 문장의 시간 표현, 앞뒤 문장의 시간 표현, 표제, 산출물 작성 시점과 비교한 연도 및 날짜) (#125)
* 한국어 문장 문법의 시간 표현과 시제 규칙을 시제 섹션으로 변경 (과거, 현재, 미래 사건별 종결 서술어와 관형사형 어미, 관형절 사건의 시점 구분 기준, 예시 5건) (#125)
* 한국어 개조식 문법에 시제 표시 및 상을 나타내는 명사의 사건 시점 일치 규칙 추가 (예시 3건) (#125)
* 영어 문법에 사건 시점과 시제 규칙 추가 (완료된 사건의 과거 시제, 진행 중인 사건의 현재 시제, 예정된 사건의 미래 표현, 예시 2건) (#125)
* 영어 목록에서 과거형 동사로 시작하는 구의 적용 대상을 완료된 사건으로 변경 (진행 중인 사건과 예정된 사건의 항목은 완전한 문장으로 변환) (#125)
* 단어 형태 규칙, 수식 범위 규칙, 엄격 모드 수정 범위의 원문 유지 및 확인 필요 기재 지시 삭제 (#125)

## 2026-12-01

### tidy-grammar
- Changed the instruction wording of the Korean edition to formal words of the same meaning, replacing colloquial verbs, figurative wording, placeholder nouns and neutral native verbs, with the rules and the examples unchanged (#124)
- Changed the sample reason in the correction summary format of the Korean edition to "주어 '목적은'과 호응하는 서술어로 교체" (#124)

* 한국어판 지침 문장의 구어 어휘, 비유 표현, 빈자리 명사, 중립 고유어 동사를 같은 의미의 격식 어휘로 변경 (규칙 및 예시는 유지) (#124)
* 한국어판 교정 요약 형식의 근거 예시를 "주어 '목적은'과 호응하는 서술어로 교체"로 변경 (#124)

### tidy-grammar-lite
- Changed the instruction wording of the Korean edition to formal words of the same meaning, replacing colloquial verbs, figurative wording, placeholder nouns and neutral native verbs, with the rules and the examples unchanged (#124)
- Changed the sample reason in the correction summary format of the Korean edition to "주어 '목적은'과 호응하는 서술어로 교체" (#124)

* 한국어판 지침 문장의 구어 어휘, 비유 표현, 빈자리 명사, 중립 고유어 동사를 같은 의미의 격식 어휘로 변경 (규칙 및 예시는 유지) (#124)
* 한국어판 교정 요약 형식의 근거 예시를 "주어 '목적은'과 호응하는 서술어로 교체"로 변경 (#124)

## 2026-11-30

### ground-up-thinking
- Added the ground-up-thinking skill for first-principles thinking that rebuilds the conclusion from facts, including doubt of premises, conventions and authorities and one meaning for each definition, scope and criterion (#122)
- Changed the opening sentence to one that names first-principles thinking as its standpoint (#123)
- Changed the output rule to reflect only the rebuilt conclusion, without the names of frameworks used in reasoning, such as 'first principles', or meta-commentary that reveals the reasoning (#123)

* 사실에서 결론을 다시 구성하는 제1원칙 사고 스킬 추가 (전제, 통념, 권위의 의심 및 정의, 범위, 기준의 일관된 유지 포함) (#122)
* 첫 문장을 제1원칙 사고의 관점을 명시한 문장으로 변경 (#123)
* 산출물 작성 규칙을 '제1원칙' 등 사고에 사용한 프레임워크의 명칭 및 사고 과정을 드러내는 메타적 표현 없이 결론만 반영하는 규칙으로 변경 (#123)

## 2026-11-29

### biz-code-style
- Changed the grammar check that restores a Korean noun-ending sentence to a three-step grammar check for natural-language sentences of text other than code that runs restoration, agreement and parallelism in order (restoring the omitted particles, predicate and subject, reading the predicate with each sentence part, and giving items at the same level and joined parts the same grammatical form, with '및' preferred by report convention) (#115)

* 명사형 종결 문장의 평서문 복원 점검을 코드 외 텍스트의 자연어 문장을 대상으로 하는 복원, 호응, 병렬 순서의 3단계 문법 점검으로 변경 (생략된 조사, 서술어, 주어의 복원, 서술어와 각 성분의 호응 확인, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### biz-code-style-lite
- Changed the grammar check that restores a Korean noun-ending sentence to a three-step grammar check for natural-language sentences of text other than code that runs restoration, agreement and parallelism in order (restoring the omitted particles, predicate and subject, reading the predicate with each sentence part, and giving items at the same level and joined parts the same grammatical form, with '및' preferred by report convention) (#115)

* 명사형 종결 문장의 평서문 복원 점검을 코드 외 텍스트의 자연어 문장을 대상으로 하는 복원, 호응, 병렬 순서의 3단계 문법 점검으로 변경 (생략된 조사, 서술어, 주어의 복원, 서술어와 각 성분의 호응 확인, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### clear-comm
- Added a grammar writing rule for polite prose (sentences that stay complete with the intended meaning when an omitted subject or object is added back, predicates that agree with the subject, object and adverbials, and the same grammatical form for list items and parts joined by '와', '과' or '나') (#115)

* 존댓말 산문의 문법 작성 규칙 추가 (생략한 주어나 목적어를 추가했을 때 의도한 의미의 완전한 문장이 되는 문장 작성, 서술어와 주어, 목적어, 부사어의 호응, '와', '과', '나'로 연결한 성분과 목록 항목의 문법 형태 통일) (#115)

### digest
- Changed the noun-ending restoration rule to a grammar writing rule that covers restoration, agreement and parallelism (restoration with the omitted particles, predicate, subject and ending, agreement of the predicate with the subject, object and adverbials, the same grammatical form for items at the same level and joined parts, and '및' preferred by report convention) (#115)

* 명사형 종결 문장의 복원 규칙을 복원, 호응, 병렬을 다루는 문법 작성 규칙으로 변경 (생략된 조사, 서술어, 주어, 종결 어미의 복원, 서술어와 주어, 목적어, 부사어의 호응, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### environment-analysis
- Changed the grammar check that restores a Korean noun-ending sentence to a three-step grammar check that runs restoration, agreement and parallelism in order (restoring the omitted particles, predicate and subject, reading the predicate with each sentence part, and giving items at the same level and joined parts the same grammatical form, with '및' preferred by report convention) (#115)

* 명사형 종결 문장의 평서문 복원 점검을 복원, 호응, 병렬 순서의 3단계 문법 점검으로 변경 (생략된 조사, 서술어, 주어의 복원, 서술어와 각 성분의 호응 확인, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### environment-analysis-lite
- Changed the grammar check that restores a Korean noun-ending sentence to a three-step grammar check that runs restoration, agreement and parallelism in order (restoring the omitted particles, predicate and subject, reading the predicate with each sentence part, and giving items at the same level and joined parts the same grammatical form, with '및' preferred by report convention) (#115)

* 명사형 종결 문장의 평서문 복원 점검을 복원, 호응, 병렬 순서의 3단계 문법 점검으로 변경 (생략된 조사, 서술어, 주어의 복원, 서술어와 각 성분의 호응 확인, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### five-forces
- Added a grammar writing rule that covers restoration, agreement and parallelism (sentences that restore to natural, complete sentences when the omitted particles, predicate and subject are added, predicates that agree with the subject, object and adverbials, the same grammatical form for items at the same level and joined parts, and '및' preferred by report convention) (#115)

* 복원, 호응, 병렬을 다루는 문법 작성 규칙 추가 (생략된 조사, 서술어, 주어를 추가했을 때 자연스러운 완전한 문장으로 복원되는 문장 작성, 서술어와 주어, 목적어, 부사어의 호응, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### logical-write
- Changed the grammar check that restores a Korean noun-ending sentence to a three-step grammar check that runs restoration, agreement and parallelism in order (restoring the omitted particles, predicate and subject, reading the predicate with each sentence part, and giving items at the same level and joined parts the same grammatical form, with '및' preferred by report convention) (#115)

* 명사형 종결 문장의 평서문 복원 점검을 복원, 호응, 병렬 순서의 3단계 문법 점검으로 변경 (생략된 조사, 서술어, 주어의 복원, 서술어와 각 성분의 호응 확인, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### logical-write-lite
- Changed the grammar check that restores a Korean noun-ending sentence to a three-step grammar check that runs restoration, agreement and parallelism in order (restoring the omitted particles, predicate and subject, reading the predicate with each sentence part, and giving items at the same level and joined parts the same grammatical form, with '및' preferred by report convention) (#115)

* 명사형 종결 문장의 평서문 복원 점검을 복원, 호응, 병렬 순서의 3단계 문법 점검으로 변경 (생략된 조사, 서술어, 주어의 복원, 서술어와 각 성분의 호응 확인, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### network-analysis
- Changed the noun-ending restoration rule to a grammar writing rule that covers restoration, agreement and parallelism (restoration with the omitted particles, predicate, subject and ending, agreement of the predicate with the subject, object and adverbials, the same grammatical form for items at the same level and joined parts, and '및' preferred by report convention) (#115)

* 명사형 종결 문장의 복원 규칙을 복원, 호응, 병렬을 다루는 문법 작성 규칙으로 변경 (생략된 조사, 서술어, 주어, 종결 어미의 복원, 서술어와 주어, 목적어, 부사어의 호응, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### pref-architect
- Changed the grammar check of the write-standard and code-standard modules that restores a Korean noun-ending sentence to a three-step grammar check that runs restoration, agreement and parallelism in order (restoring the omitted particles, predicate and subject, reading the predicate with each sentence part, and giving items at the same level and joined parts the same grammatical form, with '및' preferred by report convention) (#115)
- Changed the grammar check of the code-standard module to apply to natural-language sentences of text other than code (#115)
- Changed the metadata version of the skill from 1.8 to 1.9, with the generator-version of the write-standard and code-standard modules set to 1.9 (#115)

* write-standard와 code-standard 모듈의 명사형 종결 문장의 평서문 복원 점검을 복원, 호응, 병렬 순서의 3단계 문법 점검으로 변경 (생략된 조사, 서술어, 주어의 복원, 서술어와 각 성분의 호응 확인, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)
* code-standard 모듈의 문법 점검 대상을 코드 외 텍스트의 자연어 문장으로 변경 (#115)
* 스킬의 metadata version을 1.8에서 1.9로 변경 (write-standard와 code-standard 모듈의 generator-version은 1.9로 일치) (#115)

### project-plan
- Changed the noun-ending restoration rule to a grammar writing rule that covers restoration, agreement and parallelism (restoration with the omitted particles, predicate, subject and ending, agreement of the predicate with the subject, object and adverbials, the same grammatical form for items at the same level and joined parts, and '및' preferred by report convention) (#115)

* 명사형 종결 문장의 복원 규칙을 복원, 호응, 병렬을 다루는 문법 작성 규칙으로 변경 (생략된 조사, 서술어, 주어, 종결 어미의 복원, 서술어와 주어, 목적어, 부사어의 호응, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### rfp-strategy
- Added a grammar writing rule that covers restoration, agreement and parallelism (sentences that restore to natural, complete sentences when the omitted particles, predicate and subject are added, predicates that agree with the subject, object and adverbials, the same grammatical form for items at the same level and joined parts, and '및' preferred by report convention) (#115)

* 복원, 호응, 병렬을 다루는 문법 작성 규칙 추가 (생략된 조사, 서술어, 주어를 추가했을 때 자연스러운 완전한 문장으로 복원되는 문장 작성, 서술어와 주어, 목적어, 부사어의 호응, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### skill-forge
- Added a grammar writing rule for skill instruction sentences that covers restoration, agreement and parallelism (sentences that restore to natural, complete sentences when the omitted particles, predicate and subject are added, predicates that agree with the subject, object and adverbials, and the same grammatical form for items at the same level and joined parts) (#115)

* 스킬 지시 문장의 복원, 호응, 병렬을 다루는 문법 작성 규칙 추가 (생략된 조사, 서술어, 주어를 추가했을 때 자연스러운 완전한 문장으로 복원되는 문장 작성, 서술어와 주어, 목적어, 부사어의 호응, 같은 계층 항목과 접속 성분의 문법 형태 통일) (#115)

### slop-proof
- Changed the grammar check that restores a Korean noun-ending sentence to a three-step grammar check that runs restoration, agreement and parallelism in order (restoring the omitted particles, predicate and subject, reading the predicate with each sentence part, and giving items at the same level and joined parts the same grammatical form, with '및' preferred by report convention) (#115)

* 명사형 종결 문장의 평서문 복원 점검을 복원, 호응, 병렬 순서의 3단계 문법 점검으로 변경 (생략된 조사, 서술어, 주어의 복원, 서술어와 각 성분의 호응 확인, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### strategy-builder
- Changed the noun-ending restoration rule to a grammar writing rule that covers restoration, agreement and parallelism (restoration with the omitted particles, predicate, subject and ending, agreement of the predicate with the subject, object and adverbials, the same grammatical form for items at the same level and joined parts, and '및' preferred by report convention) (#115)

* 명사형 종결 문장의 복원 규칙을 복원, 호응, 병렬을 다루는 문법 작성 규칙으로 변경 (생략된 조사, 서술어, 주어, 종결 어미의 복원, 서술어와 주어, 목적어, 부사어의 호응, 같은 계층 항목과 접속 성분의 문법 형태 통일, 보고서 관행에 따른 '및' 우선 사용) (#115)

### think-review
- Added an output guardrail rule that defaults fixes and Apply output to affirmative sentences (a negative sentence lists actions to avoid, leaves the goal to the reader's guess and grows needlessly complex, and an affirmative sentence gives the reader an attainable goal directly) (#116)
- Changed the task routing from three task types (thinking check, document review, both) to a scope taken from the request wording (the same base check and lens selection for a target given in chat and a target given as a document) (#117)
- Changed the document review procedure references/review-procedure.md to the cross-check lens references/crosscheck.md (selected by signal like the other lenses) (#117)
- Changed the diagnosis output to one format for findings from the thinking and from the document (overall, findings table with severity, items needing confirmation, with the limit of three to five findings replaced by severity order, merging of problems that share a root and a short form for minor items) (#117)
- Changed the lens signals from defects found in the target to content of the target (a proposal to start a project selects the plan lens even when the plan has no missing item) (#118)
- Changed the condition for finishing without a lens from a base check judged sufficient to a target that contains nothing listed in the lens table (lenses picked while deciding the task and read after the base check) (#118)
- Changed the first-principles base check in SKILL.md to the first-principles lens references/first-principles.md (one of ten lenses picked by signal, applied to any plan and to an idea, design, structure, vision or goal, with a check on conclusions that rest on likeness to leading cases and models) (#119)
- Changed SKILL.md to hold only lens selection and the result format (every task picks the lenses whose signals the target matches and reads each lens file in full before checking) (#119)
- Changed the severity labels and the plan lens grades to high, medium, low (severity from critical, major, minor, and the plan lens grade renamed to work needed, with high for the most work needed) (#119)
- Changed the findings column from a fix to an improvement (overall line stating whether the conclusion holds on its current evidence and the first point to improve) (#119)
- Removed the rules that limited web search to a user request (#119)
- Added an output principle that counterexamples, paradoxes and opposing logic are not tacked onto claims and reasoning as a needless list (#119)
- Fixed the novelty lens bar to a difference of 10 times or more over the existing option (correction of Korean wording that read as a single-digit difference) (#120)
- Changed the English edition rules to state what the Korean edition states (affirmative rules in place of "do not" rules in SKILL.md and the ten lenses, stopping rules that name those who carry out the target, and False compromise in place of Fake compromise) (#120)
- Changed the Korean name of wishful thinking to 희망적 관측 (#120)
- Changed the output type of a review request that names a way of thinking from Apply to diagnosis (findings in the format of the named lens, and Apply narrowed to writing and revising requests) (#121)

* 개선안과 반영 결과물의 긍정문 위주 작성 규칙을 출력 가드레일에 추가 (회피할 행동을 나열하는 부정문의 목표 추론 부담과 불필요한 복잡성, 도달 가능한 목표를 독자에게 직접 제시하는 긍정문의 효과) (#116)
* 사고 검증, 문서 검토, 둘 다의 작업 구분을 요청 문장의 범위 지정 여부에 따른 구분으로 변경 (대화로 받은 대상과 문서로 받은 대상에 같은 기본 점검과 렌즈 선택 적용) (#117)
* 문서 검토 절차 references/review-procedure.md를 대조 렌즈 references/crosscheck.md로 변경 (다른 렌즈와 같은 신호 규칙으로 선택) (#117)
* 진단 결과 형식을 생각과 문서의 발견 사항을 함께 기록하는 단일 형식으로 변경 (총평, 심각도가 있는 발견 사항 표, 확인이 필요한 사항으로 구성, 발견 사항 3-5개 제한을 심각도 순서, 같은 근본 지점의 병합, 경미 항목 축약으로 대체) (#117)
* 렌즈 선택 신호를 대상의 결함에서 대상에 담긴 내용으로 변경 (사업의 신규 제안이 있으면 빠진 항목이 없어도 기획 렌즈 선택) (#118)
* 렌즈 없이 마치는 조건을 기본 점검의 충분 여부에서 렌즈 표에 해당하는 내용의 부재로 변경 (작업 판별 단계의 렌즈 선택, 기본 점검 뒤의 렌즈 읽기) (#118)
* SKILL.md의 제1원칙 기본 점검을 제1원칙 렌즈 references/first-principles.md로 변경 (신호로 선택하는 10개 렌즈 중 하나, 모든 기획과 아이디어, 설계, 구조, 비전, 목표에 적용, 선도 사례 및 모델과의 유사성에 근거한 결론의 점검 포함) (#119)
* SKILL.md의 구성을 렌즈 선택 방법과 결과 형식으로 변경 (모든 작업에서 신호에 해당하는 렌즈를 선택하여 렌즈 파일 전체를 읽은 뒤 점검) (#119)
* 심각도 표기와 기획 렌즈의 등급 표기를 상, 중, 하로 변경 (심각도는 치명, 중요, 경미에서 변경, 기획 렌즈의 등급은 보완 필요도로 명칭 변경, 상은 보완이 가장 많이 필요한 상태) (#119)
* 발견 사항 표의 수정안 열을 개선안 열로 변경 (총평은 현재 근거에 따른 결론의 성립 여부와 가장 먼저 보완할 지점을 서술) (#119)
* 웹 검색을 사용자 요청 시로 제한하는 규칙 삭제 (#119)
* 반례, 역설, 반대 논리를 주장과 논리에 불필요하게 덧붙여 나열하지 않는 출력 원칙 추가 (#119)
* 새로움 렌즈의 격차 기준을 기존 대안보다 10배 이상 나은 차이로 수정 (한 자릿수 차이로 읽히던 한국어 표기의 정정) (#120)
* 영어판 규칙을 한국어판과 같은 내용으로 변경 (SKILL.md와 10개 렌즈의 "do not" 규칙을 긍정형 규칙으로 전환, 추적 종료 기준에 원안의 추진 주체 명시, Fake compromise를 False compromise로 변경) (#120)
* 희망적 사고의 한국어 명칭을 희망적 관측으로 변경 (#120)
* 사고방식을 지정한 검토 요청의 결과 형태를 반영에서 진단으로 변경 (지정한 렌즈의 결과 형식에 따른 발견 사항 작성, 반영의 적용 대상을 작성 및 수정 요청으로 축소) (#121)

### think-review-lite
- Added an output principle that defaults fix directions, rewritten examples and text written with a lens to affirmative sentences (a negative sentence lists actions to avoid, leaves the goal to the reader's guess and grows needlessly complex, and an affirmative sentence gives the reader an attainable goal directly) (#116)
- Changed the three request types (thinking check, document review, combined check) to open scope and user-set scope (one lens selection rule for content, reasoning and document lenses) (#117)
- Removed the limit of three added lenses (#117)
- Removed the condition that adds a lens only when the base check cannot settle its question (every lens whose signal the target shows is added) (#118)
- Changed the first-principles base check to the First principles lens under the reasoning lenses (picked by signal like the other lenses, applied to a plan and to an idea, design, structure, vision or goal) (#119)
- Changed the severity labels and the plan lens classification to high, medium, low (severity from critical, major, minor, and the plan lens classification from met, partly met, not met to work needed) (#119)
- Changed the fix direction column to a direction for improvement (#119)
- Changed the fallacy and bias names to those of the think-review argument lens (groups matched to its sections, a separate circular reasoning row, and 희망적 관측 for wishful thinking in the Korean edition) (#120)
- Changed the English edition rules to state what the Korean edition states (affirmative rules in place of "do not" rules) (#120)
- Fixed the English description length to 1018 characters to pass the 1024-character limit of skill validation (#120)

* 수정 방향, 수정 예시, 관점을 적용한 결과물의 긍정문 위주 작성 규칙을 출력 원칙에 추가 (회피할 행동을 나열하는 부정문의 목표 추론 부담과 불필요한 복잡성, 도달 가능한 목표를 독자에게 직접 제시하는 긍정문의 효과) (#116)
* 사고 검증, 문서 검토, 통합 점검의 요청 구분을 범위를 정하지 않은 요청과 범위를 정한 요청의 구분으로 변경 (내용 관점, 추론 관점, 문서 관점에 같은 선택 규칙 적용) (#117)
* 추가 관점의 3개 상한 삭제 (#117)
* 기본 점검만으로 확인을 끝내기 어려운 관점만 더하는 조건 삭제 (대상에 적용 신호가 있는 관점을 모두 추가) (#118)
* 제1원칙 기본 점검을 추론 관점의 제1원칙 관점으로 변경 (다른 관점과 같이 적용 신호로 선택, 기획과 아이디어, 설계, 구조, 비전, 목표에 적용) (#119)
* 심각도 표기와 기획 관점의 분류 표기를 상, 중, 하로 변경 (심각도는 치명, 주요, 경미에서 변경, 기획 관점의 분류는 충족, 부분 충족, 미충족에서 보완 필요도로 변경) (#119)
* 보완 사항 표의 수정 방향 열을 개선 방향 열로 변경 (#119)
* 오류와 편향 명칭을 think-review 논증 렌즈의 명칭으로 변경 (논증 렌즈의 절 구성에 맞춘 구분, 순환 논증 행 분리, 한국어판의 희망적 관측 명칭 포함) (#120)
* 영어판 규칙을 한국어판과 같은 내용으로 변경 ("do not" 규칙을 긍정형 규칙으로 전환) (#120)
* 영어판 description의 길이를 1018자로 수정 (스킬 검증의 1024자 상한 충족) (#120)

## 2026-11-28

### biz-code-style
- Added a grammar check that restores a Korean noun-ending sentence to a declarative sentence with the omitted particles and the ending in place (rewriting of sentences that do not restore naturally or that change meaning) (#107)
- Added a step that reviews outward-facing text of automated work, such as commit messages, PR messages, posts, and emails, as a Markdown draft before publishing (check of reader needs, safe disclosure, and the skill rules, with questions to the user on ambiguous points) (#108)
- Added 판정, 짝, 통찰력 used as praise, 꽤 and 미친 듯이 to the non-preferred words (#109)
- Added usage conditions for 경로, 구조적, 실무적 and 감각 (경로 only for a physical or logical path whose existence is clearly confirmed) (#109)
- Added calques of English predicates such as -로 기능한다, 방어 가능하다, 회귀가 발생 and 버그를 닫다 to the translationese patterns (#109)
- Added "A라기보다 B" and recasting the other person's words before correcting them to contrast framing (#109)
- Added middle dots that are not part of official names to the symbol rules (#109)
- Added unfounded praise, post-hoc excuses and unfounded progress reports to the meta-commentary rules (#109)
- Added a rule that states results the writer ran and checked as settled (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)
- Added 쓰다 and 잇다 to the non-preferred words, replaced with formal words such as 사용, 작성 and 연계 (#111)
- Added a rule that replaces words whose double consonant (ㄲ, ㄸ, ㅃ, ㅆ, ㅉ) gives a strong colloquial tone, such as 뽑다, 쓰다 and 짝, with formal words of the same meaning (#111)
- Changed the scope of the double-consonant rule to vocabulary words, keeping tense and grammar forms such as 하였음 and 있음 as they are (#112)

* 명사형 종결 문장을 생략된 조사와 종결 어미를 갖춘 평서문으로 복원하는 문법 점검 추가 (자연스럽게 복원되지 않거나 의미가 달라지는 문장의 재작성) (#107)
* 자동화 작업에서 커밋 메시지, PR 메시지, 게시글, 메일 등 외부에 게시하는 글을 마크다운 초안으로 먼저 검토하는 단계 추가 (외부 독자에게 필요한 내용, 공개해도 안전한 정보, 스킬 규칙 반영 여부의 점검과 모호한 지점의 사용자 질의) (#108)
* 비선호 어휘에 판정, 짝, 칭찬 용도의 통찰력, 꽤, 미친 듯이 추가 (#109)
* 경로, 구조적, 실무적, 감각의 사용 조건 추가 (경로는 실제로 존재함이 명백히 확인된 물리적, 논리적 길에 한정) (#109)
* 번역투 유형에 -로 기능한다, 방어 가능하다, 회귀가 발생, 버그를 닫다 등 영어 서술어 직역 추가 (#109)
* 대비 강조 유형에 A라기보다 B와 상대 발언을 단순화한 뒤 바로잡는 형태 추가 (#109)
* 기호 기준에 공식 명칭이 아닌 가운뎃점 추가 (#109)
* 메타 서술 기준에 근거 없는 칭찬, 사후 해명, 근거 없는 진행 보고 추가 (#109)
* 직접 실행하고 확인한 결과를 확정해서 쓰는 규칙 추가 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)
* 비선호 어휘에 쓰다, 잇다 추가 (사용, 작성, 연계 등 격식 어휘로 대체) (#111)
* 쌍자음(ㄲ, ㄸ, ㅃ, ㅆ, ㅉ)이 들어 구어 어감이 강한 어휘(뽑다, 쓰다, 짝 등)를 같은 뜻의 격식 어휘로 대체하는 규칙 추가 (#111)
* 쌍자음 규칙의 적용 대상을 낱말 자체에 쌍자음이 든 어휘로 변경 (하였음, 있음 등 시제와 문법 표현은 그대로 사용) (#112)

### biz-code-style-lite
- Added a grammar check that restores a Korean noun-ending sentence to a declarative sentence with the omitted particles and the ending in place (rewriting of sentences that do not restore naturally or that change meaning) (#107)
- Added a step that reviews outward-facing text of automated work, such as commit messages, PR messages, posts, and emails, as a Markdown draft before publishing (check of reader needs, safe disclosure, and the skill rules, with questions to the user on ambiguous points) (#108)
- Added 판정, 짝, 통찰력 used as praise, 꽤 and 미친 듯이 to the non-preferred words (#109)
- Added calques of English predicates such as -로 기능한다, 방어 가능하다, 회귀가 발생 and 버그를 닫다 to the translationese patterns (#109)
- Added a rule that states results the writer ran and checked as settled (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)
- Added 쓰다 and 잇다 to the non-preferred words, replaced with formal words such as 사용, 작성 and 연계 (#111)
- Added a rule that replaces words whose double consonant (ㄲ, ㄸ, ㅃ, ㅆ, ㅉ) gives a strong colloquial tone, such as 뽑다, 쓰다 and 짝, with formal words of the same meaning (#111)
- Changed the scope of the double-consonant rule to vocabulary words, keeping tense and grammar forms such as 하였음 and 있음 as they are (#112)

* 명사형 종결 문장을 생략된 조사와 종결 어미를 갖춘 평서문으로 복원하는 문법 점검 추가 (자연스럽게 복원되지 않거나 의미가 달라지는 문장의 재작성) (#107)
* 자동화 작업에서 커밋 메시지, PR 메시지, 게시글, 메일 등 외부에 게시하는 글을 마크다운 초안으로 먼저 검토하는 단계 추가 (외부 독자에게 필요한 내용, 공개해도 안전한 정보, 스킬 규칙 반영 여부의 점검과 모호한 지점의 사용자 질의) (#108)
* 비선호 어휘에 판정, 짝, 칭찬 용도의 통찰력, 꽤, 미친 듯이 추가 (#109)
* 번역투 유형에 -로 기능한다, 방어 가능하다, 회귀가 발생, 버그를 닫다 등 영어 서술어 직역 추가 (#109)
* 직접 실행하고 확인한 결과를 확정해서 쓰는 규칙 추가 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)
* 비선호 어휘에 쓰다, 잇다 추가 (사용, 작성, 연계 등 격식 어휘로 대체) (#111)
* 쌍자음(ㄲ, ㄸ, ㅃ, ㅆ, ㅉ)이 들어 구어 어감이 강한 어휘(뽑다, 쓰다, 짝 등)를 같은 뜻의 격식 어휘로 대체하는 규칙 추가 (#111)
* 쌍자음 규칙의 적용 대상을 낱말 자체에 쌍자음이 든 어휘로 변경 (하였음, 있음 등 시제와 문법 표현은 그대로 사용) (#112)

### clear-comm
- Added 판정, 경로, 짝, 꽤 and 미친 듯이 to the expressions to avoid (#109)
- Added calques of English predicates to the translationese rules (#109)
- Added generic empathy lines and post-hoc excuses to the expressions to avoid (#109)
- Added a rule that keeps one speech level in a polite message (#109)
- Added middle dots that are not part of official names to the symbol rules (#109)

* 지양할 표현에 판정, 경로, 짝, 꽤, 미친 듯이 추가 (#109)
* 번역투 기준에 영어 서술어 직역 추가 (#109)
* 지양할 표현에 범용 공감 문구와 사후 해명 추가 (#109)
* 존댓말 글의 높임 등급을 하나로 유지하는 규칙 추가 (#109)
* 기호 기준에 공식 명칭이 아닌 가운뎃점 추가 (#109)

### digest
- Added a rule to write each Korean noun-ending sentence so that it restores to a natural declarative sentence with the same meaning when the omitted particles and the ending are added (#107)
- Added stock predicates such as serves as, and in Korean translations calques of English predicates and 판정, to the writing-style rules (#109)

* 명사형 종결 문장이 생략된 조사와 종결 어미를 갖추었을 때 의미가 같은 자연스러운 평서문으로 복원되도록 작성하는 규칙 추가 (#107)
* 작성 문체 기준에 영어 서술어 직역과 판정 추가 (번역본 포함) (#109)

### environment-analysis
- Added a grammar check that restores a Korean noun-ending sentence to a declarative sentence with the omitted particles and the ending in place (rewriting of sentences that do not restore naturally or that change meaning) (#107)
- Added calques of English predicates and unrequested caveats to the expressions to avoid (#109)
- Changed the internal capability wording to VRIO 진단 and the Five Forces wording to 5-Forces 분석 (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 명사형 종결 문장을 생략된 조사와 종결 어미를 갖춘 평서문으로 복원하는 문법 점검 추가 (자연스럽게 복원되지 않거나 의미가 달라지는 문장의 재작성) (#107)
* 지양할 표현에 영어 서술어 직역과 요청하지 않은 단서 추가 (#109)
* 내부역량 표기를 VRIO 진단으로, 경쟁강도 표기를 5-Forces 분석으로 변경 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### environment-analysis-lite
- Added a grammar check that restores a Korean noun-ending sentence to a declarative sentence with the omitted particles and the ending in place (rewriting of sentences that do not restore naturally or that change meaning) (#107)
- Added calques of English predicates and unrequested caveats to the expressions to avoid (#109)
- Changed the internal capability wording to VRIO 진단 and the Five Forces wording to 5-Forces 분석 (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 명사형 종결 문장을 생략된 조사와 종결 어미를 갖춘 평서문으로 복원하는 문법 점검 추가 (자연스럽게 복원되지 않거나 의미가 달라지는 문장의 재작성) (#107)
* 지양할 표현에 영어 서술어 직역과 요청하지 않은 단서 추가 (#109)
* 내부역량 표기를 VRIO 진단으로, 경쟁강도 표기를 5-Forces 분석으로 변경 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### five-forces
- Changed the Five Forces wording from 평가 to 분석 (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 경쟁강도 표기를 평가에서 분석으로 변경 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### grand-viz-style
- Added a rule to write each Korean noun-ending sentence of slide text so that it restores to a natural declarative sentence with the same meaning when the omitted particles and the ending are added (#107)

* 장표 문구의 명사형 종결 문장이 생략된 조사와 종결 어미를 갖추었을 때 의미가 같은 자연스러운 평서문으로 복원되도록 작성하는 규칙 추가 (#107)

### logical-write
- Added a grammar check that restores a Korean noun-ending sentence to a declarative sentence with the omitted particles and the ending in place (rewriting of sentences that do not restore naturally or that change meaning) (#107)
- Added 판정, 짝, 통찰력 used as praise, 꽤 and 미친 듯이 to the non-preferred words (#109)
- Added usage conditions for 경로, 구조적, 실무적 and 감각 (경로 only for a physical or logical path whose existence is clearly confirmed) (#109)
- Added calques of English predicates such as -로 기능한다, 방어 가능하다, 회귀가 발생 and 버그를 닫다 to the translationese patterns (#109)
- Added a rule that keeps the established Korean spelling of proper nouns (#109)
- Added "A라기보다 B" and recasting the other person's words before correcting them to contrast framing (#109)
- Added unfounded praise and rankings, generic empathy lines, post-hoc excuses, unfounded progress reports and unrequested caveats to the meta-commentary types (#109)
- Added conclusion reversal by a new criterion and hedging of verified results to conclusion avoidance (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)
- Added 쓰다 and 잇다 to the non-preferred words, replaced with formal words such as 사용, 작성 and 연계 (#111)
- Added a rule that replaces words whose double consonant (ㄲ, ㄸ, ㅃ, ㅆ, ㅉ) gives a strong colloquial tone, such as 뽑다, 쓰다 and 짝, with formal words of the same meaning (#111)
- Changed the scope of the double-consonant rule to vocabulary words, keeping tense and grammar forms such as 하였음 and 있음 as they are (#112)
- Added a mode label above each version of the sentence-mode example (단문 모드 and 연결 모드 in the Korean edition, Strict mode and Flow mode in the English edition) (#113)

* 명사형 종결 문장을 생략된 조사와 종결 어미를 갖춘 평서문으로 복원하는 문법 점검 추가 (자연스럽게 복원되지 않거나 의미가 달라지는 문장의 재작성) (#107)
* 비선호 어휘에 판정, 짝, 칭찬 용도의 통찰력, 꽤, 미친 듯이 추가 (#109)
* 경로, 구조적, 실무적, 감각의 사용 조건 추가 (경로는 실제로 존재함이 명백히 확인된 물리적, 논리적 길에 한정) (#109)
* 번역투 유형에 -로 기능한다, 방어 가능하다, 회귀가 발생, 버그를 닫다 등 영어 서술어 직역 추가 (#109)
* 고유명사의 정착된 한글 표기를 유지하는 규칙 추가 (#109)
* 대비 강조 유형에 A라기보다 B와 상대 발언을 단순화한 뒤 바로잡는 형태 추가 (#109)
* 메타 서술 유형에 근거 없는 칭찬과 순위 평가, 범용 공감 문구, 사후 해명, 근거 없는 진행 보고, 요청하지 않은 단서 추가 (#109)
* 결론 회피 유형에 새 기준에 따른 결론 번복과 확인 사실 유보 추가 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)
* 비선호 어휘에 쓰다, 잇다 추가 (사용, 작성, 연계 등 격식 어휘로 대체) (#111)
* 쌍자음(ㄲ, ㄸ, ㅃ, ㅆ, ㅉ)이 들어 구어 어감이 강한 어휘(뽑다, 쓰다, 짝 등)를 같은 뜻의 격식 어휘로 대체하는 규칙 추가 (#111)
* 쌍자음 규칙의 적용 대상을 낱말 자체에 쌍자음이 든 어휘로 변경 (하였음, 있음 등 시제와 문법 표현은 그대로 사용) (#112)
* 문장 모드 예시문마다 해당 모드 이름 표기 추가 (한국어판은 단문 모드 및 연결 모드, 영어판은 Strict mode 및 Flow mode) (#113)

### logical-write-lite
- Added a grammar check that restores a Korean noun-ending sentence to a declarative sentence with the omitted particles and the ending in place (rewriting of sentences that do not restore naturally or that change meaning) (#107)
- Added 판정, 짝, 통찰력 used as praise, 꽤 and 미친 듯이 to the non-preferred words (#109)
- Added usage conditions for 경로, 구조적, 실무적 and 감각 (경로 only for a physical or logical path whose existence is clearly confirmed) (#109)
- Added calques of English predicates such as -로 기능한다, 방어 가능하다, 회귀가 발생 and 버그를 닫다 to the translationese patterns (#109)
- Added "A라기보다 B" and recasting the other person's words before correcting them to contrast framing (#109)
- Added praise and excuses, and conclusion reversal, to the expression patterns (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)
- Added 쓰다 and 잇다 to the non-preferred words, replaced with formal words such as 사용, 작성 and 연계 (#111)
- Added a rule that replaces words whose double consonant (ㄲ, ㄸ, ㅃ, ㅆ, ㅉ) gives a strong colloquial tone, such as 뽑다, 쓰다 and 짝, with formal words of the same meaning (#111)
- Changed the scope of the double-consonant rule to vocabulary words, keeping tense and grammar forms such as 하였음 and 있음 as they are (#112)

* 명사형 종결 문장을 생략된 조사와 종결 어미를 갖춘 평서문으로 복원하는 문법 점검 추가 (자연스럽게 복원되지 않거나 의미가 달라지는 문장의 재작성) (#107)
* 비선호 어휘에 판정, 짝, 칭찬 용도의 통찰력, 꽤, 미친 듯이 추가 (#109)
* 경로, 구조적, 실무적, 감각의 사용 조건 추가 (경로는 실제로 존재함이 명백히 확인된 물리적, 논리적 길에 한정) (#109)
* 번역투 유형에 -로 기능한다, 방어 가능하다, 회귀가 발생, 버그를 닫다 등 영어 서술어 직역 추가 (#109)
* 대비 강조 유형에 A라기보다 B와 상대 발언을 단순화한 뒤 바로잡는 형태 추가 (#109)
* 표현 패턴에 칭찬과 해명, 결론 번복 추가 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)
* 비선호 어휘에 쓰다, 잇다 추가 (사용, 작성, 연계 등 격식 어휘로 대체) (#111)
* 쌍자음(ㄲ, ㄸ, ㅃ, ㅆ, ㅉ)이 들어 구어 어감이 강한 어휘(뽑다, 쓰다, 짝 등)를 같은 뜻의 격식 어휘로 대체하는 규칙 추가 (#111)
* 쌍자음 규칙의 적용 대상을 낱말 자체에 쌍자음이 든 어휘로 변경 (하였음, 있음 등 시제와 문법 표현은 그대로 사용) (#112)

### long-task-ledger
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### network-analysis
- Added a rule to write each Korean noun-ending sentence of the report so that it restores to a natural declarative sentence with the same meaning when the omitted particles and the ending are added (#107)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 보고서의 명사형 종결 문장이 생략된 조사와 종결 어미를 갖추었을 때 의미가 같은 자연스러운 평서문으로 복원되도록 작성하는 규칙 추가 (#107)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### network-analysis-lite
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### no-meta-commentary
- Added unfounded praise and rankings, generic empathy lines, post-hoc excuses, unfounded progress reports and unrequested caveats to the meta-commentary types (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 메타 서술 유형에 근거 없는 칭찬과 순위 평가, 범용 공감 문구, 사후 해명, 근거 없는 진행 보고, 요청하지 않은 단서 추가 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### no-meta-commentary-lite
- Added unfounded praise and rankings, generic empathy lines, post-hoc excuses, unfounded progress reports and unrequested caveats to the meta-commentary types (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 메타 서술 유형에 근거 없는 칭찬과 순위 평가, 범용 공감 문구, 사후 해명, 근거 없는 진행 보고, 요청하지 않은 단서 추가 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### ontology-modeling
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### practical-calc
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### practical-stats
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### pref-architect
- Added a grammar check to the write-standard and code-standard modules that restores a Korean noun-ending sentence to a declarative sentence with the omitted particles and the ending in place (rewriting of sentences that do not restore naturally or that change meaning) (#107)
- Changed the metadata version of the skill and the generator-version of the bundled modules from 1.3 to 1.4 (#107)
- Added a step to the code-standard module that reviews outward-facing text of automated work, such as commit messages, PR messages, posts, and emails, as a Markdown draft before publishing (check of reader needs, safe disclosure, and the module rules, with questions to the user on ambiguous points) (#108)
- Changed the metadata version of the skill and the generator-version of the bundled modules from 1.4 to 1.5 (#108)
- Added the new slop rules to the write-standard module (words to avoid, calques of English predicates, proper nouns, praise and excuses, one conclusion under the user's criteria) (#109)
- Changed the metadata version of the skill and the generator-version of the write-standard, code-standard and staged-work modules from 1.5 to 1.6 (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)
- Added 쓰다 and 잇다 to the words to replace in the write-standard module, replaced with formal words such as 사용, 작성 and 연계 (#111)
- Added a rule to the write-standard module that replaces words whose double consonant (ㄲ, ㄸ, ㅃ, ㅆ, ㅉ) gives a strong colloquial tone, such as 뽑다, 쓰다 and 짝, with formal words of the same meaning (#111)
- Changed the metadata version of the skill and the generator-version of the write-standard module from 1.6 to 1.7 (#111)
- Changed the scope of the double-consonant rule of the write-standard module to vocabulary words, keeping tense and grammar forms such as 하였음 and 있음 as they are (#112)
- Changed the metadata version of the skill and the generator-version of the write-standard module from 1.7 to 1.8 (#112)

* write-standard와 code-standard 모듈에 명사형 종결 문장을 생략된 조사와 종결 어미를 갖춘 평서문으로 복원하는 문법 점검 추가 (자연스럽게 복원되지 않거나 의미가 달라지는 문장의 재작성) (#107)
* 스킬의 metadata version과 동봉 모듈의 generator-version을 1.3에서 1.4로 변경 (#107)
* code-standard 모듈에 자동화 작업에서 커밋 메시지, PR 메시지, 게시글, 메일 등 외부에 게시하는 글을 마크다운 초안으로 먼저 검토하는 단계 추가 (외부 독자에게 필요한 내용, 공개해도 안전한 정보, 모듈 규칙 반영 여부의 점검과 모호한 지점의 사용자 질의) (#108)
* 스킬의 metadata version과 동봉 모듈의 generator-version을 1.4에서 1.5로 변경 (#108)
* write-standard 모듈에 신규 슬롭 규칙 추가 (피하는 말, 영어 서술어 직역, 고유명사 표기, 칭찬과 해명, 사용자 기준의 단일 결론) (#109)
* 스킬의 metadata version과 write-standard, code-standard, staged-work 모듈의 generator-version을 1.5에서 1.6으로 변경 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)
* write-standard 모듈의 바꾸는 말에 쓰다, 잇다 추가 (사용, 작성, 연계 등 격식 어휘로 대체) (#111)
* write-standard 모듈에 쌍자음(ㄲ, ㄸ, ㅃ, ㅆ, ㅉ)이 들어 구어 어감이 강한 어휘(뽑다, 쓰다, 짝 등)를 같은 뜻의 격식 어휘로 대체하는 규칙 추가 (#111)
* 스킬의 metadata version과 write-standard 모듈의 generator-version을 1.6에서 1.7로 변경 (#111)
* write-standard 모듈의 쌍자음 규칙의 적용 대상을 낱말 자체에 쌍자음이 든 어휘로 변경 (하였음, 있음 등 시제와 문법 표현은 그대로 사용) (#112)
* 스킬의 metadata version과 write-standard 모듈의 generator-version을 1.7에서 1.8로 변경 (#112)

### project-plan
- Added a rule to write each Korean noun-ending sentence of the overview body so that it restores to a natural declarative sentence with the same meaning when the omitted particles and the ending are added (#107)
- Renamed 승계 분류 in the previous plan comparison table to 처리 방향 분류 (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 오버뷰 본문의 명사형 종결 문장이 생략된 조사와 종결 어미를 갖추었을 때 의미가 같은 자연스러운 평서문으로 복원되도록 작성하는 규칙 추가 (#107)
* 기존 계획 대조표의 승계 분류 명칭을 처리 방향 분류로 변경 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### rfp-strategy
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### skill-forge
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### slop-proof
- Added a grammar check that restores a Korean noun-ending sentence to a declarative sentence with the omitted particles and the ending in place (rewriting of sentences that do not restore naturally or that change meaning) (#107)
- Added 판정, 짝, 통찰력 used as praise, 꽤 and 미친 듯이 to the non-preferred words (#109)
- Added usage conditions for 경로, 구조적, 실무적 and 감각 (경로 only for a physical or logical path whose existence is clearly confirmed) (#109)
- Added calques of English predicates such as -로 기능한다, 방어 가능하다, 회귀가 발생 and 버그를 닫다 to the translationese patterns (#109)
- Added a rule that keeps the established Korean spelling of proper nouns (#109)
- Added "A라기보다 B" and recasting the other person's words before correcting them to contrast framing (#109)
- Added middle dots that are not part of official names to the symbol rules (#109)
- Added unfounded praise and rankings, generic empathy lines, post-hoc excuses, unfounded progress reports and unrequested caveats to the meta-commentary types (#109)
- Added conclusion reversal by a new criterion and hedging of verified results to conclusion avoidance (#109)
- Added 쓰다 and 잇다 to the non-preferred words, replaced with formal words such as 사용, 작성 and 연계 (#111)
- Added a rule that replaces words whose double consonant (ㄲ, ㄸ, ㅃ, ㅆ, ㅉ) gives a strong colloquial tone, such as 뽑다, 쓰다 and 짝, with formal words of the same meaning (#111)
- Changed the scope of the double-consonant rule to vocabulary words, keeping tense and grammar forms such as 하였음 and 있음 as they are (#112)

* 명사형 종결 문장을 생략된 조사와 종결 어미를 갖춘 평서문으로 복원하는 문법 점검 추가 (자연스럽게 복원되지 않거나 의미가 달라지는 문장의 재작성) (#107)
* 비선호 어휘에 판정, 짝, 칭찬 용도의 통찰력, 꽤, 미친 듯이 추가 (#109)
* 경로, 구조적, 실무적, 감각의 사용 조건 추가 (경로는 실제로 존재함이 명백히 확인된 물리적, 논리적 길에 한정) (#109)
* 번역투 유형에 -로 기능한다, 방어 가능하다, 회귀가 발생, 버그를 닫다 등 영어 서술어 직역 추가 (#109)
* 고유명사의 정착된 한글 표기를 유지하는 규칙 추가 (#109)
* 대비 강조 유형에 A라기보다 B와 상대 발언을 단순화한 뒤 바로잡는 형태 추가 (#109)
* 기호 기준에 공식 명칭이 아닌 가운뎃점 추가 (#109)
* 메타 서술 유형에 근거 없는 칭찬과 순위 평가, 범용 공감 문구, 사후 해명, 근거 없는 진행 보고, 요청하지 않은 단서 추가 (#109)
* 결론 회피 유형에 새 기준에 따른 결론 번복과 확인 사실 유보 추가 (#109)
* 비선호 어휘에 쓰다, 잇다 추가 (사용, 작성, 연계 등 격식 어휘로 대체) (#111)
* 쌍자음(ㄲ, ㄸ, ㅃ, ㅆ, ㅉ)이 들어 구어 어감이 강한 어휘(뽑다, 쓰다, 짝 등)를 같은 뜻의 격식 어휘로 대체하는 규칙 추가 (#111)
* 쌍자음 규칙의 적용 대상을 낱말 자체에 쌍자음이 든 어휘로 변경 (하였음, 있음 등 시제와 문법 표현은 그대로 사용) (#112)

### source-check
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### strategy-builder
- Added a rule to write each Korean noun-ending sentence so that it restores to a natural declarative sentence with the same meaning when the omitted particles and the ending are added (#107)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 명사형 종결 문장이 생략된 조사와 종결 어미를 갖추었을 때 의미가 같은 자연스러운 평서문으로 복원되도록 작성하는 규칙 추가 (#107)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### think-review
- Renamed the 등급 평가 step of the plan lens to 질문별 검토 (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 기획 관점의 등급 평가 단계 명칭을 질문별 검토로 변경 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### think-review-lite
- Renamed the outcome section from 평가 to 검토 결과 and the 평가표 to 검토표 (#109)
- Changed the wording of the instructions to name the actual act instead of stock words such as 판정, 평가 and 짝, keeping 평가 for institutional and established concepts (#109)

* 점검 결과 절의 명칭을 평가에서 검토 결과로, 평가표를 검토표로 변경 (#109)
* 판정, 평가, 짝 등 상투 어휘 대신 실제 행위를 나타내는 어휘로 지침 문구 변경 (제도 용어와 확립된 개념의 평가는 유지) (#109)

### tidy-grammar
- Added the tidy-grammar skill that checks and corrects grammar in Korean and English text, including the endings and particle omission of Korean outline-style (gaejosik) items (#110)
- Removed the '-까지' ending example from the passing cases of the itemized ending restoration test (#114)
- Changed the fix of the parallelism test to align the rest to the conventions of the document type or to the form the original uses most (#114)
- Changed the order of the joining words to '및' before '와/과' in the parallelism test, the object and predicate rule, and the particle table (#114)

* 한국어와 영어 글의 문법 교정 스킬 추가 (한국어 개조식 문장의 종결 형태와 조사 생략 범위 포함) (#110)
* 개조식 종결 복원 테스트의 통과 사례에서 '-까지' 종결 예시 삭제 (#114)
* 병렬 테스트의 수정 기준을 작업 중인 문서 종류의 관행이나 원문에서 많이 쓰인 형태로 변경 (#114)
* 병렬 테스트, 목적어와 서술어 규칙, 조사 표의 접속어 순서를 '및', '와/과' 순으로 변경 (#114)

### tidy-grammar-lite
- Added the lite edition of tidy-grammar, which holds SKILL.md and the three reference files of the full edition in a single SKILL.md (#110)
- Removed the '-까지' ending example from the passing cases of the itemized ending restoration test (#114)
- Changed the fix of the parallelism test to align the rest to the conventions of the document type or to the form the original uses most (#114)
- Changed the order of the joining words to '및' before '와/과' in the parallelism test, the object and predicate rule, and the particle table (#114)

* 정식판의 SKILL.md와 참조 파일 3개를 SKILL.md 하나에 담은 tidy-grammar 경량판 추가 (#110)
* 개조식 종결 복원 테스트의 통과 사례에서 '-까지' 종결 예시 삭제 (#114)
* 병렬 테스트의 수정 기준을 작업 중인 문서 종류의 관행이나 원문에서 많이 쓰인 형태로 변경 (#114)
* 병렬 테스트, 목적어와 서술어 규칙, 조사 표의 접속어 순서를 '및', '와/과' 순으로 변경 (#114)

## 2026-11-26

### biz-code-style
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### biz-code-style-lite
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### clear-comm
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### digest
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### environment-analysis
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### environment-analysis-lite
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### logical-write
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### logical-write-lite
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### network-analysis
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### no-meta-commentary
- Added a step to the subject test that reads a sentence about the work, actions, procedures and guidelines of individuals, organizations and society again with "the AI model" as its subject or modifier, and treats a sentence that reads more naturally than the original as meta-commentary (#106)

* 주어 테스트에 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 서술한 문장의 주어나 수식어 자리에 'AI 모델'을 넣어 다시 읽는 절차 추가 (원래 문장보다 자연스럽게 읽히는 문장의 메타적 서술 판별) (#106)

### no-meta-commentary-lite
- Added a step to the subject test that reads a sentence about the work, actions, procedures and guidelines of individuals, organizations and society again with "the AI model" as its subject or modifier, and treats a sentence that reads more naturally than the original as meta-commentary (#106)

* 주어 테스트에 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 서술한 문장의 주어나 수식어 자리에 'AI 모델'을 넣어 다시 읽는 절차 추가 (원래 문장보다 자연스럽게 읽히는 문장의 메타적 서술 판별) (#106)

### pref-architect
- Added a rule to the write-standard module that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)
- Changed the metadata version of the skill and the generator-version of the bundled modules from 1.2 to 1.3 (#106)

* write-standard 모듈에 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)
* 스킬의 metadata version과 동봉 모듈의 generator-version을 1.2에서 1.3으로 변경 (#106)

### project-plan
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### rfp-strategy
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

### slop-proof
- Added a formulaic rhetoric pattern for sentences that depict the work, actions, procedures and guidelines of individuals, organizations and society as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on), rewritten through the actor and the actual action (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 문장의 정형 수사 패턴 추가 (행위 주체와 실제 행위로 재작성) (#106)

### strategy-builder
- Added a rule that describes the work, actions, procedures and guidelines of individuals, organizations and society through the actor and the actual action, without depicting them as the workings of a computer, machine or software architecture (input, processing, output, pass, gate and so on) (#106)

* 개인, 조직, 사회의 업무, 행동, 절차, 지침 등을 행위 주체와 실제 행위로 서술하는 규칙 추가 (컴퓨터, 기계, 소프트웨어 구조의 작동 방식처럼 묘사한 서술의 방지) (#106)

## 2026-11-24

### biz-code-style
- Added a clarity check that asks "So what does it mean?" and "Why can you say that?" after a sentence, comment, prompt or similar text is written, and rewrites a sentence that cannot answer both questions right away (#100)
- Added a meta information check that puts "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of a sentence, and rewrites a sentence that still reads naturally with its meaning unchanged (#100)

* 문장, 주석, 프롬프트 등을 쓴 뒤 "그래서 무엇을 뜻하는가"와 "왜 그렇게 말할 수 있는가"를 되묻는 명료성 점검 추가 (두 질문에 바로 답하지 못하는 문장의 재작성) (#100)
* 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙여 메타 정보를 판별하는 점검 추가 (원래 뜻 그대로 읽히는 문장의 재작성) (#100)

### biz-code-style-lite
- Added a clarity check that asks "So what does it mean?" and "Why can you say that?" after a sentence, comment, prompt or similar text is written, and rewrites a sentence that cannot answer both questions right away (#100)
- Added a meta information check that puts "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of a sentence, and rewrites a sentence that still reads naturally with its meaning unchanged (#100)

* 문장, 주석, 프롬프트 등을 쓴 뒤 "그래서 무엇을 뜻하는가"와 "왜 그렇게 말할 수 있는가"를 되묻는 명료성 점검 추가 (두 질문에 바로 답하지 못하는 문장의 재작성) (#100)
* 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙여 메타 정보를 판별하는 점검 추가 (원래 뜻 그대로 읽히는 문장의 재작성) (#100)

### grand-viz-style
- Added a clarity check for slide copy that asks "So what does it mean?" and "Why can you say that?" after the copy is written, and rewrites copy that cannot answer both questions right away (#100)
- Added a check that puts "the maker", "to the maker", "the model that wrote the text", or "the AI provider" in front of slide copy, and rewrites copy that still reads naturally with its meaning unchanged as unneeded meta narration (#100)
- Changed the readability check for shapes that hold text to ask whether the text and copy are aligned to the vertical center (#101)
- Changed the verification from a single check to a loop that re-renders each fixed slide, rechecks every item from the start, and repeats until no defect remains (#102)
- Added a table rule that keeps a table's placement, alignment and spacing to neighboring shapes and text in harmony with the rest of the slide, because tables tend to look detached from their surroundings (#105)

* 장표 문구를 쓴 뒤 "그래서 무엇을 뜻하는가"와 "왜 그렇게 말할 수 있는가"를 되묻는 명료성 점검 추가 (두 질문에 바로 답하지 못하는 문구의 재작성) (#100)
* 문구 앞에 '작업자가', '작업자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙여 메타적 서술을 판별하는 점검 추가 (원래 뜻 그대로 읽히는 문구의 청중 관점 재작성) (#100)
* 글자를 담은 도형의 가독성 점검 항목을 글자 및 문구의 세로 기준 가운데 정렬 확인으로 변경 (#101)
* 검증 절차를 1회 점검에서 결함 해소 시점까지의 반복 점검으로 변경 (수정한 장표의 재렌더링과 전체 항목 재확인) (#102)
* 표의 배치와 정렬, 이웃한 도형과 글자까지의 간격을 장표의 다른 요소와 조화시키는 표 규칙 추가 (주변 요소와 동떨어져 보이기 쉬운 표의 보완) (#105)

### logical-write
- Added a clarity check below the pre-output checklist that asks "So what does it mean?" and "Why can you say that?" after a sentence is written, and rewrites a sentence that cannot answer both questions right away (#100)
- Added a step to the subject test that restores an omitted subject by putting "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of the sentence, and treats a sentence that still reads naturally with its meaning unchanged as meta commentary (#100)

* 산출 전 점검에 문장을 쓴 뒤 "그래서 무엇을 뜻하는가"와 "왜 그렇게 말할 수 있는가"를 되묻는 명료성 점검 추가 (두 질문에 바로 답하지 못하는 문장의 재작성) (#100)
* 주어 테스트에 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙이는 생략 주어 복원 절차 추가 (원래 뜻 그대로 읽히는 문장의 메타 서술 판정) (#100)

### logical-write-lite
- Added a clarity check below the pre-output checklist that asks "So what does it mean?" and "Why can you say that?" after a sentence is written, and rewrites a sentence that cannot answer both questions right away (#100)
- Added a step to the subject test that restores an omitted subject by putting "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of the sentence, and treats a sentence that still reads naturally with its meaning unchanged as meta commentary (#100)

* 산출 전 점검에 문장을 쓴 뒤 "그래서 무엇을 뜻하는가"와 "왜 그렇게 말할 수 있는가"를 되묻는 명료성 점검 추가 (두 질문에 바로 답하지 못하는 문장의 재작성) (#100)
* 주어 테스트에 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙이는 생략 주어 복원 절차 추가 (원래 뜻 그대로 읽히는 문장의 메타 서술 판정) (#100)

### no-meta-commentary
- Added a step to the subject test that restores an omitted subject by putting "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of the sentence, and treats a sentence that still reads naturally with its meaning unchanged as meta commentary (#100)

* 주어 테스트에 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙이는 생략 주어 복원 절차 추가 (원래 뜻 그대로 읽히는 문장의 메타 서술 판정) (#100)

### no-meta-commentary-lite
- Added a step to the subject test that restores an omitted subject by putting "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of the sentence, and treats a sentence that still reads naturally with its meaning unchanged as meta commentary (#100)

* 주어 테스트에 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙이는 생략 주어 복원 절차 추가 (원래 뜻 그대로 읽히는 문장의 메타 서술 판정) (#100)

### ontology-modeling
- Added a step to the subject test that restores an omitted subject by putting "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of the sentence, and treats a sentence that still reads naturally with its meaning unchanged as meta commentary (#100)

* 주어 테스트에 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙이는 생략 주어 복원 절차 추가 (원래 뜻 그대로 읽히는 문장의 메타 서술 판정) (#100)

### pref-architect
- Added a clarity check to the write-standard and code-standard modules that asks "So what does it mean?" and "Why can you say that?" after a sentence is written, and rewrites a sentence that cannot answer both questions right away (#100)
- Added a meta information check to the write-standard and code-standard modules that puts "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of a sentence, and rewrites a sentence that still reads naturally with its meaning unchanged (#100)
- Changed the metadata version of the skill and the generator-version of the bundled modules from 1.1 to 1.2 (#100)

* write-standard와 code-standard 모듈에 문장을 쓴 뒤 "그래서 무엇을 뜻하는가"와 "왜 그렇게 말할 수 있는가"를 되묻는 명료성 점검 추가 (두 질문에 바로 답하지 못하는 문장의 재작성) (#100)
* write-standard와 code-standard 모듈에 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙여 메타 정보를 판별하는 점검 추가 (원래 뜻 그대로 읽히는 문장의 재작성) (#100)
* 스킬의 metadata version과 동봉 모듈의 generator-version을 1.1에서 1.2로 변경 (#100)

### skill-forge
- Added a clarity check for instruction sentences to the body writing rules, which asks "So what does it mean?" and "Why can you say that?" and rewrites an instruction that cannot answer both questions right away (#100)
- Added a meta information check for instruction sentences to the body writing rules, which puts "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of a sentence and rewrites a sentence that still reads naturally from the skill user's point of view (#100)

* 본문 작성 규칙에 지시 문장을 쓴 뒤 "그래서 무엇을 뜻하는가"와 "왜 그렇게 말할 수 있는가"를 되묻는 명료성 점검 추가 (두 질문에 바로 답하지 못하는 지시의 재작성) (#100)
* 본문 작성 규칙에 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙여 메타 정보를 판별하는 점검 추가 (원래 뜻 그대로 읽히는 문장의 스킬 사용자 관점 재작성) (#100)

### slop-proof
- Added a step to the subject test that restores an omitted subject by putting "the writer", "to the writer", "the model that wrote the text", or "the AI provider" in front of the sentence, and treats a sentence that still reads naturally with its meaning unchanged as meta commentary (#100)

* 주어 테스트에 문장 앞에 '작성자가', '작성자에게', '글을 작성한 모델이', 'AI 제공자가'를 붙이는 생략 주어 복원 절차 추가 (원래 뜻 그대로 읽히는 문장의 메타 서술 판정) (#100)

## 2026-11-22

### biz-code-style
- Added a rule that writes prompts and instructions for LLMs and agents in the positive form, with the reason that a positive instruction states the target state directly (#86)
- Added a reason to the positive phrasing rule: a positive sentence states the target state directly, so it is clear and easy to revise and combine sentence by sentence (#86)

* LLM 및 에이전트에 전달하는 프롬프트와 지침의 긍정형 작성 규칙 추가 (목표 상태를 직접 나타내는 긍정형 지시의 명료성을 근거로 명시) (#86)
* 긍정 표현 우선 규칙에 근거 문장 추가 (목표 상태의 직접 제시에 따른 명료성 및 문장 단위의 수정과 결합 용이성) (#86)

### biz-code-style-lite
- Added a rule that writes prompts and instructions for LLMs and agents in the positive form, with the reason that a positive instruction states the target state directly (#86)
- Added a reason to the positive phrasing rule: a positive sentence states the target state directly, so it is clear and easy to revise and combine sentence by sentence (#86)

* LLM 및 에이전트에 전달하는 프롬프트와 지침의 긍정형 작성 규칙 추가 (목표 상태를 직접 나타내는 긍정형 지시의 명료성을 근거로 명시) (#86)
* 긍정 표현 우선 규칙에 근거 문장 추가 (목표 상태의 직접 제시에 따른 명료성 및 문장 단위의 수정과 결합 용이성) (#86)

### digest
- Fixed HWPX tables missing from the Markdown output with python-hwpx 7.0, which moved export_markdown to a separate package, by pinning python-hwpx to 6.12.0 in the install command and the missing-dependency hint (#99)

* python-hwpx 7.0의 export_markdown 이동에 따른 HWPX 표의 마크다운 변환 누락 오류 수정 (설치 명령과 미설치 안내의 python-hwpx 6.12.0 고정) (#99)

### environment-analysis
- Added a placement criterion that puts each fact in one category by the kind of thing it describes, with a table of facts that are easy to misplace (#87)
- Changed government programs with a set budget, period and implementing body to go to the investment category, with each program named in the measures column of its policy (#87)
- Changed the policy category to cover policy directions and to organize policy literature (#87)
- Added a separate regulation table that records the stage of each rule (#87)
- Changed technology trends to record where a technology stands on its development path through performance level, maturity, R&D level and R&D trends, with public literature used first (#87)
- Changed investment trends to divide by source of funds (public, private) and by use (R&D, other than R&D) (#87)
- Added budget classification, program type and program period columns to the public investment table (#87)
- Added a scope step that fixes where an industry or technology topic sits in a classification of its field (#87)
- Added scope questions on whether the policy category covers political conditions and which label it takes (#87)
- Changed the P label of PEST, STEEP and PESTEL to policy (#87)

* 사실이 서술하는 대상의 종류로 범주를 정하는 배치 기준 및 혼동하기 쉬운 사실의 배치 표 추가 (#87)
* 예산, 기간, 수행 주체가 정해진 정부 사업의 배치를 투자 범주로 변경 (정책 테이블에는 추진 방안 열의 사업명으로 기재) (#87)
* 정책 범주의 대상 및 정리 자료의 표기를 정책 방향 및 정책 문헌으로 변경 (#87)
* 규범의 진행 단계를 기재하는 제도와 규제 테이블 추가 (#87)
* 기술 동향의 기록 내용을 발전 경로상의 위치(성능 수준, 성숙도, 연구개발 수준, 연구개발 동향)로 변경 (공개 문헌 우선 활용) (#87)
* 투자 동향의 구분 기준을 재원(공공, 민간) 및 용도(연구개발, 연구개발 외)로 변경 (#87)
* 공공 투자 테이블에 재정 구분, 사업 유형, 사업 기간 열 추가 (#87)
* 산업 및 기술 주제의 분류상 위치를 정하는 범위 설정 절차 추가 (#87)
* 정치 상황의 포함 여부 및 정책 범주 명칭을 묻는 범위 설정 질문 추가 (#87)
* PEST, STEEP, PESTEL의 P 항목 표기를 정책으로 변경 (#87)

### environment-analysis-lite
- Added a placement criterion that puts each fact under one item by the kind of thing it describes (#87)
- Changed government programs with a set budget and period to go to investment trends (#87)
- Changed policy and regulation into separate items (#87)
- Changed investment trends to divide by source of funds (public, private) and by use (R&D, other than R&D) (#87)
- Added a rule that fixes where an industry or technology target sits in a classification of its field (#87)
- Added scope questions on whether the policy item covers political conditions and which label it takes (#87)
- Changed the P label of PEST and STEEP to policy (#87)

* 사실이 서술하는 대상의 종류로 항목을 정하는 배치 기준 추가 (#87)
* 예산 및 기간이 정해진 정부 사업의 배치를 투자 동향으로 변경 (#87)
* 정책 항목과 제도와 규제 항목의 구성을 별도 항목으로 변경 (#87)
* 투자 동향의 구분 기준을 재원(공공, 민간) 및 용도(연구개발, 연구개발 외)로 변경 (#87)
* 산업 및 기술 대상의 분류상 위치를 정하는 규칙 추가 (#87)
* 정치 상황의 포함 여부 및 정책 항목 명칭을 묻는 범위 설정 질문 추가 (#87)
* PEST, STEEP의 P 항목 표기를 정책으로 변경 (#87)

### grand-viz-style
- Changed the default accent from red to an orange-leaning vermilion that stays vivid at the lightness that passes 4.5:1 with white text (#83)
- Changed the color order to apply to each role so that only unspecified roles fall to the defaults (#83)
- Added a rule that asks the user how to assign the primary and accent colors when a warm primary meets the default accent (#83)
- Added a rule that uses a lightness step of a color field when neither white nor dark text reaches 4.5:1 for normal text on it (#83)
- Added a line that adjusts colors that look jarring or unnatural to the audience and practitioners during verification toward what is easy to read, pleasant and natural (#83)
- Changed the slide text rule to leave out meta information from the maker's point of view, including notes that drafting rules such as the same scale or a zero baseline were followed (#84)
- Added a use setting rule that follows a stated or clearly implied venue and distribution and otherwise proceeds without asking as screen showing at a large venue with no handouts (#88)
- Changed the information density rule so that carrying the situation, cause and direction on the slide applies to slides that double as printed handouts (#88)
- Changed the background lightness for requests that leave the lighting unknown, including requests under the large-venue default, to follow the slide's purpose and subject, with a light background when these do not settle the choice (#91)
- Removed large screens and screen-only showing from the conditions that favor a dark background (#91)
- Added a principle that a slide delivers one message, with content that belongs to another message moved to a separate slide (#92)
- Changed the photo caption rule from every photo to photos that need a caption (#94)
- Added a line that leaves images placed for decoration or metaphor without a caption, whether they are photos or generated images (#94)

* 기본 강조색을 적색 계열에서 흰 글자와 4.5:1 대비를 내는 명도에서도 선명한 주황 쪽 주홍 계열로 변경 (#83)
* 색 결정 순서를 지정되지 않은 역할만 기본값으로 채우는 역할별 적용 방식으로 변경 (#83)
* 따뜻한 주조색과 기본 강조색이 겹치는 경우의 주조색과 강조색 배정 질의 규칙 추가 (#83)
* 흰 글자와 짙은 글자 모두 4.5:1에 못 미치는 색면의 일반 글자용 명도 단계 규칙 추가 (#83)
* 청중과 실무자의 눈에 거슬리거나 부자연스러운 색의 검증 단계 조정 문장 추가 (#83)
* 같은 축척 적용, 0 기준선 등 작성 기준의 준수 사실을 포함한 작업자 관점 메타 정보를 장표에서 제외하도록 글자 규칙 변경 (#84)
* 용도 미기재 요청의 용도를 자료 배포 없는 대형 발표장의 화면 상영으로 정하는 용도 판단 규칙 추가 (명시하거나 요청에 드러난 용도는 그대로 적용) (#88)
* 현황, 원인, 방향을 장표 안에 모두 갖추는 정보 밀도 기준의 적용 대상을 인쇄 배포 겸용 장표로 변경 (#88)
* 조명을 알 수 없는 요청(대형 발표장 기본값 적용 요청 포함)의 배경 명도 판단 기준을 장표의 목적과 주제로 변경 (목적과 주제로 가려지지 않는 경우 밝은 배경 선택) (#91)
* 짙은 배경이 유리한 조건에서 대형 화면 및 화면 상영 전용 삭제 (#91)
* 장표 1장에 메시지 1개만 담는 원칙 추가 (다른 메시지에 해당하는 내용의 별도 장표 분리 포함) (#92)
* 사진 설명 규칙의 적용 대상을 모든 사진에서 설명이 필요한 사진으로 변경 (#94)
* 장식이나 비유를 위해 넣은 이미지를 설명 없이 두는 규칙 추가 (사진과 생성 이미지 모두 적용) (#94)

### lean-work
- Added a sentence rule that states the same content in the positive form, with the reason that a positive sentence states the target state directly (#86)
- Removed the summary mode that produced fixed-format summaries of web pages, files and pasted text, with its trigger phrases such as "summarize" and "brief me" (#89)
- Removed the sentence rules, the concise-answer example and the concision trigger phrases such as "be concise" and "just the key points" (#89)
- Added ECRS criteria that apply eliminate, combine, rearrange and simplify in this order to work steps and expression elements, with a criteria table for each mode (#89)
- Added a work design procedure, a revision procedure for work processes and an expression procedure for new output (#89)
- Added a chart example, the message overload definition and checklist items on mixed element kinds and header consistency (#89)
- Changed the default reader to a general adult reader without background in the field (#89)
- Changed the unit examples to open lists that name a subheading or paragraph of a text, the headline or a component of a slide and a data item (#89)
- Added output rules that keep internal work content, the terms of the skill and meta-commentary out of the output (#89)
- Changed the output rule on skill terms to cover only the terms and internal frameworks the skill defines, so plain words such as message, reader and scope stay usable in the output (#90)
- Fixed the slide example so that it moves the industry structure items, which its diagnosis calls an independent message, to a third slide (#90)

* 같은 내용의 긍정 표현 서술 규칙 추가 (목표 상태를 직접 나타내는 긍정 문장의 명료성을 근거로 명시) (#86)
* 웹 페이지, 파일, 붙여넣은 글을 고정 포맷으로 요약하던 요약 모드와 "요약해줘", "브리핑해줘" 등의 발동 문구 삭제 (#89)
* 문장 규칙, 간결 응답 예시, "간결하게", "핵심만" 등의 발동 문구 삭제 (#89)
* 작업 단계와 표현 요소에 제거, 결합, 재배열, 단순화를 순서대로 적용하는 ECRS 기준과 모드별 기준 표 추가 (#89)
* 작업 설계 절차, 작업 절차의 교정 절차, 신규 작성용 표현 절차 추가 (#89)
* 차트 예시, 메시지 과적 정의, 성격이 다른 요소의 혼재 및 헤더 일치 점검 항목 추가 (#89)
* 독자 기본값을 해당 분야의 배경지식이 없는 일반 성인으로 변경 (#89)
* 단위 예시를 글의 소제목이나 문단, 슬라이드의 헤드라인이나 구성요소, 데이터 항목 등의 열린 목록으로 변경 (#89)
* 내부 작업 내용, 스킬 용어, 메타적 표현을 산출물에 담지 않는 산출물 규칙 추가 (#89)
* 산출물에 쓰지 않는 용어의 범위를 스킬이 정의한 고유 용어와 내부 프레임워크로 변경 (메시지, 독자, 범위 등 일반 단어의 산출물 사용 허용) (#90)
* 독립 메시지로 진단한 산업 구조 항목을 세 번째 슬라이드로 옮기도록 슬라이드 예시 수정 (#90)

### logical-write
- Added a reason to the positive phrasing rule: a positive sentence states the target state directly, so it is clear and easy to revise and combine sentence by sentence (#86)

* 긍정 표현 우선 규칙에 근거 문장 추가 (목표 상태의 직접 제시에 따른 명료성 및 문장 단위의 수정과 결합 용이성) (#86)

### logical-write-lite
- Added a reason to the positive phrasing rule: a positive sentence states the target state directly, so it is clear and easy to revise and combine sentence by sentence (#86)

* 긍정 표현 우선 규칙에 근거 문장 추가 (목표 상태의 직접 제시에 따른 명료성 및 문장 단위의 수정과 결합 용이성) (#86)

### md-parser
- Fixed HWPX tables missing from the Markdown output with python-hwpx 7.0, which moved export_markdown to a separate package, by pinning python-hwpx to 6.12.0 in the install command (#99)

* python-hwpx 7.0의 export_markdown 이동에 따른 HWPX 표의 마크다운 변환 누락 오류 수정 (설치 명령의 python-hwpx 6.12.0 고정) (#99)

### practical-calc-lite
- Fixed HWPX tables missing from the Markdown output with python-hwpx 7.0, which moved export_markdown to a separate package, by pinning python-hwpx to 6.12.0 in the install command (#99)

* python-hwpx 7.0의 export_markdown 이동에 따른 HWPX 표의 마크다운 변환 누락 오류 수정 (설치 명령의 python-hwpx 6.12.0 고정) (#99)

### pref-architect
- Added a rule to the code-standard module that writes prompts and instructions for LLMs and agents in the positive form (#86)
- Added a reason to the rule of the always-on instruction guide that writes what to do (#86)
- Added a reason to the positive phrasing rule of the write-standard module (#86)
- Changed the metadata version and the generator-version of the bundled modules from 1.0 to 1.1 (#86)
- Added a rule that raises the metadata version when a bundled source or the always-on instruction template changes (#86)
- Added a rebuilding step that compares the installed skill's metadata version with the distribution repository when version values differ and lets the user choose how to proceed (#86)

* code-standard 모듈에 LLM 및 에이전트에 전달하는 프롬프트와 지침의 긍정형 작성 규칙 추가 (#86)
* 상시 지침 작성법의 해야 할 일 기재 규칙에 근거 문장 추가 (#86)
* write-standard 모듈의 긍정 표현 규칙에 근거 문장 추가 (#86)
* metadata version 및 동봉 모듈의 generator-version을 1.0에서 1.1로 변경 (#86)
* 동봉 원본 또는 상시 지침 서식 변경 시의 metadata version 상향 규칙 추가 (#86)
* 버전 값 불일치 시 배포 저장소와의 metadata version 대조 및 사용자의 진행 방식 선택 단계를 재구성 절차에 추가 (#86)

### project-plan
- Fixed HWPX conversion falling back to the built-in XML reader with python-hwpx 7.0, which moved export_markdown to a separate package, by naming python-hwpx 6.12.0 as the optional HWPX dependency (#99)

* python-hwpx 7.0의 export_markdown 이동에 따른 HWPX 변환의 내장 XML 추출 전환 오류 수정 (선택 의존성의 python-hwpx 6.12.0 지정) (#99)

### rfp-strategy
- Fixed HWPX tables missing from the Markdown output with python-hwpx 7.0, which moved export_markdown to a separate package, by pinning python-hwpx to 6.12.0 in the install command (#99)

* python-hwpx 7.0의 export_markdown 이동에 따른 HWPX 표의 마크다운 변환 누락 오류 수정 (설치 명령의 python-hwpx 6.12.0 고정) (#99)

### skill-forge
- Added a body-writing rule that states instructions in the positive form, with the reason that a positive instruction states the target state directly (#86)
- Added Guide mode that explains how to use a specific skill and writes a copy-ready request prompt (#93)
- Added deliverables to the items of the Guide mode usage table (#95)
- Added the skill's limits and the harness features it needs to the items of the Guide mode usage table (#96)
- Added a table to the Guide mode answer that explains the skill's own terms and proper nouns for first-time users (#97)
- Added the skill's purpose and intended users to the items of the Guide mode usage table (#98)

* 본문 작성 규칙에 지시의 긍정형 기술 규칙 추가 (목표 상태를 직접 나타내는 긍정형 지시의 명료성을 근거로 명시) (#86)
* 특정 스킬의 사용 방법 설명과 복사용 요청 프롬프트 작성을 담당하는 안내 모드 추가 (#93)
* 안내 모드의 사용 안내 표 항목에 산출물 추가 (#95)
* 안내 모드의 사용 안내 표 항목에 한계 및 필요한 하네스 기능 추가 (#96)
* 안내 모드의 답변에 처음 접하는 사용자를 위한 스킬 고유 용어 및 고유명사 풀이 표 추가 (#97)
* 안내 모드의 사용 안내 표 항목에 목적 및 대상 사용자 추가 (#98)

## 2026-11-21

### grand-viz-style
- Added the grand-viz-style skill that sets the visual direction for rich, formal slides at large project briefings, policy announcements and vision ceremonies of Korean public institutions and large corporations (#81)

* 국내 공공기관과 대기업의 대형 사업 설명회, 정책 발표, 비전 선포식에 맞는 장표 시각화 방향 설정 스킬 추가 (#81)

### no-meta-commentary
- Added the no-meta-commentary skill that removes meta-commentary about the text, the writing process, the writer or the user's request, and unrequested reverse statements such as counterexamples and reverse logic (#81)

* 글 자체, 작성 과정, 작성자, 사용자 요청을 다루는 메타적 서술과 요청하지 않은 역방향 서술(반례, 역논리 등)의 제거 스킬 추가 (#81)

### no-meta-commentary-lite
- Added the lite edition of no-meta-commentary, which holds the same type names and examples in a single SKILL.md (#81)

* 정식판과 같은 유형 이름과 예시를 SKILL.md 하나에 담은 no-meta-commentary 경량판 추가 (#81)

## 2026-11-20

### pref-architect
- Added an optional off-switch skill that keeps chosen modules from loading in the conversation where the user calls it, with interview group G and a bundled source file (#80)
- Added a section that defines the generation mark (generator and generator-version) as a part of the rebuilding function (#80)

* 사용자가 호출한 대화에서 지정한 모듈의 로드를 끄는 선택형 해제 스킬 추가 (인터뷰 G묶음 및 동봉 원본 파일 포함) (#80)
* 생성 표시(generator 및 generator-version)를 재구성 기능의 구성 요소로 정의하는 절 추가 (#80)

## 2026-11-18

### biz-code-style
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Changed the scope of the rule that states cited content in place from sources to other pages, slides and so on (#79)
- Added a rule against replacing content with codes, numbers, abbreviations or summary labels (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 인용 내용 직접 기재 규칙의 적용 범위를 문헌에서 다른 쪽, 슬라이드 등으로 확대 변경 (#79)
* 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지 규칙 추가 (#79)

### biz-code-style-lite
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to other pages, slides, sources, data and so on, without replacing content with codes, numbers, abbreviations or summary labels (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (다른 쪽, 슬라이드, 문헌, 데이터 등의 언급 시 필요한 내용의 직접 기재 및 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지) (#79)

### clear-comm
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to an earlier email, a page of an attachment, a meeting agenda number and so on, without replacing content with codes, numbers, abbreviations or summary labels (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (이전 메일, 첨부 문서의 쪽, 회의 안건 번호 등의 언급 시 필요한 내용의 직접 기재 및 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지) (#79)

### digest
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to other pages, slides, agenda items, cited sources and so on in the original, without replacing content with codes, numbers, abbreviations or summary labels (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (원문의 다른 쪽, 슬라이드, 안건, 인용 문헌 등의 언급 시 필요한 내용의 직접 기재 및 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지) (#79)

### environment-analysis
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to other sections, sources, data and so on, without replacing content with codes, numbers, abbreviations or summary labels (#79)
- Added a rule that each implication sentence states the key facts of its supporting evidence, with fact IDs kept as tracing tags (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (다른 절, 문헌, 데이터 등의 언급 시 필요한 내용의 직접 기재 및 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지) (#79)
* 시사점 문장의 근거 팩트 핵심 사실 기재 규칙 추가 (팩트 번호는 추적용 표지로 병기) (#79)

### environment-analysis-lite
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to other sections, sources, data and so on, without replacing content with codes, numbers, abbreviations or summary labels (#79)
- Added a rule that each implication sentence states the key facts of its supporting evidence, with fact IDs kept as tracing tags (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (다른 절, 문헌, 데이터 등의 언급 시 필요한 내용의 직접 기재 및 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지) (#79)
* 시사점 문장의 근거 팩트 핵심 사실 기재 규칙 추가 (팩트 번호는 추적용 표지로 병기) (#79)

### lean-work
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to other documents, pages, sections, data and so on, without replacing content with codes, numbers, abbreviations or summary labels (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (다른 문서, 쪽, 절, 데이터 등의 언급 시 필요한 내용의 직접 기재 및 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지) (#79)

### logical-write
- Added software-design phrasing (input value, output, mapping and so on) to the wording that may not stand in for formality (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Changed the scope of the rule that states cited content in place from sources to other pages, sections, slides, data and so on (#79)
- Added a rule against replacing content with codes, numbers, abbreviations or summary labels (#79)
- Changed the grammar error lists into examples that end with "and so on" (#79)

* 격식을 대신하지 않는 어휘에 소프트웨어 설계 어투(입력값, 출력, 매핑 등) 추가 (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 인용 내용 직접 기재 규칙의 적용 범위를 문헌에서 다른 쪽, 절, 슬라이드, 데이터 등으로 확대 변경 (#79)
* 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지 규칙 추가 (#79)
* 비문 유형 목록을 '등'으로 끝나는 예시 목록으로 변경 (#79)

### logical-write-lite
- Added software-design phrasing (input value, output, mapping and so on) to the wording that may not stand in for formality (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Changed the scope of the rule that states cited content in place from sources to other pages, sections, slides, data and so on (#79)
- Added a rule against replacing content with codes, numbers, abbreviations or summary labels (#79)
- Changed the grammar error lists into examples that end with "and so on" (#79)

* 격식을 대신하지 않는 어휘에 소프트웨어 설계 어투(입력값, 출력, 매핑 등) 추가 (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 인용 내용 직접 기재 규칙의 적용 범위를 문헌에서 다른 쪽, 절, 슬라이드, 데이터 등으로 확대 변경 (#79)
* 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지 규칙 추가 (#79)
* 비문 유형 목록을 '등'으로 끝나는 예시 목록으로 변경 (#79)

### network-analysis
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to other sections, figures, tables, sources and so on, and names nodes and groups along with any number or code (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (다른 절, 그림, 표, 문헌 등의 언급 시 필요한 내용의 직접 기재 및 노드와 집단의 이름 병기) (#79)

### no-jargon
- Added software-design phrasing used outside its field (input value, output, mapping and so on) to the jargon criteria (#79)

* 분야 밖에서 사용한 소프트웨어 설계 어투(입력값, 출력, 매핑 등)의 전문용어 판별 기준 추가 (#79)

### pref-architect
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Changed the scope of the rule that states cited content in place from sources to other pages, slides, data and so on (#79)
- Added a rule against replacing content with codes, numbers, abbreviations or summary labels (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 인용 내용 직접 기재 규칙의 적용 범위를 문헌에서 다른 쪽, 슬라이드, 데이터 등으로 확대 변경 (#79)
* 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지 규칙 추가 (#79)

### project-plan
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to WBS tasks, other sections, sources and so on in the overview, without replacing content with codes, numbers, abbreviations or summary labels (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (오버뷰의 WBS 작업, 다른 절, 문헌 등의 언급 시 필요한 내용의 직접 기재 및 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지) (#79)

### rfp-strategy
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to RFP clauses, other sections, sources, data and so on, without replacing content with codes, numbers, abbreviations or summary labels (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (RFP 조항, 다른 절, 문헌, 데이터 등의 언급 시 필요한 내용의 직접 기재 및 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지) (#79)

### slop-proof
- Added software-design phrasing outside system design explanations (input value, output, interface, pipeline and so on) to the non-preferred words (#79)

* 시스템 설계 설명 밖의 소프트웨어 설계 어투(입력값, 출력, 인터페이스, 파이프라인 등) 비선호 어휘 추가 (#79)

### strategy-builder
- Added a vocabulary-level rule that keeps jargon and software-design phrasing (input value, output, mapping and so on) within the reader's level and prevents oversimplification that underestimates the reader (#79)
- Added a rule that states specialized and technical content accurately, plainly and clearly (#79)
- Added a grammar rule that applies regardless of technicality or plainness (#79)
- Added a self-contained writing rule that states the needed content in place when referring to other elements or steps in the body, without replacing content with codes, numbers, abbreviations or summary labels (#79)

* 독자 수준에 맞춘 어휘 규칙 추가 (전문용어와 소프트웨어 설계 어투의 남발 및 독자를 과소평가한 과잉 평이화 방지) (#79)
* 전문적, 기술적 내용의 정확하고 쉽고 명료한 서술 규칙 추가 (#79)
* 글의 전문성 및 평이함 정도와 무관한 문법 준수 규칙 추가 (#79)
* 자기완결 서술 규칙 추가 (본문의 다른 요소나 단계 언급 시 필요한 내용의 직접 기재 및 코드, 번호, 약칭, 요약 문구 등으로의 내용 치환 금지) (#79)
## 2026-11-07

### biz-code-style
- Added a rule that sources cite only external material the reader can look up (#76)

* 출처 대상을 독자가 찾아볼 수 있는 외부 자료로 한정하는 규칙 추가 (#76)

### biz-code-style-lite
- Added a rule that sources cite only external material the reader can look up (#76)

* 출처 대상을 독자가 찾아볼 수 있는 외부 자료로 한정하는 규칙 추가 (#76)

### digest
- Changed the scope of `>` source blocks from every figure to each input of a report (#77)
- Added a rule that keeps labels that fail to identify the original out of the body and sources: conversion file names, "the input", "the transcript", and internal reasoning (#77, #78)
- Added a rule against repeating as a source the original's details already given in an overview (#77, #78)
- Added a write-up rule that writes external material the input names as its basis in the same sentence as the content it supports (#77)
- Added a rule that cites the original material by its bibliographic details, including text written from a conversion (#78)

* `>` 출처 블록의 적용 범위를 모든 수치에서 보고서의 입력 자료별 출처로 변경 (#77)
* 원본을 특정하지 못하는 표기의 본문 및 출처 미기재 규칙 추가 (변환본 파일명, "입력 자료", "녹취록", 내부 추론) (#77, #78)
* 개요에 기재한 원본 정보의 출처 중복 기재 방지 규칙 추가 (#77, #78)
* 입력 자료에 명시된 외부 근거 자료의 동일 문장 기재 규칙 추가 (#77)
* 원본 자료 서지 정보 기준의 출처 표기 규칙 추가 (변환본을 읽고 작성한 글 포함) (#78)

### environment-analysis
- Added an internal source disclosure item to scoping: the full document name, "[기관명] 내부 자료", or no source in the body, chosen by disclosure scope, internal security, and personal-information sensitivity (#76)
- Added a rule that names each source by the material itself and never by the user's request, the drafting process, or labels such as "사용자 제출 자료" (#76)

* 범위 설정의 내부 자료 출처 표기 수준 항목(문서명 전체, "[기관명] 내부 자료", 본문 출처 생략) 추가 (#76)
* 자료를 특정하는 출처 이름 규칙 추가 (사용자 요청, 작성 과정, "사용자 제출 자료" 표기 제외) (#76)

### environment-analysis-lite
- Added a step that confirms the disclosure level of internal sources with the user before internal material is used: the source format, "[기관명] 내부 자료", or no source line (#76)
- Added a rule that names each source by the material itself and never by the user's request, the drafting process, or labels such as "사용자 제출 자료" (#76)
- Changed figures the user states in the conversation to be recorded as "사용자 제시" in the evidence register only, outside the deliverable's source blocks (#76)
- Fixed the English submitted-file source format to name the title of the material instead of the file name (#76)

* 내부 자료 사용 전 출처 표기 수준(출처 형식, "[기관명] 내부 자료", 출처 생략)의 사용자 확인 절차 추가 (#76)
* 자료를 특정하는 출처 이름 규칙 추가 (사용자 요청, 작성 과정, "사용자 제출 자료" 표기 제외) (#76)
* 대화 중 사용자 제시 수치의 "사용자 제시" 기록 위치를 근거 대장으로 변경 (#76)
* 영문판 제출 자료 출처 형식의 표기 대상을 파일명에서 자료 제목으로 수정 (#76)

### logical-write
- Added a rule that sources and notes cite only external material the reader can look up (#76)

* 출처와 주석의 출처 대상을 독자가 찾아볼 수 있는 외부 자료로 한정하는 규칙 추가 (#76)

### logical-write-lite
- Added a rule that sources and notes cite only external material the reader can look up (#76)

* 출처와 주석의 출처 대상을 독자가 찾아볼 수 있는 외부 자료로 한정하는 규칙 추가 (#76)

### pref-architect
- Added a rule to the writing standard module that sources and notes cite only external material the reader can look up (#76)

* 글쓰기 기준 모듈에 출처와 주석의 출처 대상을 독자가 찾아볼 수 있는 외부 자료로 한정하는 규칙 추가 (#76)

## 2026-11-06

### biz-code-style
- Added new entries to the vocabulary lists: 가치 (preferred); 갈래, 묶음, 판, 통독 (non-preferred); 판정, 약속, 출발, the -측 words (cautionary) (#69, #71)
- Added informal style and a colloquial or informal tone in endings, words, and expressions to the colloquial style rule (#69)
- Changed the plain-wording rule to describe the writing behavior without a group label (#73)
- Changed the usage condition for 약속 to content the user can actually deliver (#75)

* 어휘 목록의 신규 어휘(가치, 갈래, 묶음, 판, 통독, 판정, 약속, 출발, '-측' 어휘) 추가 (#69, #71)
* 구어체 규칙의 대상에 비격식체, 구어적 어감, 비격식적 어감 추가 (#69)
* 쉬운 표현 규칙의 문구를 집단 명칭 없이 작성 방식을 서술하는 문장으로 변경 (#73)
* 약속의 사용 조건을 사용자가 실제로 이행할 수 있는 내용으로 변경 (#75)

### biz-code-style-lite
- Added new entries to the vocabulary lists: 묶음, 판 (non-preferred); 판정, 약속, 출발, 계측, 실측 (cautionary) (#69)
- Added a writing rule against a colloquial or informal tone in endings, words, and expressions (#69)
- Changed the placeholder noun rule to cover all placeholder nouns such as 것, 곳, 거, 셈, and 부분 in any position (#69)

* 어휘 목록의 신규 어휘(묶음, 판, 판정, 약속, 출발, 계측, 실측) 추가 (#69)
* 종결, 어휘, 표현의 구어적 어감 및 비격식적 어감 미사용 규칙 추가 (#69)
* 빈자리 명사 규칙의 적용 범위를 문장 전체의 빈자리 명사(것, 곳, 거, 셈, 부분 등)로 변경 (#69)

### digest
- Changed the register rule from informal endings and colloquial words to a colloquial or informal tone across endings, words, and expressions (#69)

* 비격식 표현 규칙의 적용 범위를 종결 및 어휘에서 표현 전반으로 변경 (#69)

### environment-analysis
- Added a writing rule against a colloquial or informal tone in endings, words, and expressions (#69)
- Changed the placeholder noun rule to cover all placeholder nouns such as 것, 곳, 거, 셈, and 부분 in any position (#69)

* 종결, 어휘, 표현의 구어적 어감 및 비격식적 어감 미사용 규칙 추가 (#69)
* 빈자리 명사 규칙의 적용 범위를 문장 전체의 빈자리 명사(것, 곳, 거, 셈, 부분 등)로 변경 (#69)

### environment-analysis-lite
- Added a writing rule against a colloquial or informal tone in endings, words, and expressions (#69)
- Added a writing rule against placeholder nouns such as 것, 곳, 거, 셈, and 부분 (#69)

* 종결, 어휘, 표현의 구어적 어감 및 비격식적 어감 미사용 규칙 추가 (#69)
* 빈자리 명사(것, 곳, 거, 셈, 부분 등) 미사용 규칙 추가 (#69)

### logical-write
- Added new entries to the vocabulary lists: 가치 (preferred); 정립, 묶음, 판 (non-preferred); 판정, 약속, 출발, the -측 words (cautionary) (#69, #71)
- Added informal style and a colloquial or informal tone in endings, words, and expressions to the colloquial style rule (#69)
- Changed the usage condition for 약속 to content the user can actually deliver (#75)

* 어휘 목록의 신규 어휘(가치, 정립, 묶음, 판, 판정, 약속, 출발, '-측' 어휘) 추가 (#69, #71)
* 구어체 규칙의 대상에 비격식체, 구어적 어감, 비격식적 어감 추가 (#69)
* 약속의 사용 조건을 사용자가 실제로 이행할 수 있는 내용으로 변경 (#75)

### logical-write-lite
- Added new entries to the vocabulary lists: 가치 (preferred); 묶음, 판 (non-preferred); 판정, 약속, 출발, 계측 (cautionary) (#69)
- Added informal style and a colloquial or informal tone in endings, words, and expressions to the colloquial style rule (#69)

* 어휘 목록의 신규 어휘(가치, 묶음, 판, 판정, 약속, 출발, 계측) 추가 (#69)
* 구어체 규칙의 대상에 비격식체, 구어적 어감, 비격식적 어감 추가 (#69)

### network-analysis
- Added a writing rule against a colloquial or informal tone in endings, words, and expressions (#69)
- Added a writing rule against placeholder nouns such as 것, 곳, 거, 셈, and 부분 (#69)

* 종결, 어휘, 표현의 구어적 어감 및 비격식적 어감 미사용 규칙 추가 (#69)
* 빈자리 명사(것, 곳, 거, 셈, 부분 등) 미사용 규칙 추가 (#69)

### pref-architect
- Added new entries to the vocabulary lists: 가치 (preferred); 묶음, 판 (non-preferred); 판정, 출발, the -측 words, 약속 (cautionary) (#69)
- Added informal style and a colloquial or informal tone in endings, words, and expressions to the colloquial style rule (#69)
- Changed the placeholder noun rule to cover all placeholder nouns such as 것, 곳, 거, 셈, and 부분 in any position (#69)
- Changed the plain-wording rule to describe the writing behavior without a group label (#73)

* 어휘 목록의 신규 어휘(가치, 묶음, 판, 판정, 출발, '-측' 어휘, 약속) 추가 (#69)
* 구어체 규칙의 대상에 비격식체, 구어적 어감, 비격식적 어감 추가 (#69)
* 빈자리 명사 규칙의 적용 범위를 문장 전체의 빈자리 명사(것, 곳, 거, 셈, 부분 등)로 변경 (#69)
* 쉬운 표현 규칙의 문구를 집단 명칭 없이 작성 방식을 서술하는 문장으로 변경 (#73)

### project-plan
- Added a writing rule against a colloquial or informal tone in endings, words, and expressions (#69)
- Added a writing rule against placeholder nouns such as 것, 곳, 거, 셈, and 부분 (#69)

* 종결, 어휘, 표현의 구어적 어감 및 비격식적 어감 미사용 규칙 추가 (#69)
* 빈자리 명사(것, 곳, 거, 셈, 부분 등) 미사용 규칙 추가 (#69)

### rfp-strategy
- Added a writing rule against a colloquial or informal tone in endings, words, and expressions (#69)
- Added a writing rule against placeholder nouns such as 것, 곳, 거, 셈, and 부분 (#69)

* 종결, 어휘, 표현의 구어적 어감 및 비격식적 어감 미사용 규칙 추가 (#69)
* 빈자리 명사(것, 곳, 거, 셈, 부분 등) 미사용 규칙 추가 (#69)

### slop-proof
- Added new entries to the vocabulary lists: 가치 (preferred); 묶음, 판 (non-preferred); 판정, 약속, 출발, the -측 words (cautionary) (#69, #71)
- Changed the usage condition for 약속 to content the user can actually deliver (#75)

* 어휘 목록의 신규 어휘(가치, 묶음, 판, 판정, 약속, 출발, '-측' 어휘) 추가 (#69, #71)
* 약속의 사용 조건을 사용자가 실제로 이행할 수 있는 내용으로 변경 (#75)

### strategy-builder
- Changed the viewpoint in the writing rules to an expert with extensive experience in management, economics, and public administration (#68)
- Added a writing rule against a colloquial or informal tone in endings, words, and expressions (#69)
- Added a writing rule against placeholder nouns such as 것, 곳, 거, 셈, and 부분 (#69)

* 작성 원칙의 판단 관점을 경영학, 경제학, 행정학 분야의 경험이 풍부한 전문가로 변경 (#68)
* 종결, 어휘, 표현의 구어적 어감 및 비격식적 어감 미사용 규칙 추가 (#69)
* 빈자리 명사(것, 곳, 거, 셈, 부분 등) 미사용 규칙 추가 (#69)

### think-review
- Added informal style to the colloquial style rule for rewrite suggestions (#69)

* 수정 제안 문체 규칙의 대상에 비격식체 추가 (#69)

## 2026-11-05

### digest
- Changed the evidence lines of meeting minutes to omit the level-2 label by default (#60)
- Added examples of evidence that needs a level-2 label in meeting minutes, such as several categories or a complex concept (#60)
- Changed the next-step lines of meeting minutes from a comma list to one sentence that states the follow-up action (#61)
- Added example next-step sentences with the deadline, the deliverable's recipient, and the deliverable (#61)
- Added a writing style rule and a matching pre-delivery check item for classifying headings, labels, and bullets by one criterion without overlap or omission (#63, #64)
- Added a label usage rule that labels every item in a group divided by one criterion and labels other items only when the label adds information the heading and the sentence lack (#65)
- Added a writing style rule and a matching pre-delivery check item for labels that repeat their heading, their sentence, or the content of another label (#65)
- Added a formal written register rule that bans informal endings, colloquial words, and placeholder nouns (#65)
- Changed the end of every example list to an open-ended marker ("등" in Korean, "and so on" in English) (#65)
- Changed speaker-grouped meeting minutes to name each speaker once in a `##` header, with topic and keyword labels for the claims under it (#66)
- Added optional breakdown headers to meeting minutes, with `##` headers for topic and time grouping and `###` headers under each speaker header for speaker grouping (#66, #67)
- Added a meeting minutes rule and a matching pre-delivery check item against duplicating header information in the labels and sentences below (#66)

* 회의록 근거 줄의 기본 형식을 2단계 소제목 생략 형식으로 변경 (#60)
* 회의록 2단계 소제목이 필요한 근거의 예시(여러 개의 카테고리, 복잡한 개념) 추가 (#60)
* 회의록 향후 계획 줄의 형식을 쉼표 나열에서 후속 조치 서술 문장으로 변경 (#61)
* 회의록 향후 계획의 예시 문장(기한, 결과물 수령자, 결과물 포함) 추가 (#61)
* 헤더, 소제목, 불릿을 한 가지 기준으로 중복 및 누락 없이 분류하기 위한 작성 문체 규칙 및 산출 전 점검 항목 추가 (#63, #64)
* 소제목 사용 규칙(한 가지 기준으로 나뉜 항목 묶음은 전체 부착, 그 밖의 항목은 헤더와 문장에 없는 정보가 있을 때만 부착) 추가 (#65)
* 헤더, 문장, 다른 소제목과 내용이 겹치는 소제목을 정리하기 위한 작성 문체 규칙 및 산출 전 점검 항목 추가 (#65)
* 격식 문어체 작성 규칙(비격식 종결, 구어체 어휘, 빈자리 명사 미사용) 추가 (#65)
* 예시 목록의 끝 표기를 열린 목록 표기(한국어 "등", 영어 "and so on")로 변경 (#65)
* 발언자 기준 회의록의 발언자 이름 표기를 1단계 소제목 반복에서 발언자별 `##` 헤더 1회 표기(하위 소제목은 주제 및 키워드)로 변경 (#66)
* 회의록 세분화용 헤더의 선택 사용 방식(주제 기준 및 시간 기준은 `##` 헤더, 발언자 기준은 발언자 헤더 아래 `###` 헤더) 추가 (#66, #67)
* 하위 소제목 및 문장의 헤더 정보 중복을 막기 위한 회의록 규칙 및 산출 전 점검 항목 추가 (#66)

## 2026-11-04

### digest
- Added a `--probe` option that measures transcription speed on the machine and estimates the expected time per Whisper model (#54)
- Changed the transcription model choice from tiny by default to the model the user selects after seeing the expected time per model (#54)
- Added peak memory and a relative recognition accuracy grade to the Whisper model table (#54)
- Fixed audio decoding without ffmpeg by adding the PyAV version condition av<19 to the installation (#55)
- Added an explanation of the transcription model to the model choice guidance for users meeting it for the first time (#57)
- Changed the model recommendation to the fastest model that meets the accuracy the output needs and the recording conditions confirmed by the user (#57)

* 기기의 전사 속도 측정 결과로 Whisper 모델별 예상 시간을 계산하는 `--probe` 옵션 추가 (#54)
* 전사 모델 결정 방식을 tiny 기본 사용에서 모델별 예상 시간 안내 후 사용자 선택으로 변경 (#54)
* Whisper 모델 표에 최대 메모리 및 인식 정확도 상대 등급 추가 (#54)
* PyAV 버전 조건(av<19) 추가로 ffmpeg 미설치 환경의 음성 디코딩 실패 수정 (#55)
* 전사 모델 선택 안내에 처음 접하는 사용자를 위한 전사 모델 설명 추가 (#57)
* 전사 모델 추천 기준을 결과물에 필요한 정확도와 사용자가 확인한 녹음 상태를 충족하는 최단 시간 모델로 변경 (#57)

## 2026-11-02

### rfp-strategy
- Changed the competitor candidate search criteria (#52)

* 경쟁 후보 탐색 기준 변경 (#52)

## 2026-10-31

### digest
- Added steps that explain how to get captions for a video page address when the user asks, with official and lawful routes first (#46, #47)
- Added a step that carries out the caption method in the current environment after the user agrees (#47)
- Added a step that continues the workflow from step 2 with the .srt or .vtt captions obtained (#47)
- Changed the first section of meeting minutes into a meeting overview with the meeting name, purpose, date and time, and attendees (#48, #49)
- Added a default date and time format for meeting minutes, YYYY-MM-DD HH:MM-HH:MM, that follows the user's regional convention when it differs (#48)
- Added a question before writing meeting minutes that asks once for the unconfirmed meeting name, date and time, attendees, and speaker names (#48)
- Changed the meeting purpose from three to five lines to one concise simple sentence written from the transcript (#49)
- Removed the bold markup from the claim lines and next steps lines of meeting minutes (#50)
- Changed the level-2 label of meeting minutes to be used in cases where the evidence needs structuring (#50, #51)

* 사용자 요청 시 영상 페이지 주소의 자막 확보 방법을 공식적이고 합법적인 경로 우선으로 안내하는 절차 추가 (#46, #47)
* 사용자 동의 후 실행 환경에서 자막 확보 방법을 실행하는 단계 추가 (#47)
* 확보한 .srt나 .vtt 자막으로 작업 순서 2번부터 이어가는 단계 추가 (#47)
* 회의록 첫 절을 회의명, 회의목적, 회의일시, 참석자로 구성된 회의 개요로 변경 (#48, #49)
* 사용자 지역 관례를 우선하는 회의일시 기본 형식(YYYY-MM-DD HH:MM-HH:MM) 추가 (#48)
* 회의록 작성 전에 확인되지 않은 회의명, 회의일시, 참석자, 발언자 이름을 한 번에 묻는 단계 추가 (#48)
* 회의목적의 분량을 3-5줄에서 녹취록 기반의 1줄 단문으로 변경 (#49)
* 회의록 주장 줄 및 향후 계획 줄의 굵게 표시 삭제 (#50)
* 회의록 2단계 소제목의 사용 조건을 근거 구조화가 필요한 경우로 변경 (#50, #51)

## 2026-10-28

### biz-code-style
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)
- Added the 및 rule to the Korean text rules of the English edition (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)
* 영어판의 한국어 텍스트 규칙에 및 규칙 추가 (#44)

### biz-code-style-lite
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### digest
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### environment-analysis
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### environment-analysis-lite
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### logical-write
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### logical-write-lite
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### network-analysis
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### pref-architect
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### project-plan
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### rfp-strategy
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

### strategy-builder
- Changed the 및 rule exception that keeps 와 or 과 from comparisons and partners to relations between two nouns, such as 연계 and 격차, and partners of an action (#44)

* 및 규칙에서 '와', '과'를 유지하는 예외의 범위를 두 명사 사이의 관계(연계, 격차 등) 및 동작의 상대로 변경 (#44)

## 2026-10-27

### biz-code-style
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### biz-code-style-lite
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### digest
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### environment-analysis
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### environment-analysis-lite
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### logical-write
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### logical-write-lite
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)
- Removed the "A와 B" option for joining two items (#42)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)
* 2개 항목을 잇는 표현에서 "A와 B" 허용 삭제 (#42)

### network-analysis
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### pref-architect
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### project-plan
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### rfp-strategy
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

### strategy-builder
- Added a rule for Korean text that joins two parallel nouns with 및 in place of 와 or 과, except in idiomatic names (#42, #43)

* 관용 명칭 외의 대등한 명사 2개를 '와', '과' 대신 '및'으로 잇는 규칙 추가 (#42, #43)

## 2026-10-25

### biz-code-style
- Changed the scope for code to its classification structure (#37)
- Added an exception that applies the domain specification's category count and depth to code (#37)

* 코드의 적용 범위를 분류 구조로 변경 (#37)
* 코드의 항목 수와 계층 깊이에 도메인 명세 기준을 적용하는 예외 추가 (#37)

### logical-write
- Changed the scope for code to its classification structure (#37)
- Added an exception that applies the domain specification's item count and depth to code (#37)

* 코드의 적용 범위를 분류 구조로 변경 (#37)
* 코드의 항목 수와 계층 깊이에 도메인 명세 기준을 적용하는 예외 추가 (#37)

### onto-mece
- Changed the scope for code to its classification structure (#37)
- Added an exception that applies the domain specification's category count and depth to code (#37)

* 코드의 적용 범위를 분류 구조로 변경 (#37)
* 코드의 범주 수와 계층 깊이에 도메인 명세 기준을 적용하는 예외 추가 (#37)

### ontology-modeling
- Changed the scope for code to its classification structure (#37)

* 코드의 적용 범위를 분류 구조로 변경 (#37)

### skill-forge
- Added the SKILL.md frontmatter format to the build mode template (#38)
- Changed build mode to split work by output and assign each step to model judgment, a script, an external tool or a user checkpoint (#39)
- Added a final check and packaging in the .skill or zip format approved in the design as the last stages of build mode (#39)
- Changed the reference file rule to state in the body when each file is read (#39)
- Changed build mode to ask the user whether to run tests and whether to run them in a subagent or a separate session (#39)
- Removed framework selection, prompt output formats, documentation tables and the table of contents rule from build mode (#39)
- Removed the planning and consulting scope from the description and Combine mode (#39)
- Added a build mode rule to include instructions that call another skill or agent only when the user wants them, with a fallback for a missing target (#40)
- Changed the package format used when none is set from .skill to the recommended output format in the environment check table (#40)
- Added a step to confirm the target environment's skill registration steps when the chat window has no skill save feature (#40)
- Changed Combine mode to pick the simplest fitting pattern among single skill, chain, routing, split, dynamic split, review loop and autonomous run (#41)
- Changed the fixed default stage table of Combine mode to stages split by output with pass criteria for each stage (#41)
- Added a stop with options when a Combine mode stage fails its pass criteria, hits an error or reaches a limit (#41)
- Changed Combine mode to use subagents or separate sessions only when the user chooses them at plan approval (#41)
- Added an autonomous run option that asks the user for checkpoints, a stage limit and stop conditions (#41)

* 제작 모드 템플릿에 SKILL.md 프론트매터 양식 추가 (#38)
* 제작 모드의 설계 방식을 산출물 단위 업무 분해와 단계별 수행 주체 배정으로 변경 (#39)
* 제작 모드 마지막 단계에 최종 검사와 설계안에서 승인한 형식(.skill 또는 zip)의 패키징 추가 (#39)
* 참조 파일 규칙을 본문에 파일별 읽기 시점을 적는 방식으로 변경 (#39)
* 제작 모드 시험의 수행 여부와 서브 에이전트 실행 여부를 사용자에게 질의하는 방식으로 변경 (#39)
* 제작 모드의 프레임워크 선택, 프롬프트 출력 형식, 문서화 표, 참조 파일 목차 규칙 삭제 (#39)
* description과 조합 모드의 기획과 컨설팅 업무 한정 표현 삭제 (#39)
* 제작 모드에 다른 스킬이나 에이전트를 호출하는 지시는 사용자가 원할 때만 넣고 대체 동작을 함께 적는 규칙 추가 (#40)
* 형식 미지정 시 패키지 기본값을 .skill에서 실행 환경 판별 표의 권장 산출 형식으로 변경 (#40)
* 대화창에 스킬 저장 기능이 없는 환경에서 스킬 등록 절차를 사용자에게 확인하는 단계 추가 (#40)
* 조합 모드의 계획 방식을 단일 스킬, 순차 연결, 분기, 분할, 동적 분할, 평가 반복, 자율 진행 중 가장 단순한 유형의 선택으로 변경 (#41)
* 조합 모드의 고정 기본 단계 표를 산출물 단위 단계 분해와 단계별 통과 기준으로 변경 (#41)
* 조합 모드 단계의 통과 기준 미충족, 오류, 상한 도달 시 진행 중단과 선택지 제시 절차 추가 (#41)
* 조합 모드의 서브 에이전트와 별도 세션 사용 조건을 계획 승인 시 사용자 선택으로 변경 (#41)
* 자율 진행 선택 시 사용자 확인 지점, 단계 상한, 중단 조건의 질의 절차 추가 (#41)

### think-review
- Changed the scope for code to its classification structure (#37)
- Added an exception that applies the domain specification's category count and depth to code (#37)

* 코드의 적용 범위를 분류 구조로 변경 (#37)
* 코드의 항목 수와 계층 깊이에 도메인 명세 기준을 적용하는 예외 추가 (#37)

## 2026-10-24

### offline-deps-builder
- Changed the timing of the font redistribution check to the pre-sharing check (#36)
- Added a user confirmation step before connecting a substitute font (#36)

* 폰트 재배포 조건의 확인 시점을 공유 전 점검 단계로 변경 (#36)
* 대체 폰트 연결 전 사용자 확인 단계 추가 (#36)

## 2026-10-18

### biz-code-style
- Added a step that attaches GitHub repositories before accessing GitHub (#27, #28)

* GitHub 접근 전 GitHub 저장소 연결 단계 추가 (#27, #28)

### biz-code-style-lite
- Added a step that attaches GitHub repositories before accessing GitHub (#27, #28)

* GitHub 접근 전 GitHub 저장소 연결 단계 추가 (#27, #28)

### chart
- Added a step that attaches GitHub repositories before accessing GitHub (#26)

* GitHub 접근 전 GitHub 저장소 연결 단계 추가 (#26)

### offline-deps-builder
- Added a step that attaches GitHub repositories before accessing GitHub (#26)

* GitHub 접근 전 GitHub 저장소 연결 단계 추가 (#26)

### pref-architect
- Added a step that attaches GitHub repositories before accessing GitHub (#27)

* GitHub 접근 전 GitHub 저장소 연결 단계 추가 (#27)

## 2026-10-17

### Common
- Added SHA256SUMS.txt files with the checksums of the install packages to each skill folder (#24)
- Added a README note on building a dependency skill with offline-deps-builder where network access is blocked (#25)

* 스킬 폴더별 설치용 패키지의 체크섬을 담은 SHA256SUMS.txt 파일 추가 (#24)
* 네트워크 차단 환경에서 offline-deps-builder로 의존성 스킬을 생성하는 README 안내 추가 (#25)

### biz-code-style
- Added a rule that applies the commit message standard to PR messages (#22)
- Added a rule that keeps personal and company security information out of intermediate records (#22)

* 커밋 메시지 기준을 PR 메시지에도 적용하는 규칙 추가 (#22)
* 중간 기록에서 개인정보 및 사내 보안 정보를 제외하는 규칙 추가 (#22)

### biz-code-style-lite
- Added a rule that applies the commit message standard to PR messages (#22)
- Added a rule that keeps personal and company security information out of intermediate records (#22)

* 커밋 메시지 기준을 PR 메시지에도 적용하는 규칙 추가 (#22)
* 중간 기록에서 개인정보 및 사내 보안 정보를 제외하는 규칙 추가 (#22)

### pref-architect
- Added a rule that applies the commit message standard to PR messages (#22)
- Added a rule that keeps personal and company security information out of intermediate records (#22)

* 커밋 메시지 기준을 PR 메시지에도 적용하는 규칙 추가 (#22)
* 중간 기록에서 개인정보 및 사내 보안 정보를 제외하는 규칙 추가 (#22)

### slop-proof
- Changed the skill name from anti-slop to slop-proof (#23)

* 스킬 이름을 anti-slop에서 slop-proof로 변경 (#23)

## 2026-10-16

### chart
- Added a visual check loop that inspects the rendered image and renders again until no defects remain (#12)

* 결함 해소 시점까지 렌더링 이미지 검수와 재렌더링을 반복하는 시각 점검 단계 추가 (#12)

## 2026-10-13

### Common
- Added the first public release with the Korean and English editions of the skills

* 한국어판 및 영어판 스킬을 담은 최초 공개 버전 추가
