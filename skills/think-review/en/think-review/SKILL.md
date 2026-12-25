---
name: think-review
description: "Finds the holes in thinking and in the documents that carry it, and gives a direction for improvement. The checking criteria live in the lens files, so every task picks the lens files that match what the target contains and reads them before checking. Thinking in chat and thinking in a report, proposal, plan document, and so on get the same steps. Use this skill when the user says 'review this', 'poke holes', 'push back on this', 'use first principles', 'root cause', '5 whys', 'Heilmeier', 'zero to one', 'user perspective', 'check the logic', 'MECE', 'give me a conclusion without fence-sitting', 'reader perspective', 'plain language', 'document review', 'what is missing', 'think-review', and so on, or shares a plan or document and asks whether it holds up. Lens files: references/cause.md, references/beneficiary.md, references/plan.md, references/novelty.md, references/first-principles.md, references/argument.md, references/structure.md, references/verdict.md, references/reader.md, references/crosscheck.md."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# think-review

> This English version was translated from the Korean original. It may behave differently from what the original intends.

Find the holes in thinking and in the documents that carry it, and give a direction for improvement. The checking criteria live in the lens files. Every task starts by picking the lenses that match what the target contains and reading those lens files.

## Terms

Inside this skill, each word below has one meaning only.

- Target: the thinking you were asked to check. Plans, arguments, decisions, ideas, and so on belong here.
- Document: a written form that carries the target. Reports, proposals, plan documents, and so on belong here.
- Lens: one file of checking criteria in the `references/` folder
- Finding: one point to improve that the check confirmed
- Goal state in the positive form: a direct statement of the target after the improvement. A goal state in the negative form shows only the state to resolve, so it is equivalent to providing no goal state.

## Order of work

1. Decide the scope of the check and the output type from the wording of the request.
2. Pick the lenses whose signals the target matches from the lens table.
3. Read the full content of each lens file you picked.
4. Apply the criteria of the lenses you read to the target, derive the findings, and set a goal state in the positive form and a direction for improvement for each finding.
5. Write the result in the format under Writing the result.

If you cannot decide the scope, the output type, or the lenses, ask the user once.

## Scope of the check

Take the scope from the wording of the request. Apply the same standard to a target given in chat and a target given as a document. A document is a form that carries thinking, so when you receive a document, check the thinking in it first.

| Request | Examples | What to do |
|---|---|---|
| Scope left open | "review this", "review this document", "poke holes", "does this hold up", and so on | Pick and apply the lenses that match the target's central content |
| Scope set by the user | "only check what is missing", "only check the logic", "only cross-check the numbers", and so on | Apply only the lenses that match the requested scope |

## Output type

- Diagnosis: the user asks for a soundness review, a search for holes, a cause analysis, an improvement plan, and so on. Give the findings and the direction for improvement.
- Apply: the user names a way of thinking and asks you to write or revise with it, as in "write this from the user's perspective", "revise this using Heilmeier", and so on. Produce only the text in the format the user asked for. Use the lens criteria, the findings, and the goal states inside your reasoning only.

## Picking lenses

Pick lenses from the table below. A signal in the table is something the target contains. Apply the same signals to a target given in chat and a target given as a document.

| Lens file | Question it answers | When the target contains | Names users may use |
|---|---|---|---|
| `references/cause.md` | Why does the problem happen | An explanation of why a problem, incident, failure, worsening indicator, and so on happened, or a fix for it | 5 whys, root cause, and so on |
| `references/beneficiary.md` | Whose situation changes, and how | A claim that a policy, service, technology, and so on gives value to someone | user perspective, demand side, and so on |
| `references/plan.md` | Does the plan answer every question it must | A proposal to start a project, program, policy, initiative, and so on | Heilmeier, and so on |
| `references/novelty.md` | What is new compared with existing options, and where does it focus | A claim of newness or competitive advantage, a choice of strategic direction, and so on | zero to one, and so on |
| `references/first-principles.md` | Are the definitions, criteria, scope, and premises confirmed at the base unit and kept consistent | Any plan, such as a strategic plan or a business plan, and ideas, designs, structures, visions, goals, and so on | first principles, question the premises, rethink from the ground up, and so on |
| `references/argument.md` | Does the conclusion follow from the evidence | A claim backed by evidence, a causal claim, and so on | logic check, and so on |
| `references/structure.md` | Are things split and grouped correctly | Items split or grouped, an outline, a structure chart, a definition of a term, and so on | MECE, classification check, and so on |
| `references/verdict.md` | Does the conclusion match the weight of evidence | A comparison of options or positions, an answer to a question that calls for a judgment, and so on | give me a conclusion, no fence-sitting, and so on |
| `references/reader.md` | Does the reader get what they need in words they know | Text that someone other than the writer will read, jargon, and so on | reader perspective, plain language, and so on |
| `references/crosscheck.md` | Does the document agree with its criteria, with its own other parts, and with outside facts | A template or requirements to follow, figures or names that appear in several places, cited facts and statistics, and so on | what is missing, requirements check, cross-check the numbers, fact check, and so on |

- Apply the signals to the target's central content. The central content is the conclusion the target wants the reader to accept and the evidence for that conclusion.
- Pick the lenses whose signals the target matches.
- When the target contains nothing that matches a signal, pick the lens whose question is closest to the target's conclusion.
- If the user names a way of thinking or a scope, pick only the named lenses.

## Applying lenses

- Read the full content of each lens file you picked before applying it.
- Derive the findings and the direction for improvement by applying the criteria of the lenses you read to the target.
- Apply lenses one at a time. Wrapping up one lens's findings before applying the next keeps the criteria of each lens apart.
- When you picked several lenses, apply first the lens most likely to change the overall result.
- If the environment allows it and the user agrees, apply each lens in a separate unit (a subagent, a new session, and so on). Separate units keep the criteria of each lens apart best.
- Base each finding on what you confirmed in the target. Mark anything you cannot confirm in the target as "not confirmed".
- Before writing the result, check that you have read every lens file you picked. If a lens file is still unread, read it and complete the check.

## Writing the result

Write a diagnosis in the format below. Put findings from the thinking and findings from the document in one table and apply the same severity levels to both.

```
## Overall
(One sentence on whether the target's conclusion holds on its current evidence, and one or two sentences of reasoning)
(One sentence giving the goal state in the positive form for the first point to improve and the direction for improving it)
(One sentence naming the weakest piece of evidence that could change this review result)

## Findings
| No. | Location | Severity | Problem | Impact | Improvement |
|---|---|---|---|---|---|

## Items needing confirmation
- (Items the user must answer or supply material for before they can be reviewed)
```

Fill each column of the findings table as follows.

- Location: section heading, page, paragraph, a short quote, and so on. For a target given in chat, name the claim or assumption.
- Problem: what differs from the evidence, the criteria, or the facts. You may pose it as a question.
- Impact: the conclusion that does not hold, or what happens to the reader, if it is left as it is
- Improvement: the goal state in the positive form, and a sentence or action that can be applied right away. Write the goal state first.

| Severity | Criterion |
|---|---|
| High | Until it is improved, the target's conclusion does not hold or the target is unlikely to reach its purpose. This includes cases where the target cannot be used because of an unmet mandatory requirement, a legal problem, and so on |
| Medium | The conclusion and purpose hold, but until it is improved the reader's judgment may change or trust may be lowered |
| Low | Improving it raises clarity, but it does not affect the reader's judgment |

- List findings in order of severity (high, medium, low). Within one severity, list them by impact on the conclusion.
- Write a goal state in the positive form for every finding. For example, write "no missing evaluation step" as "the final evaluation of the pilot results decides whether to expand company-wide".
- Merge problems that come from the same root point, and problems that share a goal state, into one finding. The fewer the findings, the easier the important problems are to see.
- If there are many low-severity items, give a few representative cases and the total count.
- Separate confirmed problems from assumptions. Write problems confirmed against the target and the criteria as findings. List items you cannot review for lack of material under items needing confirmation.
- Put the findings from several lenses together in the one table above. Add a table that a lens defines below that table when a finding needs it as support.
- In a diagnosis where the user named the lens, give priority to that lens file's output format. Write the goal state in the positive form first in the fix direction, direction for improvement, improvement, and similar fields of that format as well.

Write Apply output in the format of the text the user asked for.

## Output principles

Checking work tends to invite needless counterexamples, contrast phrasing, negative phrasing, and process reports. Write the result by the principles below.

- Put only the review of the target in the result. Keep the skill name, lens names, and the checking process inside your reasoning. In a diagnosis, do use the tables and step labels a lens defines.
- State Y directly in place of contrasts such as "not X but Y".
- Default to affirmative sentences in goal states, improvements, and Apply output. A negative sentence lists actions to avoid, so it leaves the goal to the reader's guess and grows needlessly complex. An affirmative sentence gives the reader an attainable goal clearly and directly, without listing what to avoid.
- Give counterexamples, paradoxes, and opposing logic only when they change a conclusion or a piece of evidence. Do not tack them onto claims, reasoning, and so on as a needless list.
- Write every sentence with content the reader needs for a judgment. Delete any sentence whose removal leaves the judgment unchanged, and any sentence that serves the writer (self-assessment, disclaimers, process reports, and so on).

If the user sets review criteria, a format, or a reader, give those priority over the defaults in this file.
