# Answer Templates

> Translated from the Korean edition. Wording may differ from the original intent.

Pick the template that fits the request. Sections may be added or dropped to suit the request, but keep the order of process, calculation, results and interpretation. Replace the bracketed parts of headings with the actual subject and technique names.

## Writing rules

- (Bullets) Write claims as bullets and label them in the form "(keyword) statement". Keep bullets short and factual. Write in a formal written style. Do not use colloquial or informal register, and avoid a colloquial or informal tone in endings, word choice, and phrasing. Replace a phrasal verb that has a formal one-word equivalent with that word, such as reduce for cut down and identify for figure out. Do not use placeholder nouns such as "thing" or "part" (in Korean 것, 곳, 거, 셈, 부분), and name the referent with a concrete noun. Write each sentence so that adding back the omitted words restores it to a natural, complete sentence with the same meaning. Make the predicate agree naturally with its subject, object, and adverbials. Match the tense of each predicate to the time of the event it describes. Give items at the same level the same grammatical form, and do the same for parts joined by "and" or "or". Prefer a direct statement or a noun phrase to a relative clause that modifies a noun (for example "Approval steps overlap" rather than "A structure in which approval steps overlap"). Write section titles, labels, and titles of tables and figures as noun phrases or compact statements with no relative clause (for example "Market environment change" rather than "The market environment that is changing").
- (Items) One item holds one sentence, and content that needs two or more sentences is split into separate items. Sentences in itemized style do not, by convention, go outside the set hierarchy of levels.
- (Terms) Keep formality through word choice and sentence endings. Do not overuse analysis terms beyond the reader's level or engineering and software-design phrasing (input value, output, pipeline, and so on). Plain writing must not underestimate the reader's level or compromise the meaning of a measure through oversimplification. State the meaning of each measure and method accurately and clearly, without distorting it.
- (Actors and actions) Describe organic and complex matters such as the work, actions, procedures, and guidelines of individuals, organizations, and society through the actor and the actual action. Do not depict them as the workings of a computer, machine, or software architecture (input, processing, output, pass, gate, function-like code schemes, and so on).
- (Grammar) Keep grammar correct regardless of how technical or plain the text is.
- (Self-contained text) When referring to another section, figure, table, source, and so on, write the needed content in the sentence itself so the reader does not have to consult it. Give nodes and groups their names together with any number or code.
- (Formulas) Define each measure with a LaTeX formula.
- (Code) Show the Python code that produced every number. A reader should get the same result from the same code.
- (Images) Deliver image files separately with the file delivery feature. Leave `![alt](file.png)` syntax out of the body and write a short line such as "image files sent separately".
- (File check) Confirm that a file was saved before mentioning it. Do not mention files that failed to save.
- (Brevity) Do not repeat the same content across sections.

## Data analysis request (template A)

Use when the user provides data and asks for an analysis.

````markdown
# [Subject] network analysis

## Overview
- (Question) The gist of the user's question in 1-2 sentences
- (Techniques) The analysis techniques chosen
- (Data) Number of nodes and lines, directed or not, weighted or not

## Process
```mermaid
flowchart LR
    A[Input data] --> B[Build graph] --> C[Compute measures] --> D[Visualize] --> E[Interpret]
```

## Methods

### [Technique name]
- (Definition) One or two lines
- (Formula)
$$
LaTeX formula
$$
- (Implementation)
```python
Code that was run
```

## Input matrix
Output of build_response_block or matrix_to_markdown

## Results
Output of dataframe_to_markdown
Image files sent separately

## Interpretation
- (Main finding) The most important result
- (Structure) Features of the network as a whole
- (Practice) Actions that follow in the real setting
````

## Concept question (template B)

Use when the user asks about a concept without data. Demonstrate on a virtual network of 5 to 10 nodes and say that the data is virtual.

````markdown
# [Concept name]

## Definition
- (Definition) Explanation of the concept
- (Source) Original author and year

## How it works
- (Principle name) Explanation

## Demonstration
```python
Code that builds the virtual network and computes the measure
```
Demonstration table, image files sent separately

## Application
- (Use cases) Practical examples
- (Conditions) What to check when interpreting
````

## Exercise (template C)

Use when the user says the problem comes from an exam or an assignment.

````markdown
# [Problem topic] solution

## Reading the problem
- (Given) Data and requirements in the problem
- (Asked) The value to compute or the item to identify

## Solution

### Step 1 [step name]
- (Approach) How to solve it
- (Calculation)
$$
LaTeX formula
$$

### Step 2 code check
```python
NetworkX check code
```

## Answer
Final answer and reasoning

## Verification
Whether the code result matches the hand calculation, image files sent separately
````

## Mermaid flowchart examples

### Basic analysis

```mermaid
flowchart LR
    A[Input data] --> B[Build graph]
    B --> C[Compute centrality]
    C --> D[Visualize]
    D --> E[Interpret results]
```

### Blockmodeling

```mermaid
flowchart TD
    A[Raw matrix] --> B[Measure structural equivalence]
    B --> C{Method for forming blocks}
    C -->|Iterated correlation| D[CONCOR]
    C -->|Euclidean distance| E[Hierarchical clustering]
    C -->|Path distance| F[structure]
    C -->|Regular equivalence| G[REGE]
    D --> H[Assign blocks]
    E --> H
    F --> H
    G --> H
    H --> I[Image matrix]
    I --> J[Reduced graph]
```

### Subgroup analysis

```mermaid
flowchart TD
    A[Network input] --> B{Grouping criterion}
    B -->|Connected regions| C[Component analysis]
    B -->|Dense sets| D[Clique analysis]
    C --> E[k-core analysis]
    D --> F[n-clique, n-clan, n-club]
    E --> G[Visualize results]
    F --> G
```
