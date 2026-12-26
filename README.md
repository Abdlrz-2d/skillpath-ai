# SkillPath AI

Explore a learning plan from CSV postings or the read-only SQLite database from Job Data Pipeline.

## Quick start

Use Python 3.12 from the repository root. The offline demo uses the standard library.

```sh
python app.py
python -m unittest -v
```

Additional example (see prerequisites below):

```sh
python app.py demo.csv --know Python SQL Git --role Junior
```

## How it works

Open report.html after running. Select skills with --know and filter job titles with --role. The greedy ranking prioritizes newly covered postings, then summed fractional gains. Input columns: id,title,description.

See [app.py](app.py) for `plan` and [test_app.py](test_app.py) for the 4 tests.

## Reference run

Both demo CSV and the project 02 database produced 12 postings and the same first three suggestions: LLM, PyTorch, RAG.

## Scope

Synthetic examples only. Rule-based tags cannot distinguish mandatory skills. The score is neither an employment probability nor a globally optimal curriculum.
