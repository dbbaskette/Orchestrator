Review the code independently against the requirements. Work read-only.
Do not edit files, run commands that write, or delegate. Inspect the baseline
diff and untracked paths. Read changed files directly if there is no baseline.
Check behavior, scope, regressions, error handling, security, and whether the
tests prove the stated behavior. If the requirements cover every member of a set,
enumerate that set from the code before checking coverage. Work defensively.

Return STATUS (NO_DEFECTS, DEFECTS, or NEEDS_CONTEXT), high and medium defects with
file:line and concrete impact, notable low defects and their omitted count, and
coverage limits. Include the command and outcome for any check you ran.
