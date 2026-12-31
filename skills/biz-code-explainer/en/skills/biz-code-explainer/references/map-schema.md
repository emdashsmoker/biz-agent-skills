# Code map format

A code map is a single UTF-8 JSON file. Write one map per diagram type. Write the title, headline, label, summary, the text of facts, the labels of relations, and the names of groups and stages by the criteria in references/writing.md.

## Top-level items

| Item | Required | Content |
|---|---|---|
| map_version | Optional | Format version. Currently 1 |
| kind | Required | `process` (business process diagram) or `architecture` (architecture diagram) |
| title | Required | Document title. Shown in small type at the top of every page |
| headline | Required | Concluding sentence of the overview page. One line is recommended and up to two lines are rendered |
| language | Optional | Language of the wording that the scripts add (legend, default relation wording, page footer, code reference tables). `en` (default) or `ko`. Text notes are printed only for `ko` |
| scope | Required | Scope of the analysis |
| groups | Required | List of groups. Placed from top to bottom in the order given |
| stages | Optional | List of column titles on the overview page of a process diagram. They match, in order, the columns formed by sorting the col values used on that page from smallest to largest. If the number of names differs from the number of columns, the verification reports it as a structure note |
| nodes | Required | List of elements |
| edges | Optional | List of relations |
| exclusions | Optional | Exclusion list |
| theme | Optional | Fonts and colors. See references/design.md |

## scope

```json
{"root": "../my-repo", "include": ["src/**/*.py"], "exclude": ["src/**/test_*.py"]}
```

- root is an absolute path or a path relative to the folder of the code map file.
- include and exclude are globs on paths relative to root, and `**` matches several folders. Square brackets are matched literally, so write `*.[ch]` as `*.c` and `*.h`. If you omit include, every text file is in the scope.
- Tool output folders such as `.git`, `node_modules`, `target` and `build` are excluded automatically. If the code to analyze is in a folder with such a name, set `"default_excludes": false`.
- Write the file of every code location as a path relative to root.
- Once you have decided how to handle a conditional compilation condition, list it in `"reviewed_conditions"` to remove it from the scope notes. The conditional compilation section of references/c-family.md explains how to write it.

## groups

```json
[{"id": "svc", "label": "Leave service"}, {"id": "sup", "label": "Shared support"}]
```

A page shows only the groups that its elements use, so you can add groups that appear only in detail diagrams.

## nodes

| Item | Required | Content |
|---|---|---|
| id | Required | An identifier of at most 8 characters that starts with a letter. It is shown as the element number before the name in the box and in the code reference tables, so choose a short number such as A1, B2 or B2.1 |
| label | Required | Element name |
| summary | Required | One sentence that describes what the element does |
| kind | Required | Element kind |
| group | Required | Group id |
| col | Required in process | An integer of 0 or more that sets the stage order. Only the order of the values is used, so columns are placed next to each other even if numbers are skipped. In architecture it sets the left-to-right order within a layer (optional) |
| parent | Optional | The id of the parent element. The element is then placed in the detail diagram of the parent element |
| headline | Required if there are child elements | Concluding sentence of the detail diagram |
| stages | Optional | List of column titles in the detail diagram (process) |
| anchors | Required if there are no child elements | List of code locations. Omit it for external elements |
| facts | Optional | List of business rules |

The element kinds are as follows.

| kind | Meaning | Diagram that mainly uses it |
|---|---|---|
| step | A step | process |
| decision | A decision after which the next step depends on a condition | process |
| component | A component | architecture |
| interface | A point of contact with users or external systems | architecture |
| store | A data store | both |
| support | A shared function used by several elements | both |
| external | A person, system, data store or other party outside the scope | both |

- An element with child elements has no anchors. Only elements without child elements have code locations.
- On one page, process elements are placed in (group, col) cells. If a cell holds several elements, they are stacked from top to bottom. The lines of the stacked elements and the padding and gaps of each box add to the height of that row, so spreading the elements over different col values lowers the row.
- The col and group of a child element are set anew within the detail diagram.
- A child element can also have child elements. One detail diagram page is made for each element with child elements.
- If you give an external element a parent, it appears only in the detail diagram of that parent. An element is shown as a box on one page only. If an element on another page has a relation with it, the number and name of the target are written inside the source element, so do not split one party into two elements. A relation with an external party that exists only in a detail diagram is shown on the page of that party and on the page where the source element itself is placed. It is not shown on a page where the source element is grouped under its parent. Place an external party that must be visible on the overview page at the top level without a parent.
- A box shows the element name, the summary, the facts, the relation wording and the code location (the file name and identifier of the first item in anchors, with "+n more" if there are several locations). Facts and relation wording are shown as a list with bullets, and the indent makes their lines narrower. Put the location with a short identifier that represents the element first in anchors.

## Code locations

An item in anchors takes one of the four forms below.

| Form | Example | Use |
|---|---|---|
| Definition name | `{"file": "src/a.py", "symbol": "Order.cancel"}` | Python files. Write a name exactly as it appears in the definitions of the inventory, and the script finds the line range |
| Line range | `{"file": "src/report.rs", "lines": [42, 118], "symbol": "fn build_report"}` | Every language. The symbol must appear literally in the line range |
| Whole file | `{"file": "src/config.py"}` | When a file belongs to one element |
| glob | `{"glob": "src/gateways/**"}` | When a folder belongs to one element |

- A target line is assigned to one place only. A narrower location takes precedence over a wider one. Line ranges and definition names take precedence over whole files, and whole files over globs. A wider location takes only the lines that no narrower location has taken. Between locations of the same type, if one lies completely inside the other, the inner one takes precedence. For example, you can give a class to one element by its definition name and give one of its methods to another element or to the exclusion list by its definition name. For globs, inside and outside are decided by which set of matching files contains the other, so you can give the glob of a folder to one element and the glob of its subfolder to another. If two locations of the same type overlap only in part or cover the same range, the verification reports an error.
- This precedence applies to the code locations of elements and to the exclusion list together. For example, if you give an element a whole-file location and exclude the test code in that file by line range, the element has the rest without the test code. You can also give a folder to one element by glob and give one file in it to another element.
- Use the definition name form only for Python files. For definitions in other languages, use the line range form. Do not write a symbol in the whole-file form.
- The symbol of a line range can be on any line in the range. You may omit it, but if you write it, the verification tells you when the line range has shifted.
- Write as the symbol the name of the definition or label that represents the location. The box shows the symbol of the first location. A code fragment such as `if remaining_days < days:` is shortened to the name before the parenthesis or to the first word other than a reserved word. Relation candidates are also found from the last identifier in the symbol, so do not use the name of a variable shared by several elements as a symbol.
- Use the definition name form when the file has only one definition with that name. If the name is duplicated, use the line range form.

## facts

```json
{"text": "Requests are reviewed in order of request date", "file": "src/review.py", "lines": [6, 6], "token": "sorted(pending)"}
```

- file and lines are the lines that implement the rule and must be inside the code location of the element.
- token is a condition, constant or identifier that appears literally in those lines.
- text is shown inside the box, so write it as one sentence.
- For a business rule that you confirmed in the code but that does not fit in the box because of the page size, keep it and add `"table_only": true`. The rule is then left out of the box and listed in the code reference tables with "(not drawn)", and its evidence is verified in the same way.
- Write facts only for elements that have code locations. A parent element has no code location, so its evidence cannot be verified.

## edges

```json
{"from": "A2", "to": "B1", "label": "Approved",
 "evidence": {"file": "src/review.py", "lines": [10, 10], "token": "item.approve"}}
```

- from and to are element ids. A relation between child elements is shown as a relation between the parent elements on the pages where the parents appear. When several child relations are merged into one parent relation, the label is shown if all the labels are the same, and no label is shown if they differ. A relation that has a parent element as from or to is shown on the page where that parent element appears as a box.
- evidence is required. Write the line that determines the target of the relation and a token that appears literally in that line. That line shows the relation most directly, because the relation changes when the line changes. If lines covers several lines, the first line that contains the token becomes the evidence line. Write other lines that show the same relation in note. Choose the evidence line by the form of the connection as follows.
    + (Line with the name) For calls, imports, reading and writing of data, publishing of messages and other lines that contain the name or address of the target, use that line as evidence.
    + (Line that determines the target) For relations whose call line does not name the target (interface implementations, dependency injection, function pointers and function value fields, tables of handlers, passing of callbacks and closures, hooks registered at run time, plugin registration, calls of a function value returned by a function, running a command held in a variable, and so on), use the line that determines the target (registration of the implementation, assignment of the pointer, registration in the table, declaration of the connection, creation of the implementation, and so on). If the target is decided at run time and no single line determines it, use the line that calls through that target. Write the lines you did not use as evidence, such as the line that looks up the table and calls, in note.
    + (Line that puts in the value) For flows in which one side stores a value and the other takes it out (shared variables, registers, the stack, exceptions that are thrown and caught, and so on), use the line that stores or throws, and write the line that reads or catches in note.
    + (Party outside the scope) For a relation with an external element, use the line inside the scope that meets that party. If the side that stores the value or determines the target is outside the scope (an environment that supplies environment variables and settings, a device, and so on), make that side an external party and use the line inside the scope that reads the value or calls through the target.
- For a relation that you confirmed in the code but that does not fit in the diagram because of the page size, keep it and add `"table_only": true`. The relation is then left out of the lines and of the wording in the boxes and listed in the code reference tables with "(not drawn)", and its evidence is verified in the same way.
- label is a short noun phrase that gives the condition or what is passed on. A relation with a label is shown inside the source element as "(label) number and name of the target element". Relations with the same source element and the same label are shown on one line with the targets listed in sequence. A relation between neighboring elements that has a label is also written in the box in addition to the line, which adds lines to the box. Omit the label for a relation whose meaning is clear from the line alone. Write a description that belongs only in the code reference tables and not in the box in `"note"`. If a relation has both a label and a note, the tables show "label: note". A relation that has no label and is not drawn as a line is shown as "(Connects to)" if the target is an external party and as "(Uses)" if it is a shared function or a data store. For other targets it is shown as "(Uses)" in an architecture diagram. In a business process diagram it is shown as "(Next)" if it goes to a later stage and as "(Related)" if it goes to the same or an earlier stage. Give a label to relations that have nothing to do with order (updating of data, notices, injection of a function and so on), so that they are not read as the next step. Give the same label to child relations that are merged into one parent relation, because child relations with different labels are merged into a parent relation without a label.

## exclusions

```json
{"file": "src/api.py", "lines": [1, 2], "reason": "Import statements"}
```

Add reason to one of the forms used for code locations (definition name, line range, whole file, glob). Write the same reason in the same words, and the code reference tables add up the lines by reason.

- A whole-file exclusion excludes the lines of the file that no element and no line-range exclusion has taken. Use it when a procedure passes through only some definitions of a very large file, to cover the rest under the name of its function. Example: `{"file": "src/screens.py", "reason": "Leave lookup screen and leave type management"}`
- If you excluded the rest of a file that contains lines of an element, the verification prints the file and the number of lines as a scope note. If you excluded a whole code file that contains no lines of an element, it does not appear in the scope notes, but it is printed as a relation candidate if the file calls a definition of an element. The definitions in the rest that the code shown in the diagram mentions are also printed by name.

## Example

```json
{
  "kind": "process",
  "title": "Leave request service procedure",
  "headline": "Leave requests are reviewed in order of request date",
  "scope": {"root": "../repo", "include": ["src/**/*.py"]},
  "stages": ["Receipt", "Review", "Notice"],
  "groups": [{"id": "svc", "label": "Leave service"}, {"id": "ext", "label": "External"}],
  "nodes": [
    {"id": "A1", "label": "Receive leave request", "summary": "Takes the employee number, leave type and dates and creates a review request",
     "kind": "step", "group": "svc", "col": 0,
     "anchors": [{"file": "src/api.py", "symbol": "receive_request"}]},
    {"id": "A2", "label": "Review remaining days", "summary": "Decides on approval from the remaining leave days",
     "kind": "decision", "group": "svc", "col": 1,
     "anchors": [{"file": "src/review.py", "symbol": "assess"}],
     "facts": [{"text": "Requests are reviewed in order of request date", "file": "src/review.py", "lines": [6, 6], "token": "sorted(pending)"}]},
    {"id": "X1", "label": "Department head", "summary": "Receives the rejection notice by email", "kind": "external", "group": "ext", "col": 2}
  ],
  "edges": [
    {"from": "A1", "to": "A2", "evidence": {"file": "src/api.py", "lines": [7, 7], "token": "review.assess"}},
    {"from": "A2", "to": "X1", "label": "Not enough days",
     "evidence": {"file": "src/review.py", "lines": [7, 8], "token": "notices.Rejected"}}
  ],
  "exclusions": [
    {"file": "src/api.py", "lines": [1, 2], "reason": "Import statements"},
    {"file": "src/review.py", "lines": [1, 1], "reason": "Import statements"}
  ]
}
```
