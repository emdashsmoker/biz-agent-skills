# Criteria for diagram text

Read this when you write or correct the title, headline, label, summary, the text of facts, the labels of relations, and the names of groups and stages in a code map. The readers of a diagram are people in a meeting who do not read the code. A box holds only a few lines, so one word or one particle sets the impression of the diagram. A sentence with a grammar error or a name with a modifying clause stands out on the screen and lowers trust in the whole diagram.

The criteria apply to every diagram language. The parts marked "for diagrams in Korean" cover the grammar and the itemized style of Korean, and they keep their Korean examples.

## Test questions

After you write a sentence, check it with the questions below and rewrite any sentence that does not pass.

| Question | Passes when |
|---|---|
| So what does it mean? | The point can be stated from the sentence alone, without looking at another page or the code |
| Why can we say so? | The code location, business rules and relations of the element show the basis |
| Whose point of view is it? | The sentence sounds odd with "The author" as its subject. If it sounds natural, it is a statement about the work itself, so replace it with content for the reader or delete it |
| Does it expand to a full sentence? | Putting back the omitted words gives a natural sentence with the intended meaning |

## Style

Write every text in the short form that diagram boxes use, and use the same form for headlines, element descriptions, business rules and relation labels. The text in a box is read as items, so long full sentences take up space and make the style differ from page to page.

For diagrams in English, use the forms below.

| Text | Form | Example |
|---|---|---|
| headline | A sentence in the present tense with a subject and a verb | "Leave requests are reviewed in order of request date" |
| Element name in a business process diagram | A phrase that starts with a base-form verb, about 32 characters or fewer | "Review remaining days" |
| Element name in an architecture diagram | A noun phrase, about 32 characters or fewer | "Request store" |
| summary | A phrase that starts with a present-tense verb | "Creates a review request from the employee number, leave type and dates" |
| facts | A short sentence in the present tense that states a condition and an action | "Requests are approved if enough days remain" |
| Group and stage names, relation labels | A short noun phrase | "Leave service", "Not enough days" |

- Use sentence case, and leave out the period at the end.
- Keep one form for each kind of text within a document.

For diagrams in Korean, write itemized sentences that end in a nominal form ('-ㅁ', '-음') or a verbal noun (승인, 확인, 통보 and others).

| Ending | Rewrite |
|---|---|
| '-다' ending | "휴가 신청은 신청일 순서로 심사된다" → "휴가 신청은 신청일 순서로 심사" |
| Polite ending | "결과를 통보합니다" → "결과를 통보" |
| Statement of a state or judgment | "승인할 수 있다" → "승인 가능", "오류가 발생했다" → "오류 발생" |

- Use the same ending within a document and leave out the period at the end.
- Write element, group and stage names as noun phrases. Keep an element name to 16 characters or fewer so that it fits on one or two lines of the box.
- For diagrams in other languages, follow the diagram conventions of that language.

## Grammar

Short text omits words, so grammar errors occur easily. Check every sentence in the order below.

| Check | How | Rewrite |
|---|---|---|
| Expansion | Put back the omitted subject, article or verb and read the sentence. Correct it if it sounds odd or the meaning changes | "Approval possibility occurrence" → "Approval possible" |
| Agreement | Read the verb with its subject, object and modifiers one at a time. Check the number of the verb and whether it is active or passive | "Request are rejected" → "Requests are rejected" |
| Prepositions | Keep the prepositions that show a relation, such as "to", "from", "with", "by" and "than" | "Partner data sharing" → "Shares data with the partner" |
| Parallel form | Use the same grammatical form for parts joined by "and" or "or", and for the element names and descriptions on one page | "Checks days and deduction of days" → "Checks and deducts days" |
| Number of verbs | Use one main verb per sentence. If there are two, keep the main action or divide the sentence | "Checks the request, reviews it and notifies" → "Reviews remaining days after checking the request" |
| Tense | Write the current behavior of the code in the present tense. Use the past or the future only when the code shows it | "Will notify the result" → "Notifies the applicant of the result" |
| Spelling | Follow a standard dictionary. If two spellings are allowed, use one of them throughout the document | "cancelled" and "canceled" mixed → "canceled" |

- A string of nouns can be read in several ways. Put back the prepositions so that it has one meaning. Example: "Applicant employee remaining day check" → "Check of the applicant's remaining days"

For diagrams in Korean, check the points below as well.

| Check | How | Rewrite |
|---|---|---|
| Expansion | Add '-하다', '-되다' or '-이다' to the ending, put back the omitted particles and read the sentence | "목적을 달성할 필요" → "목적 달성 필요", "추가 비용 발생 가능성" → "추가 비용 발생 가능" |
| Agreement | Read the predicate with the subject, object and adverbials one at a time. Check that active and passive forms fit the particles | "자료를 제출됨" → "자료가 제출됨", "신청 일수는 한도를 확인" → "신청 일수의 한도 초과 여부를 확인" |
| Particles | Omit subject and object particles only when one reading is possible. Keep particles that show a relation, such as '에', '에서', '와', '로' and '보다' | "협력 기관 자료 공유" → "협력 기관에 자료 공유" |
| Parallel form | Use the same form for parts joined by '및' or '와' | "일수 확인 및 잔여 일수를 차감" → "일수 확인 및 잔여 일수 차감" |
| Number of predicates | Use one predicate per sentence | "신청을 확인하고 심사하며 통보" → "신청 확인 후 잔여 일수 심사" |
| Tense | Write the current behavior without a tense marker | "결과를 통보할 예정" → "결과를 통보" |
| Spelling | Follow the standard rules for spelling and spacing | "승인 되지않음" → "승인되지 않음" |

- Put back the particles in a string of nouns. Example: "신청 직원 잔여 일수 확인" → "신청 직원의 잔여 일수 확인"
- Change double passives ('되어지다', '보여지다' and others) to '되다' and '보이다'.

## Modifying clauses

A modifying clause is a clause that modifies a noun, such as a relative clause ("requests that were approved") or a participle phrase ("a process handling requests"). It adds one more subject and verb to the sentence and hides the content in the position of a modifier. In the short lines of a box, a line break separates the clause from its noun, which makes it even harder to read.

- Do not use modifying clauses in the title, headlines, element names, group names and stage names.
- In summary, facts and relation labels, rewrite the same content in one of the ways below.
- Write names that are fixed in the field, such as official names and established terms, in their original form even if they contain a modifying clause.

| Way to correct | Rewrite |
|---|---|
| Turn it into a noun phrase | "A process that changes the dates" → "Date change" |
| Divide it into a condition and an action | "Requests that lack remaining days are rejected" → "Requests are rejected if remaining days are short" |
| State the criterion as a noun | "Reviews start with the request that came first" → "Requests are reviewed in order of request date" |
| Replace it with one word | "Employees who are not registered" → "Unregistered employees", "Requests that were canceled" → "Canceled requests" |
| Divide the sentence or the element | "A step that handles requests that received approval" → element "Handle approved requests" and business rule "Only approved requests are handled" |

If shortening changes the meaning, use another expression with the same meaning.

For diagrams in Korean, a modifying clause (관형절) is a clause whose predicate ends in '-는', '-(으)ㄴ', '-(으)ㄹ' or '-던' and modifies the noun after it.

- Treat forms that end in a final consonant, such as '승인할', '확정한', '담긴', '받은', '마친' and '빈', and adjectives that modify a noun, such as '같은', '빠른' and '새로운', as modifying clauses too. The text notes find only some of the forms that end in a final consonant, so check them yourself. The text notes find '-한' forms in the title, headlines and names without a word list.

| Way to correct | Rewrite |
|---|---|
| Turn it into a noun phrase | "변화하는 시장 환경" → "시장 환경 변화", "기간을 변경하는 처리" → "기간 변경" |
| Divide it into a condition and an action | "잔여 일수가 부족한 신청은 반려 처리" → "잔여 일수가 부족하면 신청을 반려 처리" |
| State the criterion as a noun | "신청일이 빠른 신청부터 심사" → "신청일 순서로 휴가 신청을 심사" |
| Replace it with one word | "등록되지 않은 직원" → "미등록 직원", "남은 일수" → "잔여 일수", "취소된 신청" → "취소 신청" |
| Divide the sentence or the element | "승인을 받은 요청을 처리하는 단계" → element "승인 요청 처리" and business rule "승인 완료 요청만 처리" |

If deleting only the ending changes the meaning, use another expression. For example, "건강한 산업 생태계" becomes "산업 생태계의 건전성".

## Statements about the work itself

These are sentences that describe the diagram itself, how it was made, the method of analysis, the tools used, the user's request or the reader, instead of what the code does. The reader looks at the diagram to learn how the code behaves, so such sentences only take up lines in the box. This applies to every string in the code map: the title, headlines, element names and descriptions, business rules, relation labels, group and stage names, exclusion reasons and others.

| What the sentence describes | Rewrite |
|---|---|
| The diagram or the page itself | "This diagram shows how leave requests are handled" → "Leave requests pass through receipt, review and notice" |
| The making of the diagram and the method of analysis | "Code analysis shows that remaining days are checked first" → "Remaining days are checked first", "Organized around the main functions" → delete |
| The user's request and the reader | "Covers only the review as requested", "Simple explanation for non-developers" → delete |
| The author's judgment and reservations | "Needs confirmation", "Presumably", "This part is important" → delete and put it in the report |
| Announcement of what follows | "Handled as follows", "Consists of the steps below" → state the content directly |

- If a sentence sounds natural with "The author" as its subject, it is a statement about the work itself. Delete it if the reader learns the same without it.
- Put explanations of what the code does not settle, the defaults applied, the parts left out of the scope and so on in the report to the user, not in the diagram.
- Write an exclusion reason as what the code does. Examples: "Import statements", "Test code", "Leave type registration procedure"

## Internal terms

The terms that this skill and its scripts use for the work are unknown to the reader. Do not use the terms below in strings that go into the diagrams and the code reference tables. Apply the same criterion to the report to the user.

| Internal term | Words for the reader |
|---|---|
| code map, map | diagram, source data of the diagram |
| assigned, unassigned, target line | code lines shown in the diagram, code lines neither shown nor excluded, code line |
| scope digest | scope check number |
| verification passed | matches the source code |
| text notes, relation candidates | Do not use |
| Item names such as headline, label, summary, facts, anchors and kind | concluding sentence, element name, description, business rules, code locations, element kind |
| The name of this skill, script names, names of the reference documents and so on | Do not use. If the code under analysis is an agent skill repository, "skill" refers to the subject and is the reader's term, so use it |
| Names of the notation and the checking methods used in the work | Do not use. Show only the result in the diagram |

- If the code under analysis has an identifier with the same word, write it as it is, as a proper name in the code.

## Expression

| Criterion | Reason | Rewrite |
|---|---|---|
| State the content on the spot | If only a number, page or abbreviation is given, the reader has to look for the target | "See B2" → "Reviews requests by remaining days" |
| State the items instead of their number | With "three routes" or "4 channels" the reader has to read the items to get the meaning. If the number is a value in the rule (requests allowed per year, approvers required and so on), write the number | "Results go out by three routes" → "Results go to the applicant notice, the attendance record and the rejection email" |
| Use the reader's business terms | Only developers understand implementation terms. The code locations in the code reference tables convey them | "The handler dispatches the command" → "Passes the received request to the responsible procedure" |
| State who acts and what they do | If work is described like the operation of a machine, the actor and the action are not visible | "Takes request data as input and outputs a result" → "Checks the request and notifies the applicant of the decision" |
| Write the name of the target | "Thing", "part", "this" and the like do not tell what is meant | "Handles the part where errors occur" → "Rejects requests with an unregistered leave type" |
| Show relations with words | Joining words with slashes, middle dots or arrows omits the relation between them | "Receipt/check" → "Receipt and check", "Request→review" → "Reviews the request by remaining days" |
| State the facts directly | Intensifiers such as "very", "key" and "innovative" and absolute statements can be deleted without changing the meaning | "Very important validation step" → "Checks whether the dates overlap the work schedule" |
| State only what applies | "Y rather than X" makes the reader read X first | "Batch processing rather than immediate processing" → "Processed together once a day" |
| Use formal written words | Colloquial words do not suit meeting material | "Kicks it out of the list" → "Removes it from the list" |
| Use one term for one thing | The reader takes different words for different things | "leave", "vacation" and "time off" mixed → "leave" |
| Vary the start and the end of neighboring sentences | When neighboring sentences start or end with the same word, shared content is repeated | All descriptions start with "Handles" → state what each element does |

- In diagrams in Korean, replace nominal forms of native verbs such as "넣음", "뺌", "줄임" and "끔" with verbal nouns: "목록에서 뺌" → "목록에서 제외", "색상 표시를 끔" → "색상 표시 해제".
- An architecture diagram may use terms that describe the composition, such as store, interface and layer. Write a business process diagram in terms of business actions.
- Replace terms that the reader does not know with plain words. Keep a term if replacing it changes the meaning, and explain it once in the element description. If the explanation does not fit in the box, move another business rule of that box to table_only to make room. Choose plain words that are still formal.
- Write proper names in the code (file names, identifiers, names of external services and so on) in their original form.

## Criteria by kind of text

### headline

- Write the conclusion that the reader takes from the page as one sentence with a subject and a predicate, in the form given in the style section. A title that names only the subject, such as "Leave request procedure", does not deliver a conclusion.
- Keep it to a length that reads on one line. About 80 characters in English and about 50 characters in Korean make one line.
- Write a judgment that covers all the items instead of listing them. For example, "Leave requests are reviewed in order of request date" starts a discussion better than "There are receipt, review and notice steps".
- Limit the conclusion to what the elements, relations and business rules on that page show. The code does not show the design intent or ratings of strengths and weaknesses, so leave them out.

### label (element name)

- Write a phrase that holds one subject.
- Name step and decision elements by the business action ("Receive leave request") and other elements by the role ("Request store", "Department head").
- Use the same form for the names on one page. Change names that translate identifiers literally into the reader's business terms.

### summary (element description)

- State what the element does with one verb.
- Do not repeat words of the element name. If the name is "Receive leave request", write what the name does not say, such as "Creates a review request from the employee number, leave type and dates".
- Keep it to an amount that fits on one or two lines in the box.
- The box of an element with child elements also shows their names, so describe what the child elements accomplish together.

### facts (business rules)

- Write one rule as one sentence that shows the condition and the action. Example: "Requests are approved if the remaining days cover the requested days"
- Write numbers and string values as they are in the code, with their units. Do not write figures that are not in the code. For notation that the reader cannot read at once, such as octal, hexadecimal and bit groups, and for values that represent colors, characters, device commands and so on by number, write out the meaning by the criteria in the assembly section of references/code-forms.md and keep the original in the token of the evidence.
- Choose only rules that the reader will discuss. For processing such as format conversion or logging, the element description is enough.

### Labels of relations

- Write the condition ("Not enough days") or what is passed on ("Rejection notice") as a short noun phrase. It is shown in the box as "(label) number and name of the target element", so leave arrows and the name of the target out of the label.
- Replace words such as "related" and "linked", which show neither direction nor type, with the actual relation.

### Names of groups and stages

- Divide the groups on one page by one criterion. On a page divided by responsible party, do not mix in a group by another criterion, such as "Exception handling".
- Write a stage name as a noun for a business action that shows the order. If you divide columns by branch, name each column by the condition or result of the branch ("Approval notice", "Rejection notice" and so on). The position of the column already shows numbers such as "Step 1" or "STAGE 2".

## Handling text notes

verify_map.py prints text notes together with the verification result when the language of the code map is `ko`. Text notes are the places of sentences with a suspected '-다' ending, statement about the work itself, internal term, modifying clause, mismatch between particle and predicate, declared count, expression that points to another place, words joined by symbols, implementation term and so on. For diagrams in English and other languages, check every sentence by reading it.

- Text notes tell you where to look again, and they can include correct sentences. They also report words that overlap with terms of the code under analysis or fixed names (absolute path, gateway, skill and so on). Judge each place by the criteria above and rewrite it or leave it.
- The regular expressions find only some of the grammar errors and modifying clauses. Check every sentence yourself in the order of the grammar section. Headlines that name only the subject, names that translate identifiers literally, repetition between neighboring sentences and the like also need to be checked by reading.
- Correcting a sentence changes the line breaks in the rendered result, so render again and repeat the visual review.
