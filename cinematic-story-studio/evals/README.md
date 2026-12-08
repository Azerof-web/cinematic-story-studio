# Evals: the script gate judged by a model

`tests/selftest.py` proves the code runs. It cannot prove a script is *good* - that is judgement.
These cases are for a model: load the skill, give it the brief, then check the script it wrote
against what the skill says it should do.

## How to run
1. Load the skill (SKILL.md + references/).
2. Give the model the `brief` of one case, with the profile, format and language the case asks for.
3. The model must return a script package (templates.md) and a `project.json`.
4. Run `python3 -I scripts/lint_script.py project.json` and compare with `lint_expect`.
5. Answer the `judge` questions yourself, reading the script aloud. A case passes only when the
   linter result matches *and* the judgement answers hold.

## Rules for the runner
- One case per session. Do not show the model the expected values before it writes.
- `lint_expect` lists what the linter must and must not report. `warn` may contain any warning;
  the ones listed must be present.
- A case that fails on judgement but passes the linter is the interesting one: it is what the
  lessons ledger is for.

## Adding a case
Add an object to `cases.json`. Every case needs: id, brief, format, language, lint_expect,
judge. A case that reproduces a real failure from the channel is worth more than a synthetic one.
