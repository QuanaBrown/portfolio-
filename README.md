# Quanesia Brown — Systems, Data & Automation

A professional portfolio connecting business systems analysis with data engineering, operational reporting and workflow automation.

[Connect on LinkedIn](https://www.linkedin.com/in/expressyourbestself/) · [GitHub profile](https://github.com/QuanaBrown)

## Portfolio

- `index.html`: homepage, approach, education, credentials and recruiter contact
- `projects/itsm-reporting.html`: time-context design for operational reporting
- `projects/access-review.html`: evidence collection and owner-led access review
- `projects/lifecycle-pipeline.html`: deduplication, state continuity and publication checks

The reporting and lifecycle case studies describe professional experience at a generalized level. The access-review case study describes an engineering design. The included runnable examples are independently authored, simplified demonstrations using synthetic data. They are not copies of employer implementations.

## Run the evidence

Python 3.10 or newer; no third-party packages required:

```sh
python -m unittest discover -s examples -v
python scripts/check_site.py
```

Twelve behavior checks cover distinct reporting date lenses, unknown access activity, duplicate identities, event ordering, conflicting events and incomplete lifecycle histories.

## Preview

Open `index.html` directly, or run `python -m http.server 8000` from the repository root. The site uses plain HTML and CSS and has no build dependency, analytics, cookies or external font requests.

## Publish

In GitHub repository Settings → Pages, select Deploy from a branch, `main`, and `/ (root)`, then Save. `.nojekyll` allows the static files to be served directly. Verify the deployed URL in Pages settings rather than assuming the first build succeeded.

## Preserved SQL practice

The original README SQL is retained without modification in [examples/oracle-practice-original.sql](examples/oracle-practice-original.sql). It is existing practice material and is not part of the validated Python demonstration. Existing `myfile` and Git history are preserved.

## Maintain the portfolio

Use [the case-study template](docs/CASE_STUDY_TEMPLATE.md) for future projects and [the roadmap](docs/ROADMAP.md) for ongoing improvements. No open-source license is granted at this stage.
