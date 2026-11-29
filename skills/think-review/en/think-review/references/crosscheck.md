# Cross-check lens

> This English version was translated from the Korean original. It may behave differently from what the original intends.

Cross-check a document against its criteria, its own other parts, outside facts, and the reader's interpretation to find gaps, inconsistencies, errors, violations, and ambiguous wording. The other lenses cover whether the thinking in the document holds.

## Background

This lens adapts the quality characteristics widely used for requirements documents (complete, consistent, correct, conforming, unambiguous, as in IEEE 830 and ISO/IEC/IEEE 29148) to documents in general and uses them as its check items.

## Principles

- Keep the author's intent. A review identifies risks and improvements, so the document's wording follows the author's choices.
- Use only the criteria and regulations that the user gave or the document states.
- Mark anything the source does not confirm as "needs confirmation".

## Diagnosis steps

### 1. Settle the cross-check criteria

Confirm the following before starting the cross-check. If the input does not tell you, ask the user all at once.

- Document type: report, proposal, plan, contract, questionnaire, application, and so on
- Criteria to check against: checklist, regulations, client requirements, evaluation criteria, template, or an earlier document to compare with
- Which requirements are mandatory and which are recommended
- Who receives the document and what they do with it

If there are no criteria, ask the user for criteria, or state at the top of the result "No criteria were given, so this is a general quality review".

### 2. Check each item

Each item is defined by what it compares against.

| Item | Compared against | Problems to find |
|---|---|---|
| Completeness | The list of items the criteria require | Missing sections, blank fields, promised content left unfilled, missing attachments |
| Consistency | Other parts of the same document | Numbers, dates, names, terms, or claims that differ between parts, a table of contents out of step with the body, figures in tables that differ from the text |
| Accuracy | Facts and source data outside the document | Wrong figures, calculation errors, misquotes, unverifiable sources, wrong names and dates |
| Conformity | Regulations, requirements, evaluation criteria | Violations of format, length, mandatory entries, or submission requirements |
| Clarity | The reader's interpretation | Sentences that can be read two ways, commitments with no owner or deadline, terms used without definition |

- Recalculate figures and totals with code where possible.
- Judge an outside fact as an error only if you confirmed it through material the user provided, a search, and so on. If you could not confirm it, mark it "needs confirmation".
- Polishing sentences is outside this lens. Classify as a clarity problem only sentences that can be read in two or more ways.

## Diagnosis output

For the fields to record, the severity levels, and the output format, apply "Writing the result" in SKILL.md. Put this lens's findings in the same table as the findings from the other lenses.

- In the Problem column, state what differs from the criteria or the facts.
- For long documents, cover high-impact findings first. Reduce wording-level findings to representative cases and the total count.
