# Publishing to PyPI

Releases are published by `.github/workflows/publish.yml` using PyPI
["Trusted Publishing"](https://docs.pypi.org/trusted-publishers/) (OIDC) —
no API token is stored as a repository secret.

When to release and which version number to use: [RELEASING.md](RELEASING.md).

## One-time setup

Do this once, before the first publish.

### 1. Register a trusted publisher on TestPyPI

1. Create a [TestPyPI](https://test.pypi.org/account/register/) account
   (separate from your real PyPI account).
2. Go to <https://test.pypi.org/manage/account/publishing/> and add a
   **pending publisher**:
   - PyPI project name: `pycartosym`
   - Owner: `maxcollombin`
   - Repository name: `pycartosym`
   - Workflow name: `publish.yml`
   - Environment name: `testpypi`

### 2. Register a trusted publisher on the real PyPI

Same as above at <https://pypi.org/manage/account/publishing/>, with
environment name `pypi` instead.

### 3. Create the two GitHub environments

In the repo: **Settings → Environments**, create `testpypi` and `pypi`
(names must match the trusted publisher config above exactly). Add a
required reviewer on `pypi` only: merging a version bump starts the
publication, and that approval is the one manual step before PyPI.

## Publishing a dry run (TestPyPI)

**Actions → Publish → Run workflow**, target = `testpypi`. Then verify the
install works from TestPyPI (it only has TestPyPI's own package index, so
dependencies must be pulled from the real PyPI):

```bash
pip install --index-url https://test.pypi.org/simple/ \
  --extra-index-url https://pypi.org/simple/ pycartosym
```

A version can only be uploaded to (Test)PyPI **once** — re-running the dry
run after a failed attempt requires bumping the version first.

## Publishing a real release

Merging a version bump into `main` publishes it. On every push to `main` that
changes `pyproject.toml`, the workflow reads `version`; if `vX.Y.Z` is not
tagged yet, it builds the package, publishes it to PyPI once the `pypi`
environment is approved, then creates the tag and the GitHub Release on that
commit. Any other change to `pyproject.toml` (a dependency, a tool setting)
publishes nothing.

1. In a pull request: gather the changelog fragments of `changes/` into
   `CHANGELOG.md` under a new heading `## [X.Y.Z] - YYYY-MM-DD`
   (`uv run towncrier build --version X.Y.Z --date YYYY-MM-DD --yes`, which
   also removes the fragments), add the compare link of `X.Y.Z` at the bottom
   and point `[Unreleased]` at `vX.Y.Z...HEAD` (Keep a Changelog format,
   checked in CI by `uvx --from python-kacl kacl-cli verify`; the Publish
   workflow stops if the heading is missing), bump `version` in
   `pyproject.toml` and run `uv lock`.
2. **Before merging, verify `README.md` — PyPI's rendered
   `long_description` — is accurate and matches what's about to ship.**
   This has shipped wrong twice before: v0.2.1 fixed a stale
   `long_description`, v0.2.2 fixed relative links that don't resolve on
   PyPI, v0.3.1 fixed outdated "OGC Style & Symbology" naming. Concretely:
   - Build locally and inspect what will actually be uploaded:
     `uv build && tar xOf dist/pycartosym-*.tar.gz --wildcards '*/PKG-INFO'`
     (`uvx twine check dist/*` catches malformed metadata, but not stale
     or wrong *content* — read the `PKG-INFO` itself for that).
   - Compare it against the currently-live PyPI page to catch anything
     stale or unintentionally carried over:
     `curl -s https://pypi.org/pypi/pycartosym/json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['info']['summary']); print(d['info']['description'][:500])"`
   - Read the diff between the two, not just the new copy in isolation —
     a wrong claim is easy to miss when only proofreading the new text.
3. Merge the pull request, then approve the `pypi` deployment of the
   **Publish** run (**Actions → Publish → Review deployments**).
4. If publishing failed, fix the cause and run **Actions → Publish → Run
   workflow** with target `pypi`: it publishes the current version if it is
   still untagged. If only the tag or the GitHub Release failed, re-run that
   failed job.
