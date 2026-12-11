# Korean itemized-style grammar

Itemized items shorten text by omitting particles and predicates. Readers restore omitted elements from word order and meaning, so meaning survives only when the omitted elements can be restored. This file covers the endings, the range of particle omission, and item composition for itemized items that close with a nominal form or a noun. Apply the agreement and spelling rules in korean-sentence.md as well.

## Endings

Statement items in itemized style close with the nominal form of a predicate, '-(으)ㅁ', or with a predicative noun. Titles and item names are written as noun phrases and are not treated as sentences.

| Ending | Example | Restored as a sentence-style sentence |
|---|---|---|
| Nominal form of a predicate, '-(으)ㅁ' | 시범 운영을 완료함, 추가 검토가 필요함 | 시범 운영을 완료했다, 추가 검토가 필요하다 |
| Predicative noun | 시범 운영 완료, 추가 검토 필요, 다음 달 착수 예정 | 시범 운영을 완료했다, 추가 검토가 필요하다, 다음 달 착수할 예정이다 |
| Noun phrase (title, item name) | 추진 배경, 사업 개요 | Not a sentence, so no restoration |

- A predicative noun is a noun that becomes a predicate when followed by '-하다', '-되다', or '-이다' (추진, 완료, 필요, 부족, 증가, 예정, 계획, 전망).
- Statement items may mix '-(으)ㅁ' and predicative nouns. Both forms close a statement, so parallelism holds.
- End adjective predicates that have no predicative-noun form with '-(으)ㅁ' (수요가 많음, 비용이 높음).
- When converting an English list into itemized style, render statement items with the statement endings in the table above, and render titles and item names as noun phrases.

## Ending restoration test

Restore the end of the item into sentence style and check whether it yields a sentence with the intended meaning. To restore, add '-하다', '-되다', or '-이다' after the predicative noun or noun, or change '-(으)ㅁ' to '-다'. If this yields a sentence with the intended meaning, the item passes. If the intended meaning requires another predicate, such as '있다', '없다', '기대되다', or '우려되다', write that predicate in the item.

This test tells whether the final noun works as the predicate. A noun modified by an adnominal clause is often the head of a noun phrase whose predicate was omitted, so it often fails this test.

| Original | Restored sentence | Result | Revision |
|---|---|---|---|
| 목적 달성 필요 | 목적 달성이 필요하다 | Pass | No change |
| 목적을 달성할 필요 | 목적을 달성할 필요가 있다 | '있다' omitted | 목적 달성 필요 |
| 다음 달 착수 예정 | 다음 달 착수할 예정이다 | Pass | No change |
| 추가 비용이 발생할 가능성 | 추가 비용이 발생할 가능성이 있다 | '있다' omitted | 추가 비용 발생 가능성 있음 |
| 업무 처리 시간 단축 효과 | 업무 처리 시간 단축 효과가 기대된다 | '기대되다' omitted | 업무 처리 시간 단축 효과 기대 |

## Minimal adnominal clauses

An adnominal clause (관형절) is a clause whose predicate ends in an adnominal ending ('-는', '-(으)ㄴ', '-(으)ㄹ', '-던', and so on) and modifies the noun that follows. An adnominal clause adds one more subject-predicate relation to the item and puts the content to deliver in a modifier position. In itemized style, keep adnominal clauses to a minimum and write the same content as a nominal clause (명사절, a clause whose predicate ends in a nominal ending such as '-(으)ㅁ' or '-기') or as a predicative noun phrase.

| Position | Criterion | Original | Revision |
|---|---|---|---|
| Titles and item names | No modifier that ends in an adnominal ending | 변화하는 시장 환경, 새로운 지원 제도, 지원 대상을 확대하는 방안, and so on | 시장 환경 변화, 신규 지원 제도, 지원 대상 확대 방안, and so on |
| End of a statement item | Turn the predicate of the adnominal clause into the ending of the item | 승인 절차가 중복되는 구조, 다음 달 착수할 예정, and so on | 승인 절차가 중복됨, 다음 달 착수 예정, and so on |
| Inside a statement item | Convert when the meaning stays the same | 이용자가 감소한 사실을 확인, and so on | 이용자 감소를 확인, and so on |

- When the form left after deleting only the adnominal ending does not restore to a natural sentence, replace it with another expression of the same meaning. For example, "건강한 산업 생태계" ("a healthy industrial ecosystem") reads as "the ecosystem of the health industry" once only the ending is deleted, so revise it to "산업 생태계의 건전성" ("the soundness of the industrial ecosystem").
- In a statement item, keep an adnominal clause that limits the modified noun so that converting it changes the meaning (삭제할 파일, and so on).
- In correction mode, revise a form that departs from this criterion by the same steps as a grammar error, and enter '관형절' (adnominal clause) in the type column of the correction summary.

## Range of particle omission

- Subject and object particles directly before a predicative noun may be dropped. '보고서를 제출' shortens to '보고서 제출', and '예산이 부족' to '예산 부족'.
- Keep adverbial particles ('에', '에서', '에게', '(으)로', '와/과', '보다', '부터', '까지'). Word order alone cannot restore relations of place, counterpart, means, or comparison.
- When an item contains both the agent and the target of an action, keep the agent's particle.
- When nouns run together without particles, each pair of neighboring nouns must read with one relation. If a pair reads with two or more relations, restore '의' or a case particle, or add a predicate.

| Original | Relations it can be read with | Revision |
|---|---|---|
| 협력 기관 자료 공유 | shared to the institution (에), shared with the institution (와), the institution's data shared (의) | 협력 기관에 자료 공유 |
| 지자체 주민 의견 수렴 | the local government collects opinions (가), the opinions of the local government's residents are collected (의) | 지자체가 주민 의견 수렴 |
| 학생 교사 평가 | students evaluate teachers (이), students and teachers are evaluated (와) | 학생의 교사 평가, or 학생과 교사 평가 |

## Agreement between voice and particles

After the object particle '을/를', use the active form ('-함' or an active predicative noun). When the subject particle '이/가' attaches to the target of the action, use the passive form ('-됨' or the nominal form of a passive verb). A predicative-noun ending does not mark active or passive, so if the target noun carries '이/가', end with '-됨'.

| Original | Revision |
|---|---|
| 자료를 제출됨 | 자료를 제출함, or 자료가 제출됨 |
| 계약이 체결함 | 계약을 체결함, or 계약이 체결됨 |
| 예산이 확보 | 예산 확보, or 예산이 확보됨 |

## Tense and aspect

- '-(으)ㅁ' marks tense when it follows '-었-' or '-겠-' (완료하였음, 협조하겠음).
- A predicative-noun ending does not mark tense. When the time changes the meaning, add a time expression (2026년, 상반기) or a noun that marks aspect (완료, 중, 예정).
- Items at the same level that describe the same time use the same way of marking tense.
- Match tense markers ('-었-', '-겠-') and nouns that mark aspect to the time of the event. Classify the time of the event by the tense rules in korean-sentence.md.

| Original | Revision that states the time |
|---|---|
| 시범 운영 | 2025년 시범 운영 완료, 시범 운영 중, 2026년 시범 운영 예정 |

| Evidence for the time | Original | Revision |
|---|---|---|
| '내년 상반기' in the same item | 내년 상반기 실태 조사를 완료하였음 | 내년 상반기 실태 조사를 완료할 예정임 |
| '지난해' in the same item | 지난해 시범 운영을 실시하겠음 | 지난해 시범 운영을 실시하였음 |
| '2027년', later than the time the output was written (2026) | 2027년 통합 시스템 구축 완료 | 2027년 통합 시스템 구축 완료 예정 |

## Item composition

- Put one predicate in each item. The ending at the end of an item serves as the predicate of the whole item, so a second predicate stays in a connective form and tends to break the agreement between the ending and the particles. Split two facts into two items.
- Keep items at the same level in either sentence style or itemized style. Different endings make content at the same level read as different kinds of information.
- Judge parallelism within one level. Levels may differ in form, for example heading-style items at the upper level and statement items at the lower level.

| Original | Revision |
|---|---|
| 예산 확보하고 인력 충원 | 예산 확보 (first item), 인력 충원 (second item) |
