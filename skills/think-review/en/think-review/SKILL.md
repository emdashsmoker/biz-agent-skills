---
name: think-review
description: "Checks thinking and the documents that carry it from first principles. Runs a base check that questions definitions, criteria, scope, and premises down to their smallest units, then reads the specialized lenses that match what the target contains. Thinking in chat and thinking in a document get the same steps: holes in the plan, argument, or decision first, then gaps, inconsistencies, errors, and compliance by the cross-check lens. Use this skill when the user says 'review this', 'poke holes', 'first principles', 'root cause', '5 whys', 'Heilmeier', 'zero to one', 'user perspective', 'check the logic', 'MECE', 'give me a clear conclusion', 'plain language', 'document review', or 'think-review', or shares a plan or document and asks whether it holds up. Lens files: references/cause.md, references/beneficiary.md, references/plan.md, references/novelty.md, references/argument.md, references/structure.md, references/verdict.md, references/reader.md, references/crosscheck.md. Read lens files after the base check, one after another."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# think-review

> This English version was translated from the Korean original. It may behave differently from what the original intends.

Check thinking and the documents that carry it from first principles. The base check examines premises, definitions, criteria, and scope. Then the specialized lenses that match what the target contains dig deeper.

## Terms

Inside this skill, each word below has one meaning only.

- Target: the thinking you were asked to check. Plans, arguments, decisions, and ideas belong here.
- Document: a written form that carries the target. Reports, proposals, and plan documents belong here.
- Lens: one specialized thinking file in the `references/` folder
- Finding: one problem found during a check

## Deciding the task

Decide the scope of the check, the output type, and the lenses to read first. If you cannot tell, ask the user once.

Take the scope from the wording of the request. Apply the same standard to a target given in chat and a target given as a document. A document is a form that carries thinking, so when you receive a document, check the thinking in it first.

| Request | Examples | What to do |
|---|---|---|
| Scope left open | "review this", "review this document", "poke holes", "does this hold up" | Run the base check, then apply the lenses that match the target's central content |
| Scope set by the user | "only check what is missing", "only check the logic", "only cross-check the numbers" | Apply only the lenses that match the requested scope |

Pick the lenses to read from the table under Adding lenses. A signal in that table is something the target contains. You can see it before any checking, so pick the lenses regardless of what the base check finds.

The output types are as follows.

- Diagnosis: the user asks for an evaluation, diagnosis, cause analysis, grade, or improvement plan. Report findings.
- Apply: the user names a way of thinking and asks you to write, revise, or review with it, as in "write this from the user's perspective" or "revise this using Heilmeier". Produce only the text in the format the user asked for. Use the checks inside your reasoning only.

When a named way of thinking and a review request come in the same sentence (for example, "review this through the 5 whys"), treat it as Apply.

## Base check

Every task starts here. Finish it before using any lens, so that a lens's framing does not steer the judgment first.

1. Question every premise before you answer. This includes the user's words, your own knowledge, common sense, statements by authorities, famous frameworks, marketing terms, and trends. Questioning means checking the evidence. Accept a premise once its evidence holds.
2. Ask why it is being done, what is being done, how it is done, what the definition is, what the criterion is, and where the scope ends.
3. Check whether the definitions, criteria, and scope are set at the smallest unit. If you can restate them as facts or observations that cannot be split further, they have reached the base unit.
4. Check that each definition, criterion, and scope keeps the same meaning to the end. An argument whose conclusion shifts because a meaning shifted midway is wordplay.
5. Ask whether the target solves the right problem in the first place. If the real purpose behind the request differs from the problem the target solves, that gap is the first finding.
6. Trace the problem to its root before proposing a fix. The root is the point where a change stops the same problem from coming back. Stop tracing when asking "why" again yields no new facts, or when the answer moves into an area the target cannot control.
7. Run the third-party test. A person outside the field should be able to read the conclusion and its evidence and be persuaded. If you cannot persuade that person, rebuild the conclusion.

Do not fill gaps in the target with guesses. Mark anything you cannot confirm as "not confirmed". Search the web only when the user asks for it or allows it.

## Adding lenses

After the base check, read the lenses you picked while deciding the task. When the user names a way of thinking or a scope, read the named lens. Apply the signals the same way to a target given in chat and a target given as a document.

| Lens file | Question it answers | When the target contains | Names users may use |
|---|---|---|---|
| `references/cause.md` | Why does the problem happen | An explanation of why a problem, incident, failure, or worsening indicator happened, or a fix for it | 5 whys, root cause |
| `references/beneficiary.md` | Whose situation changes, and how | A claim that a policy, service, or technology gives value to someone | user perspective, demand side |
| `references/plan.md` | Does the plan answer every question it must | A proposal to start a project, program, policy, or initiative | Heilmeier |
| `references/novelty.md` | What is new compared with existing options, and where does it focus | A claim of newness or competitive advantage, a choice of strategic direction | zero to one |
| `references/argument.md` | Does the conclusion follow from the evidence | A claim backed by evidence, a causal claim | logic check |
| `references/structure.md` | Are things split and grouped correctly | Items split or grouped, an outline, a structure chart, a definition of a term | MECE, classification check |
| `references/verdict.md` | Does the conclusion match the weight of evidence | A comparison of options or positions, an answer to a question that calls for a judgment | give me a conclusion, no fence-sitting |
| `references/reader.md` | Does the reader get what they need in words they know | Text that someone other than the writer will read, jargon | reader perspective, plain language |
| `references/crosscheck.md` | Does the document agree with its criteria, with its own other parts, and with outside facts | A template or requirements to follow, figures or names that appear in several places, cited facts and statistics | what is missing, requirements check, cross-check the numbers, fact check |

Use lenses by these rules.

- Apply the signals to the target's central content. The central content is the conclusion the target wants the reader to accept and what supports that conclusion.
- Read lenses one after another. Wrapping up one lens's findings before reading the next keeps their criteria apart.
- If the environment allows it and the user agrees, running each lens in a separate unit (a subagent, a new session, and so on) keeps them apart best.
- When several lenses match, read first the lens most likely to change the overall result.
- If the user names a way of thinking or a scope, apply only that lens. In that case, shrink the base check to confirming definitions, criteria, and scope.
- When the target contains nothing listed in the table, finish with the base check.

## Writing the result

Write a diagnosis in the format below. Put findings from the thinking and findings from the document in one table and apply the same severity levels to both.

```
## Overall
(One sentence on whether the target can be used or submitted as it is, and one or two sentences of reasoning)
(One sentence naming the weakest piece of evidence that could overturn the conclusion)

## Findings
| No. | Location | Severity | Problem | Impact | Fix |
|---|---|---|---|---|---|

## Items needing confirmation
- (Items the user must answer or supply material for before they can be judged)
```

Fill each column of the findings table as follows.

- Location: section heading, page, paragraph, or a short quote. For a target given in chat, name the claim or assumption.
- Problem: what disagrees with the evidence, the criteria, or the facts. You may pose it as a question.
- Impact: the part of the conclusion that collapses, or what happens to the reader, if it is not fixed
- Fix: a rewritten sentence or action that can be applied right away

| Severity | Criterion |
|---|---|
| Critical | The target's conclusion does not hold, or the target fails its purpose. This includes a mandatory requirement violated so that the target may be rejected, eliminated, or cause legal trouble |
| Major | The conclusion and purpose hold, but the reader's judgment is clouded or trust is lowered |
| Minor | Fixing it helps, but it does not affect judgment |

- List findings in order of severity (critical, major, minor). Within one severity, list them by impact on the conclusion.
- Merge problems that come from the same root into one finding. Listing everything buries the important problems.
- If there are many minor items, give a few representative cases and the total count.
- Separate confirmed problems from assumptions. Write problems confirmed against the target and the criteria as findings. List items you cannot judge for lack of material under items needing confirmation.
- Put findings from a lens added by signal in the same table. Add a table that the lens defines below the findings table when a finding needs it as support.
- In a diagnosis where the user named the lens, that lens file's output format takes priority.

For Apply, follow the format of the text the user asked for.

## Output guardrails

Checking work tends to invite needless counterexamples, contrast phrasing, negative phrasing, and process reports. The rules below block them. Do not spend time polishing sentences.

- Do not mention the skill name, lens names, or the checking process in the result. In a diagnosis, do use the tables or step labels a lens defines.
- Skip contrasts such as "not X but Y" and state Y directly.
- Default to affirmative sentences in fixes and in Apply output. A negative sentence lists actions to avoid, so it leaves the goal to the reader's guess and grows needlessly complex. An affirmative sentence gives the reader an attainable goal clearly and directly, without listing what to avoid.
- Use counterexamples, paradoxes, and opposing logic only when they change a conclusion or a piece of evidence. Do not add them for show.
- Drop any sentence whose removal leaves the judgment unchanged, and any sentence that serves the writer more than the reader (self-assessment, disclaimers, process reports).

If the user gives separate review criteria, a format, or a reader, those instructions override the defaults in this file.
