# Changelog fragments

Each pull request that changes what users get adds one file here, instead of editing
`CHANGELOG.md`; the fragments are gathered into `CHANGELOG.md` when a release is prepared
(`uv run towncrier build --version X.Y.Z`), which removes them. Separate files do not conflict
when several pull requests are open at once.

Name: `<issue>.<type>.md`, or `+<short-name>.<type>.md` when there is no issue. The type is the
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) section: `added`, `changed`,
`deprecated`, `removed`, `fixed` or `security`. Two entries for the same issue and type:
`253.fixed.md`, `253.fixed.1.md`.

Content: one or two lines (about 200 characters at most), ending with a full stop, without the
issue number (it is added, as a link, from the file name). Start with the format or component, say
what is now right and what was wrong before; leave the technical detail to the issue or pull
request. A `Changed` entry also says what a user has to do. Link any other reference, such as
`[opengeospatial/cartographic-symbology#259](https://github.com/opengeospatial/cartographic-symbology/issues/259)`:
a bare `owner/repo#n` is not a link in a Markdown file.

```text
CQL2-JSON: an empty `in` list is written `[]`; it was written `{}`.
```

`uv run towncrier build --draft --version X.Y.Z` shows the result without writing it. A change
that users do not see (tests, CI) needs no fragment.
