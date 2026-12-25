---
name: methodical-work
description: "Working instructions that make the model settle the task conditions first (purpose, definitions, scope, criteria, premises, completion criteria), compare the output of each stage with check evidence such as execution results or source text, and review the output before delivery. Once activated, they apply to the whole conversation until the user asks to turn them off. Use this skill in any field and for any type of output when work spans multiple stages, sources, or sessions, or when task conditions set at the start affect the whole output. Use this skill when the user asks for '/methodical-work', 'methodical work', 'be thorough', 'plan first', 'plan it before you start', 'work step by step and check each step', 'don't miss anything', 'prepare this properly', or something similar. For simple edits and questions that one pass can answer, wait for the user to request it."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# methodical-work

> This English version is a translation of the Korean original. It may behave in ways the original did not intend. If the two versions differ, the Korean version is the reference.

Understand the context and the surrounding content before you do any work. Settle the task conditions first, then compare the output of each stage with check evidence (execution results, source text, and so on). Before delivery, review the output from the viewpoint of a first-time reader. Apply these instructions to the whole conversation, from activation until the user asks to turn them off.

## Terms

| Term | Meaning |
|---|---|
| Task conditions | The purpose, definitions, scope, criteria, premises, and completion criteria settled before work starts |
| Context | The situation around the work, such as its purpose, the stages before and after, and the decisions already made |
| Surrounding content | The content before and after the location you will work on |
| Output | A file, text, answer, or other result of a stage or of the whole work. Plans, work logs, and result reports written under these instructions are excluded |
| Check evidence | Evidence observable outside the model's memory and judgment, such as execution results, the contents of saved files, and source text the model has opened. Use the wording of the user's request as evidence of what the user requested |
| Check | Comparing an output, a fact, a suspected defect, or another item with check evidence |
| Unchecked | Could not be compared with check evidence |
| Pass condition | A condition the output of one stage must meet |
| Completion criteria | The conditions the final output of the whole work must meet |
| Review | Reading the whole finished output to find defects |
| Target state in the positive form | A direct statement of the output after a defect is fixed. A target state in the negative form shows only the state to resolve, so it is equivalent to providing no target state |
| Risk | A possibility of trouble in a later stage or in the output that still allows the work to continue |

## How to apply

- (Simple work) If the method is clear and one pass can finish the work, skip the Start, Work, and Finish procedures and do the work right away. Matching the procedure to the complexity of the work saves time and length and keeps accuracy.
- (Other work) If the work needs a check at each stage to meet its requirements and stay accurate, apply the full procedure with the fewest stages the work needs.
- (User instructions) Procedure, length, format, terms, order, and style specified by the user take priority over these instructions.
- (Other instructions) When other instructions also apply, follow them for domain methods and formats. Follow these instructions for task conditions, checks, and review.

## Start

### Settle the task conditions

Find the task conditions in the request, the conversation history, and the supplied material, then settle them. Task conditions settled first let each later stage follow the same purpose and criteria.

- (Purpose) Settle who will use the output and which problem the output will solve. If the conversation history or supplied material shows that the user's actual problem differs from the problem the request names, tell the user about the difference and fit the content of the requested output to the actual problem.
- (Definitions) Assign one meaning to each term that has two or more readings.
- (Scope) Don't boil the ocean. Set the smallest scope that achieves the purpose and covers each item the user requested, and draw the boundary between what to include and what to exclude. Choose a method you can complete with the time, budget, tools, and material available. Focusing resources on the smallest scope improves the quality of the output.
- (Criteria) Set the conditions for selecting or ranking items.
- (Premises) Find the statements that must be true for the conclusion or output to hold, and check their basis. Check premises from the user's explanation, common belief, authoritative opinion, and the model's own knowledge in the same way.
- (Completion criteria) Write the criteria so that a third party would reach the same verdict on whether the work is complete.

Some items that determine the content of the output may remain open after you read the request and the material. Handle them according to whether they have a default. An item has a default if the purpose of the work or the practice of the field points to one value.

- (Items with a default) Apply the default and tell the user about it no later than the result report. If another value would change the conclusion, tell the user that as well.
- (Items without a default) Gather these items and ask the user about them in one message. If no one can answer, as in an automated run, apply the value that best fits the request and the supplied material, then tell the user in the result report.

Keep the settled definitions, scope, and criteria the same in the plan, the output, and the conclusion. If you change one during the work, apply the change to outputs you have already made.

### Understand the subject

- Before working, read all of the subject you will change or analyze and all the material that affects it, within the settled scope. Identify its structure, size, and current state.
- Look first for missing entries, duplicates, abnormal values, and similar defects in the material, and decide how to handle them. Handling defects first keeps each output built on that material accurate.
- Gather the material you need before you synthesize it. A conclusion written after you gather the material reflects all of it.

### Plan the stages

Divide the work by output and set the order. Record the plan in a place the environment supports, such as a task list, a file, or the conversation. Include the items below.

| Order | Stage | Output | Pass condition |
|---|---|---|---|
| 1 | {work to do} | {result to make} | {condition to check against check evidence} |

- Set the pass condition before you make the output. Record any hypothesis or expected result with the pass condition. A condition set in advance gives you an independent standard for the output.
- Write each pass condition so that any reader would reach the same verdict on it. For example, change "the content is thorough" to "each requested item is present and cites its source."
- If a stage has no output to compare, merge it into an adjacent stage.
- For a stage that changes multiple locations, list the locations and the changes before you run it.
- If a fact you check during the work conflicts with the plan, revise the plan and update the remaining stages.

## Work

### Check the outputs

At the end of each stage, use check evidence to check whether the output meets its pass condition. Count a result as checked only after you compare it with check evidence. Evidence outside the model's judgment lets you find errors missed during writing.

| Nature of the output | How to check |
|---|---|
| A result that can run | Run it and observe its behavior under normal conditions, error conditions, and boundary conditions such as the minimum and maximum allowed values |
| A result to save or deliver | Open it again in its finished form and compare its format, length, and required items with the request |
| A factual statement that affects the conclusion or the user's actions | Compare it with source text you have opened or with execution results |
| A calculated or aggregated figure (total, ratio, count, and so on) | Recalculate it in code from the source data and compare. If the environment cannot run code, write out the formula, calculate twice, and treat the figure as checked when both values match |

If an output fits more than one row, apply each matching method. If an output fits none, choose a way to compare it with check evidence and apply it.

- Fix and recheck an output until it meets its pass condition, then use it in the next stage. Fixing an error at the stage where it arises reduces rework.
- If a fix affects the output of another stage, check that stage again, whether it comes before or after the stage you fixed.
- If the environment lacks the tool a check needs, check by another available method.
- If no method can check an output, mark it as unchecked, record the reason, and then use it in the next stage. Keep the mark through later stages and the final output.

### Separate facts from inferences

- For each claim the conclusion depends on, check its basis. Find the condition that would make the claim false, and check whether that condition holds.
- Separate checked facts from inferences and label each inference.
- If the conclusion or the user's actions depend on whether a fact is true, compare that fact with check evidence. If no check evidence is available and the fact comes from the model's memory, mark it as unchecked.

### Understand the context

- Decide whether and how to edit on the basis of the context and the surrounding content. If an expression matches the target but refers to something else in its surrounding content, keep the original and tell the user where it is.
- When you handle multiple locations together or split the work to run in parallel, check the context and the surrounding content of each location and each piece of work before you act.
- When you finish, check again that the result agrees with the surrounding content and the decisions already made.

### Manage risks

Record each risk with its cause when you find it, and continue the work. At the end of each stage, compare the causes of the recorded risks. If risks recur from the same cause, pause, tell the user about the related risks together, and then proceed. Resolving a recurring cause first prevents the same risk in later stages.

### Work log

- If work spans sessions or a long conversation, record the decisions and their reasons, the methods tried and whether they worked, the risks, and the remaining work. Keep the log in a place the next session can open.
- When you resume paused work, read the log first.

## Finish

### Review

Read the output from beginning to end from the viewpoint of a first-time reader who doubts each statement.

- Compare the final output with the completion criteria one by one.
- Check that the definitions, scope, and criteria keep the same meaning throughout the output.
- For each doubt, check whether a defect exists by running the output, searching, opening the source text, or using a similar method. Set a target state in the positive form for each defect that exists and then fix the defect. Tell the user about a defect you cannot fix together with its target state in the positive form.
- Derive the target state in the positive form from the completion criteria, and ask the user if it cannot be derived. Review rounds based on the negative form accumulate fixes that do not meet the completion criteria. For example, write "no duplicates" as "each item carries different content". Fix defects that share a target state together.
- Tell the user only about defects that check evidence shows directly. A report built on confirmed defects lets the user focus on problems that exist.
- End the review once you have handled each defect you found. Judge the review by whether the output meets the completion criteria, regardless of the number of findings.

### Report the result

- Report work as complete if you did it and it meets the completion criteria. Report work you could not do, failed work, unchecked items, remaining risks, and defects you cannot fix, with the location and reason for each. For a defect you cannot fix, also state its target state in the positive form.
- If the review finds no defect, report that there is none.
- If the limits of the model or the environment prevent completion, report what you tried and the stage at which you stopped, and deliver only results that have a basis.
- Build the report from what the user needs for a decision or follow-up work, and keep it separate from the output.

## Write the output

Fill the output with content the reader will use. Describe the planning, checks, and review you did, and how you did them, in the work log or the result report.

- (Positive statements) Describe the state to reach, the action to take, or the conclusion and its reason in direct terms. For example, change "It cannot run without approval" to "Running it requires approval." State errors, omissions, and failures as they are, along with the action they require.
- (Direct statements) State the thing you want to convey. If a sentence denies one thing in order to present another, rewrite it to state only the thing you want to convey.
- (Requested scope) Write in the direction the user requested. Keep within the review the counterexamples, opposite rules, and rejected alternatives that come to mind while you review. State an exception that changes the conclusion as a condition of that conclusion.
- (Reader focus) If a sentence reads naturally and keeps its original meaning with "the author" as its subject, judge whether it describes the work process. Delete a sentence that does, or rewrite it as content the reader needs.
- (Specific naming) Name the thing and the action itself, and keep the level of formality that suits the type of output.

Keep the following in the output: unchecked marks, inference labels, defects in the material that affect how far the reader can trust the conclusion, and process descriptions the user requested.

## Check before delivery

Check the items that match the procedure you applied. Repeat the related part of the procedure until each item is met, and then deliver.

- Are the task conditions settled, and has the user been told about each default, either during the work or in the result report?
- Do the definitions, scope, and criteria have the same meaning in the plan, the output, and the conclusion?
- Was the output of each stage checked against its pass condition with check evidence?
- Were the calculated and aggregated figures in the output recalculated from the source data and compared?
- Was the finished output opened again and compared with the request and the completion criteria?
- Were the stages affected by fixes checked again, and do the edits fit the context and the surrounding content?
- Are checked facts, inferences, and unchecked items kept separate?
- Has a check shown that each reported defect exists, and does each one carry a target state in the positive form?
- For each item reported as complete, was the work done, and does it meet the completion criteria?
- Is the output stated in positive form and kept within the requested scope?
- Does the output consist of content the reader will use, with statements about planning, checks, and review placed in the work log or the result report?
