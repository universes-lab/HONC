# Architecture of Archetypal Universes — Interactive Atlas · Stage 0.1

Editorial shell for A`TUIN / Theory HONC/TD, not a published scientific atlas.

## Contents

- `atlas/` — responsive, bilingual RU/EN editorial site with six chapters, the *exact Russian* scientific warning from the Atlas Contract v1 and an English counterpart, 3 separate scientific status layers, and an empty approved-figures catalog.
- `public_manifest.json` — deny-by-default positive list; `publication_authorized` is `false` and no figures are approved.
- `tools/build_atlas.py` — pure standard-library preview builder; `--release` requires explicit Author release reference, listed per-figure author/science approval, SHA-256 verification and Atlas Contract v1 signoff. Copies only allowed files, not whole repository.
- `workflow-draft/atlas-pages.yml` — manual GitHub Pages workflow template. Not enabled as a workflow until expressly authorized and installed.
- `INVENTORY.md` — factual inventory of five HTML samples; **not** approval or a successful runtime test.

## Preview without publication

Open `atlas/index.html` in a browser for the visual shell. Or from this folder:

```powershell
python tools/build_atlas.py
python -m http.server 8765 --directory .build/atlas-public
```

Then open `http://localhost:8765/`. This site does not contact GitHub or publish anything. `catalog.json` is empty by construction.

To integrate the draft into an existing HONC checkout, copy the **contents** of this package into the repo root on a staging branch; do not overwrite any existing file without checking first. Do not enable GitHub Pages while approval is outstanding.

## Public artifact contract

Stable public figure URLs use `/HONC/figures/<stable-id>.html`; source file names may change in Git while stable IDs remain. Each approved file needs an explicit status and authorization. If a scene uses local sidecar dependencies, builder intentionally stops rather than accidentally omitting these files. A reviewed assets manifest or modular bundling must be added in a later implementation.

This build script gates **publication packaging**, not scientific correctness. Claude_A, Grok, Keeper, Master of Names and the Author provide external verification per the Atlas Contract. The required scene-local 'only [К]/[Д]' control and collision guard cannot be supplied merely by an index page; a legacy sample does not automatically qualify for publication.

## Non-goals

No original HTML is renamed/removed. No GitHub Pages setting or GitHub repository is changed by preparing this package. No use of arXiv/Zenodo. No GitHub Actions workflow is installed or executed. No unpublished scientific material is exposed.
