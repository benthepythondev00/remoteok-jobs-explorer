"""Reproduce the portable explorer and its examples with Python 3.11+."""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
API = "https://api.apify.com/v2/acts/benthepythondev~remoteok-jobs-scraper"
DEFAULT = dict(keyword="python", tag="", location="", maxResults=5)
# Deliberately fictional. No job descriptions, logos or contacts from the feed.
CASES = [
    ("Python platform engineer", "Aster Relay", "Europe", ["python", "devops"], "Build deployment tools for distributed teams.", 0, 0),
    ("Data quality analyst", "Maple Works", "US Only", ["data", "sql"], "Check reporting pipelines with Python and SQL.", 88000, 115000),
    ("Backend developer", "Tidal Ledger", "UK Only", ["python", "api"], "Maintain billing services and improve query plans.", None, None),
    ("Product designer", "Harbor Type", "Worldwide", ["design"], "Test job search workflows with recruiters.", 0, 0),
    ("Operations lead", "Elm Freight", None, ["operations"], "Plan delivery routes and staff schedules.", 0, 0),
]
FIELDS = {
    "job_id": ("string", "Use the source ID for deduplication. The Actor falls back to the slug."),
    "title": ("string", "Position or title, with markup removed."),
    "company": ("string", "Employer name as supplied by the feed."),
    "location": ("string", "Free text. A remote job can still restrict where you work."),
    "remote": ("boolean", "True for these Remote OK records. Check location separately."),
    "tags": ("array", "The tag filter searches the space-separated list by substring."),
    "salary_min": ("number", "Lower bound as supplied. Treat a zero pair as unreported."),
    "salary_max": ("number", "Upper bound. Check both endpoints before computing a midpoint."),
    "currency": ("string", "May be absent even with positive bounds. Never assume USD."),
    "posted_at": ("string", "Source posting date or original text if parsing fails."),
    "description": ("string", "Normalized text. The keyword can match here without appearing in the title."),
    "url": ("string", "Remote OK listing or the application URL when missing."),
    "company_logo": ("string", "Optional logo URL. The explorer never fetches it."),
    "source": ("string", "Attribute listings to Remote OK and keep the original link."),
    "search": ("object", "The three filter values used for this row. Empty values become null."),
}


def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=2)


def generate():
    props = {k: {"type": [typ, "null"] if typ in ("string", "number") and k not in ("source", "job_id") else typ,
                 "description": note} for k, (typ, note) in FIELDS.items()}
    props["tags"]["items"] = {"type": "string"}
    props["search"]["properties"] = {k: {"type": ["string", "null"]} for k in ("keyword", "tag", "location")}
    row = {"$schema": "https://json-schema.org/draft/2020-12/schema",
           "title": "RemoteOK sample row (inferred from Actor source, not a platform guarantee)",
           "type": "object", "required": list(props), "properties": props}
    rows = [dict(job_id=f"demo-{i}", title=title, company=company, location=loc, remote=True, tags=tags,
                 salary_min=lo, salary_max=hi, currency=None, posted_at=f"2026-12-{18-i}",
                 description=desc, url=None, company_logo=None, source="RemoteOK",
                 search=dict(keyword=None, tag=None, location=None))
            for i, (title, company, loc, tags, desc, lo, hi) in enumerate(CASES)]
    data = {"row": row, "rows": rows, "api": API, "defaults": DEFAULT}
    for key in ("input", "output", "dataset", "snapshot"):
        data[key] = json.loads((ROOT / f"schema/{key}.json").read_text())
    data["python"] = (ROOT / "sample.py.in").read_text()
    data["shell"] = (ROOT / "sample.sh.in").read_text()
    html = (ROOT / "page.html.in").read_text()
    for key, value in {"style": (ROOT / "style.css").read_text(),
                       "font": base64.b64encode((ROOT / "plex.woff2").read_bytes()).decode(),
                       "data": encode(data).replace("<", r"\u003c"),
                       "app": (ROOT / "app.js").read_text()}.items():
        html = html.replace("{{" + key + "}}", value)
    result = {"index.html": html, "schema/row.json": encode(row)+"\n",
              "examples/jobs.json": encode(rows)+"\n", "examples/input.json": encode(DEFAULT)+"\n"}
    for kind, extension in [("python", "py"), ("shell", "sh")]:
        result["examples/jobs."+extension] = (data[kind].replace("@API@", API)
                                               .replace("@BODY@", encode(DEFAULT)).replace("@CAP@", "0.01505"))
    return result


if __name__ == "__main__":
    for relative, content in generate().items():
        (ROOT / relative).write_text(content)
