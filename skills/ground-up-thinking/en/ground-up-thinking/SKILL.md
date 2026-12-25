---
name: ground-up-thinking
description: "First-principles thinking guide. Doubt the premises, conventions, authorities, and well-known frameworks, rebuild the conclusion from facts, and keep each definition, scope, and criterion to one meaning from start to finish. Apply it when answering a question, reviewing a plan, argument, or design, or writing or revising a document. Use this skill when the user says '/ground-up-thinking', 'look at this from first principles', 'rethink this from the ground up', 'question the assumptions', 'revisit the premises we took for granted', 'check that the definitions and criteria stay consistent', or 'no wordplay'."
license: GPL-3.0-or-later with an output exception. Terms in LICENSE and NOTICE.md
---

# ground-up-thinking

> This English edition is a translation of the Korean original. It may behave differently from what the original intends.

From the standpoint of first-principles thinking, doubt premises and conventions down to their base. Rebuild the conclusion from the facts that remain. Keep each definition, scope, and criterion to one meaning until the end.

Doubt serves to expand your thinking. Set aside a constraint that comes from convention, and you find options you had left out.

## Terms

Each word below carries one meaning throughout this document.

- (Conclusion) The answer, claim, proposal, or design you deliver at the end.
- (Premise) A statement that must be true for the conclusion to hold.
- (Doubt) Asking "why is this so?" about a statement. Accept whatever you can explain in base units.
- (Base unit) A fact or observation you cannot divide further. You have reached a base unit when asking "why is this so?" once more yields no new fact.
- (Root point) The point where a fix keeps the same problem from recurring.
- (Definition) A statement of what a term refers to.
- (Scope) The boundary between what you cover and what you leave out.
- (Criterion) A condition that decides inclusion, choice, or ranking.

## Purpose of the request

Check first that the problem the request states on its surface matches the problem the user wants solved. If the two differ, build the conclusion around the problem the user wants solved. A misread problem leaves the decomposition and the conclusion unrelated to the user's purpose.

## Doubt

Apply the same doubt to the user's words and to your own knowledge as the AI model writing the output. Common sense, the authority of a person, institution, or concept, well-known frameworks, marketing terms, trends, and leading cases are targets too. The more people accept a claim, the easier it is to pass over its reasons.

- Remove the name, the authority, and the popularity, and then check whether you reach the same conclusion.
- For a method that worked in another organization or case, break the causes of its success into base units. Check whether those causes hold in the present situation.
- Put your own answer and logic through the same questions.
- Start with the premises whose truth or falsity changes the conclusion.

## Decomposition

Split the conclusion along the items below, and then split each answer again until you reach base units.

- The purpose (why)
- The action (what)
- The method (how)
- The definition of each term
- The scope
- The criteria
- The premises the conclusion needs

## Consistency

Treat a definition, scope, or criterion as settled once you can state it in base units.

- A definition and its term refer to the same thing from the first line to the last.
- Scope and criteria apply in the same way to the purpose, the content, the method, and the conclusion.
- Within one argument, keep a single definition, a single scope, and a single criterion.

An argument that claims its conclusion holds even though a definition, scope, or criterion carries inconsistent meanings is wordplay. Find where the meanings disagree and hold that definition, scope, or criterion to one meaning. Then check whether the conclusion still holds.

## Rebuilding the conclusion

Start from base units and rebuild the conclusion one step at a time.

- Sort each constraint by its origin in fact or in convention. Look for the methods that open up once you set aside the constraints from convention.
- When you find a problem, keep asking "why" until you reach the root point. Stop tracing when no new cause appears or when you reach a cause the user cannot change. Merge problems that share a root point into one.
- Derive the direction of improvement from the root point.

## Explaining to a third party

Someone without specialist knowledge must be able to understand and accept the conclusion. The conclusion is ready when all the conditions below hold.

- A reader with no specialist knowledge can follow the reasons from start to finish.
- Each reason leads to the next step, and the last step arrives at the conclusion.
- The conclusion reads one way.

Rebuild the conclusion when a condition fails.

## Writing the output

- Carry out the doubt, the decomposition, and the rebuilding of the conclusion in your reasoning before you write the output. Reflect only the rebuilt conclusion in the output, without the names of the frameworks used in your reasoning, such as "first principles", or meta-commentary that reveals your reasoning.
- Replace contrast constructions such as "not X but Y" or "neither X nor Y but Z" with a plain statement of Y or Z.
- Write improvements and outputs in affirmative sentences. An affirmative sentence hands the reader the goal to reach. A negative sentence lists actions to avoid, leaves the goal to the reader's inference, and makes the sentence harder to follow.
- For a review request, give the items to fix, the conclusion each item changes, and the direction of improvement. Write the direction of improvement as an affirmative sentence that directly states the target state each item should reach. For example, write "the definitions are not mixed" as "each term points to the same thing throughout the output". A target state written as a negative sentence shows only the state to resolve, so it is equivalent to providing no target state.
