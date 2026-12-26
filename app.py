"""SkillPath: explainable skill coverage for a personal job shortlist."""
import argparse
import csv
import html
import re
import sqlite3
from collections import Counter
from pathlib import Path

SKILLS = "Python SQL PyTorch TensorFlow Git Docker Kubernetes AWS Azure pandas FastAPI Spark RAG NLP LLM C++ scikit-learn".split()
ALIASES = {"Kubernetes": "k8s", "scikit-learn": "sklearn", "LLM": "llms?|large language models?",
           "RAG": "retrieval[ -]augmented generation", "Spark": "pyspark"}
RULES = {s: re.compile(r"(?<!\w)(?:"+re.escape(s)+"|"+ALIASES.get(s,re.escape(s))+r")(?!\w)", re.I)
         for s in SKILLS}


def read(path):
    if path.suffix.lower() in {".db", ".sqlite"}:
        db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)
        try:
            yield from db.execute("SELECT id,title,description FROM job_postings ORDER BY id")
        finally:
            db.close()
    else:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                yield row["id"], row["title"], row["description"]


def shortlist(rows, role=""):
    jobs = {}
    for key, title, description in rows:
        if not all(v and v.strip() for v in (key,title,description)):
            continue
        if role.casefold() not in title.casefold():
            continue
        tags = {s for s,r in RULES.items() if r.search(title+" "+description)}
        if tags:
            jobs.setdefault(key.strip(), (title, tags))
    return jobs


def plan(jobs, known, steps=3):
    learned = set(known)
    for _ in range(steps):
        gains = Counter()
        completed = Counter()
        for _, tags in jobs.values():
            missing = tags-learned
            for skill in missing:
                gains[skill] += 1/len(tags)
                if len(missing)==1:
                    completed[skill] += 1
        if not gains:
            break
        choice = min(gains, key=lambda s: (-completed[s], -gains[s], s))
        learned.add(choice)
        yield choice, completed[choice], gains[choice]


def render(jobs, known):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>SkillPath | Personal learning plan</title>
    <style>body{font:17px/1.6 system-ui;background:#f5f4ee;color:#163c40;margin:5% auto;
    max-width:880px;padding:20px}article{background:white;padding:18px;margin:12px 0;
    border-radius:12px}progress{width:100%;accent-color:#207665}h1{font-size:42px}
    input{padding:12px;width:90%}small{color:#37676b}</style>
    <h1>SkillPath</h1>""", f"<p>{len(jobs)} unique postings with recognized tags. "
    "Coverage measures mentions only. It does not predict hiring.</p>",
    "<p>Starting skills: "+html.escape(", ".join(sorted(known)) or "None")+"</p>",
    "<h2>Suggested learning order</h2><ol>"]
    for skill, count, gain in plan(jobs, known):
        parts.append(f"<li><strong>{skill}</strong> · {count} additional fully covered postings"
                     f" · {gain:.2f} total coverage gain</li>")
    parts.append('</ol><h2>Current coverage</h2><input aria-label="Filter" placeholder="Filter by title or missing skill">')
    for key, (title, tags) in sorted(jobs.items(), key=lambda kv: (-len(kv[1][1]&known)/len(kv[1][1]),kv[0])):
        pct = 100*len(tags & known)/len(tags)
        missing = ", ".join(sorted(tags-known)) or "None"
        parts.append(f'<article><b>{html.escape(title)}</b> · {pct:.0f}%'
                     f'<progress value="{pct}" max="100"></progress><small>Missing: {missing}</small></article>')
    parts.append("""<script>document.querySelector('input').oninput = function(){
    document.querySelectorAll('article').forEach(el => {
    el.hidden = !el.textContent.toLowerCase().includes(this.value.toLowerCase())})}
    </script></html>""")
    return "\n".join(parts)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", nargs="?", default="demo.csv", type=Path)
    p.add_argument("--know", nargs="*", default=["Python","SQL"], choices=SKILLS)
    p.add_argument("--role", default="")
    args = p.parse_args()
    jobs = shortlist(read(args.source), args.role)
    if not jobs:
        p.error("No matching jobs with recognized skills")
    Path("report.html").write_text(render(jobs, set(args.know)), encoding="utf-8")
    print(len(jobs), "jobs |", list(plan(jobs, args.know)), "| report.html")
