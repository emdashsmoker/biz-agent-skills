# Notes on C-family code

Read this before you set the scope in step 2 if the scope contains C, C++, Objective-C or Pro*C files. In C-family code, the lines that run depend on the build settings, and many relations do not show the name of the call target. Verification checks that line numbers and identifiers exist, but it cannot check for missing relations or interpret sections that do not run, so check these yourself by the criteria below.

## Scope

- Find the sources included in the product in the source lists of the build scripts (Makefile, CMakeLists.txt, configure scripts and others). In a repository without build scripts where an install script compiles the code, find them in the lines with the compile commands. Read the build scripts only. Do not build or run anything.
- Leave test code, benchmarks, sample code and the like out of the scope and state the basis in the report. Exclude test sections kept inside product files by conditional compilation by line range.
- Keep header files in the scope together with the files that implement their declarations. The constants and thresholds used in business rules are defined in headers, and verification accepts only lines within the scope as evidence.

## Conditional compilation

The criteria in this section also apply to `#if` sections in C# and Swift and to conditional assembly sections in assembly.

- Set one baseline build configuration. If the user does not set one, use the defaults of the build scripts or the configuration constants in the source (`mode = ...` and others), and state in the report the file and lines that it rests on.
- Handle a branch by its type.
    + (Optional function) For functions turned on by a build option, exclude the code lines of branches that are off in the baseline build configuration by line range and write the name of the configuration in the reason. Example: "Mail notice configuration not used in the default build".
    + (Excluded from the build) An `#if 0` section is not built in any configuration, so exclude it by line range.
    + (Deployment target) Implementations chosen by operating system or hardware, including those that the build scripts choose by file, are all product code. Keep them together in the same element and state in the report which target the business rules rest on.
    + (Automatic detection) For a branch decided by whether a library is present in the build environment, no baseline can be set. Keep both branches in the element and write the difference in the result as a business rule.
    + (Build type) Keep code that is dropped depending on the build type, such as debug checks, in the element if it is built in the build type of the baseline configuration. If some checks are dropped in the release build, state this in the report.
    + (Version) Keep branches by kernel or library version together in the element, as with deployment targets, and write the difference between versions as a business rule. If the user sets a baseline version, describe the behavior of that version and state in the report whether branches that are not built in that version were kept in the element.
    + (Compiler) Leave branches by compiler and language version, and sections that set default values of macros, in the element.
    + (Unsupported target) Exclude branches for platforms that are not in the build scripts of the repository, and branches for targets other than the one requested (simulators, other models and so on), by line range and write the name of the target in the reason.
- Place directive lines (`#if`, `#else`, `#endif` and others) with the branch that is built. If the built branch spans several elements, place the directive line that opens the section in the element of the built line right after it, and the other directive lines such as `#else` and `#endif` in the element of the built line right before them. If the built branch has no lines, exclude the directive lines by line range together with the branch that is not built. If the built line right after or right before is an excluded item, use the element of the nearest line in that direction that belongs to an element.
- Verification prints the conditional compilation sections that contain lines of elements as scope notes, by condition. For a section divided into branches by `#else` and so on, only the line ranges of the branches with lines of elements are printed. Handle every short branch inside a function by the criteria above as well. Include guards, guards against redefining a macro and `__cplusplus` linkage declarations are not printed. If lines of elements remain in a section after you have handled it, the section is still printed, so for the items left in the last run, check only that the branch is built.
- For conditions whose handling you have decided, write part of the condition in the scope of the code map, as in `"reviewed_conditions": ["USE_MAIL", "_WIN32"]`. Conditions that contain the string are left out of the scope notes and only their number is printed. Use this to single out the remaining conditions in a repository that has many.
- If the business result differs by configuration, write the condition as a business rule. Example: "Rejection notices are only logged if the build has no mail library".
- Narrow the evidence lines of business rules and relations so that they do not cross an excluded branch. If the evidence lines of a business rule include a line outside the element, the verification reports an error. For relations, verification does not check whether the evidence lines are inside or outside the element, so check them yourself.

## Declarations and implementations

- Keep a declaration (header) and its implementation in the same element. If one header holds declarations of several elements, divide the declarations by line range or place the whole header in one shared function element or one public interface element. If you place it in a public interface element, record its relations with the implementing elements.
- Assign the constants, macros, default settings and so on that a business rule rests on to the element of that rule by line range. State in the report that figures taken from default settings can change with run options.
- For methods and templates defined outside a class, assign the line range that contains the definition.

## Indirect calls

- With function pointers, callback registration tables, branches on a state value, virtual functions and macros, the call line does not name the call target. Search for the name of the pointer variable, table, state value, macro and so on, and check both the line that determines the target (assignment of the pointer, registration in the table, creation of the implementation, setting of the state and so on) and the line that uses it.
- If several lines determine the target, use as evidence the line that is selected in the requested procedure and the baseline build configuration.
- For a call made through a macro, read the macro definition to find the actual target.

## Line ranges

- Find the last line of a function by reading its closing brace. Verification does not check whether a line range matches the boundaries of a definition.
- If one function carries out several steps (a `case` per state, a long command handler and so on), divide the line ranges at statement boundaries and distribute them among the elements.
