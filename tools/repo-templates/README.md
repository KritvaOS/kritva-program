# tools/repo-templates/ — shared tools copied into other repositories

Files here, and a few other files in this repository, are templates: other KritvaOS repositories carry copies of them. The template in `kritva-program` is the master copy (owner decision of 2026-11-15, recorded in `KritvaOS/kritva-standard` `common/tools/README.md`: program-level and commit checks live in kritva-program, and each repository keeps a local copy of what its own CI runs). `tools/publish_repo_progress.py` writes the two progress files into each repository; the other copies are made by hand.

## Shared tools and their copies

[scripts/template_drift/shared_tools.json](../../scripts/template_drift/shared_tools.json) lists each shared tool, its template path here, and the repositories and paths of its copies:

| Tool | Template | Copies |
|---|---|---|
| PR gate | `scripts/pipeline/pr_gate.py` | `scripts/pipeline/pr_gate.py` in mind, motion, sdk, sense, skill |
| Progress report | `tools/repo-templates/progress_report.py` | `scripts/progress_report.py` in core, community, sense, motion, mind, skill, sdk, sim |
| Progress check workflow | `tools/repo-templates/progress-check.yml` | `.github/workflows/progress-check.yml` in the same eight |
| Commit format checker | `scripts/security/check_commit_format.py` | `scripts/security/` in core, community, sense, motion, mind, skill, sdk, studio, standard |
| Commit message checker | `scripts/security/check_commit_messages.py` | the same nine |
| Conflict-marker checker | `scripts/security/check_conflict_markers.py` | core (`scripts/vendor/`), community, studio, standard (`scripts/security/`), sense, motion, mind, skill, sdk, sim (`scripts/`) |

The reference copies in `KritvaOS/kritva-standard` `common/tools/` are not listed: that repository records them as non-authoritative copies with their own hash table, due for removal. The private repositories (kritva-enterprise-program, kritva-raas) cannot be read anonymously and are reported as not checked. This list says where copies are; it is not a pin manifest, whose home is an open owner decision (Q-OD-04).

## Template drift check

[scripts/template_drift/check_template_drift.py](../../scripts/template_drift/check_template_drift.py) compares the SHA-256 of each listed copy, on the default branch of its repository, with the template in this checkout. The `template-drift` workflow runs it on pull requests that change a template or the check, weekly, and on demand. A copy passes when:

- it is byte-identical to the template, or
- it declares itself a local variant (below).

Anything else is drift. A listed copy that no longer exists is drift too.

### Declaring a local variant

A repository that needs a deliberately different copy puts this marker line in a comment within the first 30 lines of the file, with the reason:

    # kritva-template: local-variant (reason, for example: repository-specific task prefixes)

The check then reports the copy as a declared local variant and stops comparing it. Use the marker only for a deliberate difference; a copy that should match is updated from the template instead.

### Ratchet

[scripts/template_drift/known_drift.json](../../scripts/template_drift/known_drift.json) lists the copies that already differed when the check was added (2026-12-18). Known drift is reported and does not fail the check; any other drift fails it. When a listed copy matches again, the report says so: remove its entry. A pull request that changes a template on purpose turns every copy into new drift, so it either lists the copies still to update in `known_drift.json` (and the follow-up pull requests remove them) or comes with the matching downstream pull requests. `--write-known` rewrites the list from the current state; review its diff before committing it.

The check is not a required check of this repository, and it reads other repositories only; it never changes them.

Run it locally:

    python3 scripts/template_drift/test_check_template_drift.py -v
    python3 scripts/template_drift/check_template_drift.py
