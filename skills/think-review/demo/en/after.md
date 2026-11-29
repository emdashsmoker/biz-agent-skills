# Security-compliant model choice and a measured benefit basis needed before approval of the AI pilot plan

## Overall

- Plan not ready for approval on its current evidence
    + Chosen method of sending company documents to an external cloud AI service breaks the company security rule the plan itself commits to
    + KRW 300 million benefit justifying the KRW 120 million cost backed by no current work hours, staff count, or labor cost rate
- First fix needed in the model choice, with the deployment method settled with the security owner before the meeting and the security review result attached to the plan
- Weakest evidence for this review lies in the reach of the security rule, with the contradiction eased if the rule allows an external service under a written exception and contract conditions

## Findings

| No. | Location | Severity | Problem | Impact | Improvement |
|---|---|---|---|---|---|
| 1 | Approach (Model) "Connect the highest-performing external cloud hyperscale AI service by API and query company documents directly", against Current state "Company security rules forbid entering work documents into external generative AI services" | High | Method identical to the act the security rule forbids. Goal "(Security) Comply with company security rules" in direct conflict with the method | Approval of a rule violation, or a halt at security review after approval, with no compliant path left for the pilot | Choice between in-house deployment and an external service under a written security exception, with the security owner's review result attached |
| 2 | Expected benefits "KRW 300 million a year in labor cost savings", Goals "(Impact) Cut the two teams' document work time by 50%" | High | No staff count, current document work hours, or hourly labor cost behind KRW 300 million. No baseline or measurement method for the 50% target. Freed hours counted as cash savings with no change in staffing or workload | Investment case of KRW 300 million benefit against KRW 120 million cost unverifiable by executives. Pilot result unmeasurable | Benefit restated as a calculation from staff count, baseline hours, reduction rate, and hourly labor cost. Baseline measured before the January 2027 start. Benefit labeled as value of freed work hours |
| 3 | Schedule "briefing for all departments in March, company-wide rollout in April", Goals "(Pilot teams) Quality and design teams" | Medium | Rollout date fixed before pilot results. No midpoint or final check. No pass criterion for rollout. Goal scope of two teams against a company-wide schedule | Company-wide cost and risk approved on two-team evidence that does not yet exist | April turned into a rollout decision point with pass criteria from pilot results |
| 4 | Current state "IT team of 5 people, no one dedicated to AI", Approach "(Build and operations) The IT team develops and runs the integration with company systems in-house" | Medium | No staff hours, skills, or outside support for the in-house build. No risk section for security incidents, wrong content in drafts, cost overrun, or low use | Schedule slip and delays to existing IT work visible only after approval | IT hours assigned, outside support option stated, risks listed with responses |
| 5 | Budget "Service fees of KRW 120 million a year (estimated from the external service's published pricing)" | Medium | Usage volume behind the estimate unstated. Build, operations, security review, and infrastructure costs missing. Coverage of two teams or the whole company unclear | Total cost understated. Budget out of line with the deployment option chosen in finding 1 | Budget split by cost item and by phase, with the usage assumption stated |
| 6 | Document layout as a whole | Medium | Conclusion and the decision requested from executives absent from the top of the plan | Executives left to infer what the meeting approves | Decision request section placed first |
| 7 | Approach (Model) "highest-performing" | Low | Selection criterion undefined | Model comparison open to dispute after approval | Criteria stated as security conditions, accuracy on company documents, and cost |
| 8 | Background "The cost of hyperscale AI has dropped sharply" | Low | No figure or source | Claim open to challenge in the meeting | Source attached, or claim tied to the budget figure |
| 9 | "hyperscale AI", "API" | Low | Terms used without explanation for executive readers | Slower reading by non-specialist executives | One-line explanation for "hyperscale AI" and plain wording in place of "API" |

## Items needing confirmation

- Reach of the security rule over external services under an enterprise contract with no data retention, and the person authorized to grant exceptions
- Staff count of the quality and design teams, current weekly hours spent on document search and report drafting, and average hourly labor cost
- Basis of the KRW 300 million benefit figure
- Usage volume assumed in the KRW 120 million service fee estimate
- IT team hours available from January 2027, and the option of outside development support
- Storage location, file formats, and access permission structure of the documents to be searched

## Changes in the revised plan

- (Decision request) Executive decisions placed at the top of the plan
- (Security) Model deployment reframed as two security-compliant options for the security owner's review
- (Benefit) Benefit figure turned into a calculation with fields for values still unmeasured
- (Schedule) Company-wide rollout changed into a decision point based on pilot results
- (Budget and risk) Missing cost items and risks with responses added

## Revised plan

### Security-compliant hyperscale AI pilot for the quality and design teams

> (hyperscale AI) generative AI trained on very large amounts of text that searches, summarizes, and drafts documents from questions in everyday language

### Decisions requested at the executive meeting

- (Pilot approval) Pilot in the quality and design teams from January 2027
- (Deployment method) Choice between the two security-compliant options below, based on the security owner's review
- (Budget) Pilot budget of KRW [to be filled] approved for the period from January to [to be filled] 2027
- (Rollout) Company-wide rollout decided at a separate executive meeting in April 2027 on pilot results

### Document work burden in the quality and design teams

- Long time spent on past document search and report drafting reported by the quality and design teams
    + Staff in scope at [to be filled] people across the two teams
    + Current document work time at [to be filled] hours per person per week, from a baseline measurement over [to be filled] weeks before the pilot
- Hyperscale AI service prices down to a level a mid-sized company can adopt
> (Price trend) Source [to be filled]

### Constraints on the build

- (Security rule) Entry of work documents into external generative AI services forbidden by company security rules
- (IT staffing) Build and operation carried by an IT team of 5 people with no one dedicated to AI
    + IT hours available for the pilot at [to be filled] person-months
    + Outside development support at KRW [to be filled] considered for any gap in skills or hours

### Pilot targets

- Document work time of the two teams cut by 50% against the measured baseline, with full compliance with company security rules

| Measure | Midpoint check ([to be filled] 2027) | Final check ([to be filled] 2027) |
|---|---|---|
| Document work time per person per week | [to be filled]% reduction against baseline | 50% reduction against baseline |
| Share of correct search results in sample checks | [to be filled]% | [to be filled]% |
| Security incidents and rule breaches | 0 | 0 |
| Share of team members using the service weekly | [to be filled]% | [to be filled]% |

### Model deployment options

- (Option A, in-house deployment) Model run on company-controlled servers or a company-controlled private cloud, with no document leaving company systems
    + Compliance with the current security rule as written
    + Infrastructure cost at KRW [to be filled] a year in place of external service fees
- (Option B, external service under exception) External cloud service used under a written exception from the security owner
    + Contract conditions of no retention of company data, no use of company data for model training, and access logs open to company audit
    + Service fees at KRW 120 million a year, from the external service's published pricing
- (Selection criteria) Option chosen by security conditions, accuracy on company documents, and total cost

### Build and operating structure

- IT team to link the chosen model to company document systems in-house
    + Search limited to documents each employee may already open under current access permissions
    + Drafts produced by the service reviewed by the author before use in reports
- IT team to run the service during the pilot with [to be filled] staff assigned

### Pilot schedule

- (Before January 2027) Baseline measurement of document work time in the two teams, and security owner's review of the deployment options
- (January 2027) Pilot start in the quality and design teams
- (March 2027) Midpoint check against the pilot targets, and briefing for all departments on midpoint results
- (April 2027) Executive decision on company-wide rollout from pilot results against the final targets

### Required budget

- Pilot budget at KRW [to be filled], with company-wide rollout budget submitted at the April 2027 decision
    + (Model use) KRW 120 million a year in service fees under option B, at a usage volume of [to be filled], or KRW [to be filled] a year in infrastructure under option A
    + (Build) KRW [to be filled] in IT staff time and outside support
    + (Operations and security) KRW [to be filled] for operation, access log review, and security checks

### Expected benefit calculation

- Value of freed document work hours estimated from pilot-measured figures
    + Freed hours per year equal to staff in scope [to be filled] people, multiplied by baseline document hours [to be filled] per person per year, multiplied by the reduction rate of 50%
    + Value per year equal to freed hours multiplied by the average hourly labor cost of KRW [to be filled]
- Earlier estimate of KRW 300 million a year in labor cost savings to be replaced by this calculation once the baseline is measured
- Freed hours counted as capacity for other work, with cash savings arising only from changes in staffing or outsourcing

### Main risks

- (Security breach) Company document exposure prevented by the security owner's review before start and monthly access log checks
- (Wrong content in drafts) Errors in reports prevented by author review of every draft and accuracy sample checks at the midpoint
- (IT capacity) Schedule slip eased by assigned IT hours and an outside support option set before January 2027
- (Cost overrun) Usage cost kept within budget by a monthly usage cap of [to be filled] and monthly cost reports
- (Low use) Low uptake addressed by team training in January 2027 and usage tracking against the weekly use target
