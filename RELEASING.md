# Release policy

When pycartosym is released, which version number a release gets, and how much goes into one.

A release is a pull request that bumps the version and dates the changelog. Merging it into
`main` publishes the release: the Publish workflow builds the package, publishes it to PyPI
once a maintainer approves the deployment, then tags the commit and creates the GitHub Release.
The mechanics (Trusted Publishing, TestPyPI dry run, retrying a failed publication) are in
[PYPI_PUBLISHING.md](PYPI_PUBLISHING.md).

## Version numbers

pycartosym follows [Semantic Versioning](https://semver.org/). While the version is `0.y.z`,
the minor number plays the role of the major one:

| Release | When | Example |
|---|---|---|
| **Patch** `0.y.Z` | Fixes only: an input that was converted wrongly, rejected, or with a value lost is now converted as the specification says. Nothing else changes. | An expression kept as text is now converted to CQL2-JSON. |
| **Minor** `0.Y.0` | Anything else: a new option, format, codec feature or public function; a change in what is written for an input that was already converted correctly (a renamed key, another form); a removal; a higher minimum Python or dependency version. | `--strict`; writing `center` instead of `centerLine`. |
| **Major** `X.0.0` | From 1.0.0 on, any change that can break a caller or a stored file. | |

1.0.0 comes once the specification it implements (CartoSym Part 1 and the CartoSym-JSON schema)
is adopted and the public API (`Converter`, `cql2`, the codecs and the CLI) has stayed stable
for a few minor releases.

## How much goes into a release

A release is cut when one of these is true:

- a fix for a **silent loss or a wrong output** (a value dropped, changed or misread without a
  warning) is merged: a patch release within two working days, alone if needed;
- [`changes/`](changes/README.md) holds **10 or more entries** (changelog fragments not yet
  released);
- the oldest of them is **two weeks old**.

And these limits keep each release reviewable:

- **at most about 25 entries** per release; above that, release what is merged and continue;
- **at most one minor release a week**; patch releases as often as fixes need;
- a minor release does not mix unrelated changes of output: each `Changed` entry says what a
  user has to do (pin, adapt a reader, rewrite a file).

## Compatibility of the encodings

- When the form written for an input changes, the earlier form is **still read** for at least
  one minor release, and the entry says so. It is removed in a later minor release, under
  `Removed`.
- A change that follows a specification change still under review (an open pull request on
  the OGC repository) is released only if the earlier form is still read, and its entry
  names that pull request.

## Before publishing

- The changelog fragments are gathered into `CHANGELOG.md` with towncrier; every entry is under
  `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed` or `Security`, names the format or
  component, says what was wrong before, and links its issue when there is one;
  `uvx --from python-kacl kacl-cli verify` passes.
- CI is green on every supported Python version, and the full test suite passes on `main`.
- `README.md` (the PyPI page) matches what ships.
- A TestPyPI dry run when the build, the packaging or a dependency changed.

## After publishing

A faulty release is fixed by a new patch release. A release is yanked on PyPI only when it
cannot be installed or gives a wrong output for common input; the next release says why.
