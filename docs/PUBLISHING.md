# Publishing BODtoJSON to PyPI (provenance)

PyPI shows **“No provenance found”** when a release was uploaded with a
classic API token and without attestation metadata.

## Fix: Trusted Publishing (recommended)

1. On [PyPI](https://pypi.org/manage/project/BODtoJSON/settings/publishing/):
   - **Add a new pending publisher**
   - Owner: `thekakodkar`
   - Repository: `BODtoJSON`
   - Workflow name: `publish.yml`
   - Environment name: `pypi`
2. In GitHub → **Settings → Environments → pypi** (create if needed).
3. Tag a release (e.g. `v3.1.0`) or run the **Publish** workflow manually.
4. The workflow uses `pypa/gh-action-pypi-publish` with `id-token: write`,
   which uploads the wheel/sdist **and** SLSA provenance so the project page
   shows verified provenance.

## Manual upload (no provenance)

```bash
python -m build
python -m twine upload dist/*
```

This still works but PyPI will continue to report no provenance.

## Verify

After a trusted publish, open the project on PyPI → release files should show
provenance / attestation details instead of “No provenance found”.
