> This English edition is a translation of the Korean original. Some rules were adapted to English writing conventions, and the skill may behave differently from the intent of the original.

# Macro Environment Analysis

The macro environment module covers broad changes the subject cannot control and has no direct exchange with. Its purpose is to record, as facts, the external changes that affect the topic. It contains no interpretation, no evaluation of outlooks, and no solutions.

## Choosing categories

If the user names a framework, follow it. If not, choose only the categories that affect the topic and use a free composition. Do not list categories unrelated to the topic just to fill a template.

| Framework | Categories and order |
|---|---|
| PEST | Policy (political), economic, social, technological |
| STEEP | Social, technological, economic, environmental, policy (political) |
| PESTEL | Policy (political), economic, social, technological, environmental, legal |
| Free composition | The categories among policy, regulation, economy, society, technology, and environment that the topic needs. Order follows what the report emphasizes |

R&D topics often use a free composition centered on policy, regulation, and technology. These frameworks grew in practice from Aguilar (1967), who divided the environment into economic, technical, political, and social sectors in his study of how executives scan their environment. They are not theories with a single correct composition, so choose categories by fit with the topic.

Macro frameworks do not cover markets, industries, competitors, or investment. The micro environment module handles those separately.

## Questions by category

Place each fact in the one category whose question it answers. For facts that are easy to misplace at a boundary, follow the placement rules in SKILL.md. When a fact belongs to a category the user's framework lacks, place it in the closest category of that framework (for example, regulation goes under policy in PEST, and so on).

| Category | Question it answers | Content | Main source types |
|---|---|---|---|
| Policy | Where do the government and political actors intend to go | National strategies, statutory and non-statutory plans, policy directions and investment strategies by field, policies of major foreign countries, political conditions at home and abroad when the scope includes them, and so on | Releases from ministries and local governments, plan literature, reports from international organizations, and so on |
| Regulation | What is required and what is permitted | Enactment and amendment of laws, permits, mandatory standards and certification, deregulation and new regulation, and so on | Legal information systems, legislative records, documents from regulators, and so on |
| Economy | How are conditions across the whole economy changing | Economy-wide indicators such as growth, prices, interest rates, exchange rates, trade, and supply chain conditions | Central banks, statistics agencies, international statistics, and so on |
| Society | How are the makeup of the population and ways of living changing | Demographics, employment, lifestyles and consumer behavior, social issues, and so on | National statistics, official surveys, and so on |
| Technology | Where does the technology stand on its development path | Performance level and limits, technology maturity, R&D level, R&D trends seen in papers, patents, and standards, demonstration and commercialization, technology convergence, and so on | Technology roadmaps, technology level assessments, review papers, research institute reports, academic databases, patent databases, standards body documents, and so on |
| Environment | How is the state of nature and resources changing | Climate, greenhouse gas emissions, pollution, resource reserves and depletion, ecosystems, and so on | Observation data and reports from governments and international organizations, and so on |

## Organizing policy trends

The policy category covers policy directions, and it also covers political conditions when the scope includes them.

- (Policy literature) Organize literature that states a policy direction, such as national strategies, statutory plans, non-statutory plans, and ministry releases, in the table below
- (Political conditions) Write events that shift policy direction, such as changes of government or legislature, elections, geopolitical conflict, and trade disputes, as descriptive bullets. If the user has not said whether to include them, ask during scoping, and write policy directions only when the decision is to leave them out. When political conditions are included, use the category label fixed during scoping as the section title, as given

Divide policy literature by jurisdiction level (major foreign countries, national, regional) and build only the levels that have material. When several policy areas apply (industrial policy, science and technology policy, and so on), add an area column. The default lookback period is the last 5 years.

| Year | Country or agency | Policy name | Background | Content | Measures | Expected effects |
|---|---|---|---|---|---|---|

- The expected effects column carries the effects stated in the policy literature itself. Keep the analyst's evaluation out of it
- Use the official full names of policies and agencies
- A plan drawn up under a law is literature that states a policy direction, so it belongs to policy
- Record a program that carries out a policy by name in the measures column of that policy row. Cover the program's budget, period, and details in the investment category of the micro environment. A policy sets a direction, and a program is the means that carries out that direction with budget
- Record the total investment plan stated in policy literature as the content of that policy

If the subject is a region or a local government, move that region's own policies to internal status. This follows the controllability criterion in SKILL.md.

## Organizing regulation

The regulation category covers binding rules. Record the stage of each rule, such as proposed, pre-announced, promulgated, or in force. The stage decides when the rule starts to apply.

| Year | Country or agency | Law or rule name | Main content | Who it applies to | Stage |
|---|---|---|---|---|---|

Record a fact that cites a provision of a domestic or foreign rule only after comparing it with the current original text obtained in this task. Compare the name of the rule and the provision number (article, paragraph, subparagraph, and so on) with those of the original provision that holds the supporting wording. Use string matching in code to confirm that the key terms the fact statement relies on (the party, requirement, effect, figure, and so on) appear in the original text of that provision. A provision number or its wording becomes a different fact when a single character differs, just as a figure does. Correct a citation that does not match so that it follows the original. When the original text cannot be obtained, leave out the provision number and its content and mark the fact as unconfirmed.

## Organizing technology trends

The technology category records, as facts, where the topic technology stands on its development path. The question comes from the technology S-curve of Foster (1986). The S-curve is the path on which performance gains from cumulative R&D effort are slow at first, speed up in the middle, and slow again as the technology nears its limit. Record what material confirms among the items below.

| What to record | Details |
|---|---|
| Performance level | Current level of key performance indicators, the trend of improvement, theoretical limits or targets, and so on |
| Maturity | TRL, demonstration, stage of commercialization and adoption, and so on |
| R&D level | Leading countries and institutions, levels and gaps between countries, and so on |
| R&D trends | Main research actors and directions, competing approaches, technology convergence, standardization, and so on |

Confirm what you record through the evidence types below.

| Evidence type | Items to check |
|---|---|
| Papers | Main research streams, most-cited topics, emerging keywords, leading research institutions, and so on |
| Patents | Technology areas with growing filings, top applicants, filing countries, technology concentration, and so on |
| Standards | Standardization launched and finalized, participating organizations, and so on |
| Demonstration and commercialization | Prototypes, demonstration results, commercial product launches, and so on |

- Organize each technology separately, following where the topic sits in the classification fixed in the scope section. Neighboring technologies at the same level can stand at different points on their development paths
- Use first the analysis that public literature presents, such as technology roadmaps, technology level assessments, review papers, and research institute reports. For counts of papers and patents, cite the results the literature presents. Add direct queries by the procedure in references/sources.md when a data channel exists
- Record R&D spending, project counts, funding raised, and so on in the investment category of the micro environment. Money is the input into technology development, and the technology category covers the state of the technology that results from that input

For R&D trends, build the table below for each level: overseas, national, and regional.

| Year | R&D organization | R&D content | TRL | Basis for TRL |
|---|---|---|---|---|

Record a TRL only when the source states the level or the source's description clearly fits the definitions below. If the basis is thin, record it as unconfirmed. An estimated TRL presented as a confirmed value distorts later judgments of technology maturity.

| TRL | Definition |
|---|---|
| 1 | Basic principles observed |
| 2 | Technology concept formulated |
| 3 | Experimental proof of concept |
| 4 | Technology validated in lab |
| 5 | Technology validated in relevant environment |
| 6 | Technology demonstrated in relevant environment |
| 7 | System prototype demonstration in operational environment |
| 8 | System complete and qualified |
| 9 | Actual system proven in operational environment |

TRL started at NASA. The definitions above are the general definitions in European Commission Horizon 2020 General Annexes G (2017). If the user specifies field-specific TRL definitions (for example, those set by the responsible agency), use those.

## Order of writing

Within each category, write overseas trends first and then national trends. If the geography includes a region, put regional trends last. When a relationship between overseas and domestic trends (influence, response, difference) is confirmed as fact, record it too. Requests limited to domestic trends skip this order.

## Writing principles

- Describe objective conditions and trends only. Leave out to-be states, solutions, and the analyst's evaluation of outlooks
- Outlooks published by a source can be recorded as facts, together with who made the outlook, the publication year, and the outlook period
- Choose only changes that affect the topic
- Do not record the same fact under several categories. If a fact spans two categories, place it in the one more directly tied to the topic
- Record each fact in the fact register with a MAC- ID

## Check

- Categories follow the user's framework or fit with the topic
- No market, industry, competitor, or investment content has slipped into the macro environment
- Each fact answers the question of the category it sits in
- Programs appear by name in the measures column of their policy row
- Political conditions and the category label follow what the scope decided
- Technology trends are organized separately for each technology
- The expected effects in the policy table repeat what the policy literature states
- No TRL is estimated without basis
- Writing moves from overseas to national to regional
- No interpretation or prescription is mixed in
