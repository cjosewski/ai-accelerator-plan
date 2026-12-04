# Schedule presentation templates

`schedule-workbook.xlsx` contains the reviewed workbook's formatting and 95 formulas. Schedule input cells and formula caches are blank in this template; `generate_schedule.py` fills them from `project.json`. The populated workbook is generated, including its numeric formula caches, as a local, untracked export (`--workbook`, written under the ignored `reports/` folder). Excel's full recalculation independently verified the initial generated caches during migration. The November 28, 2026 re-pin (D-PLAN.55/.56) rebuilt the template for 37 deliverable rows: `G2`–`G38` row formulas, totals on row 39, Summary `SUMIFS` ranges over rows 2–38, and the Herd category row removed (category total now on row 19). Its SHA-256 and formula set are pinned in `tests/test_schedule_generation.py`. The November 7 workbook, not kept in this repository, had the earlier 39-row, 99-formula shape and is no longer the formula comparison source.

`schedule-gantt.html` contains presentation markup and JavaScript, with explicit substitution tokens. It has no embedded task or phase table. The generator supplies the registry-derived JSON and narrative summary. Labels used in HTML strings are escaped; SVG text uses textContent.

These templates are presentation sources, not alternative schedule registries. Local workbook overrides are temporary what-if inputs and disappear on regeneration. Change reference hours in the registry after the planning decision is recorded.

Run from the repository root with standard-library Python:

```text
python tools/generate_schedule.py
python tools/generate_schedule.py --check
python tools/generate_schedule.py --workbook
python -m unittest discover -s tests
```

The generator does not contact GitHub. It preserves the current 37-row/5-phase workbook shape and fails if that shape changes; a deliberate template change is required for new deliverables/phases. `--output-root` supports isolated generation. A semantic SHA-256 of the complete registry is embedded in all views, avoiding line-ending differences and circular output hashes.
