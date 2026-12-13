# pycartosym

[![CI](https://github.com/maxcollombin/pycartosym/actions/workflows/ci.yml/badge.svg)](https://github.com/maxcollombin/pycartosym/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/pycartosym.svg)](https://pypi.org/project/pycartosym/)
[![Python versions](https://img.shields.io/pypi/pyversions/pycartosym.svg)](https://pypi.org/project/pycartosym/)
[![License](https://img.shields.io/pypi/l/pycartosym.svg)](https://github.com/maxcollombin/pycartosym/blob/main/LICENSE)

A Python package for lossless transcoding between [CartoSym CSS](https://github.com/opengeospatial/cartographic-symbology) (`.cscss`) and other encodings of the OGC Cartographic Symbology conceptual model (CS-JSON, SLD/SE), plus MapLibre Style as a practical interoperability target.

## Supported Formats

CartoSym-CSS (`.cscss`) and CS-JSON (`.cs.json`) are the two OGC
Cartographic Symbology encodings this package reads and writes losslessly.
SLD/SE (`.sld`, 1.1.0 and 1.0.0, including SLD 1.0.0 with GeoServer
`<VendorOption>` pass-through) is also OGC. MapLibre Style (`.json`) is
the MapLibre/Mapbox de facto spec, not OGC, supported as a practical
interoperability target. All are read and written.

Each codec is covered for the constructs the target format actually
expresses (a symbolizer or property with no equivalent on the other side
raises rather than silently dropping data).

## Installation

### From PyPI

```bash
pip install pycartosym
```

CartoSym-CSS, CS-JSON, MapLibre and the CQL2 API work with the core dependencies. SLD/SE needs
the `sld` extra (`pip install "pycartosym[sld]"`, or `[all]`).

### From Source

```bash
git clone https://github.com/maxcollombin/pycartosym.git
cd pycartosym
uv sync --all-extras
```

The generated ANTLR lexer/parser are already committed under
`src/pycartosym/grammar/generated/`, so no separate grammar build
step is needed. Prefix commands with `uv run`, or activate the
project's `.venv` with `source .venv/bin/activate`.

## Usage

```bash
# Convert (`convert` is the default command, so `cartosym convert IN -o OUT` is the same).
# Formats come from the file extensions; a .json or .xml input is recognised
# from its content.
cartosym <input-file> -o <output-file>

# Without -o (or with -o -), the result goes to stdout; .cscss <-> .cs.json by default
cartosym <input-file>

# Explicit formats: -f/--from and -t/--to (also --from-format/--to-format)
cartosym <input-file> -t <sld|sld:1.0.0|sld:geoserver|maplibre|cscss|csjson> -o <output-file>

# From stdin (the format is recognised from the content)
cat style.cscss | cartosym - -t maplibre

# Several files into a folder (-t names the target format)
cartosym styles/*.cscss -t csjson -o out/

# Check .cscss files against the grammar, .cs.json files against their schema,
# .sld files against the OGC schemas (SLD 1.0.0, SLD/SE 1.1.0) and
# .maplibre.json files with the specification's validator; --validate checks an
# SLD/SE or MapLibre input before converting it, and the output
cartosym validate <file> [<file> ...]

# SLD/SE or MapLibre: the schema of the features (a JSON Schema) gives the
# values of a property a pass is computed from (viz.pass = 2 * level + 1)
cartosym <input-file> -t maplibre --schema <schema.json>

# Fail (exit status 6) when the conversion drops or cannot convert something;
# the warnings say what, and the output is still written
cartosym <input-file> -o <output-file> --strict

# Full option and format reference (also: python -m pycartosym --help)
cartosym --help
cartosym convert --help
```

Exit statuses: 0 success, 1 usage, 2 file not found, 3 invalid input (or output with
`--validate`), 4 unsupported conversion, 5 a construct the target format cannot express,
6 warnings with `--strict`. With several inputs, the highest status of them.

SLD/SE validation needs the `sld` extra (lxml), as SLD conversion does;
GeoServer `<VendorOption>`s are accepted where GeoServer reads them. MapLibre
validation runs the specification's own validator (version 27.0.0, shipped in
the package) with Node.js 22.13 or later; nothing is downloaded, and Node runs
it under its permission model, with read access to the style only.

A few concrete conversions, using the files under [`examples/`](https://github.com/maxcollombin/pycartosym/tree/main/examples/)
(`examples/sld/` for SLD/SE):

```bash
cartosym examples/0-basic.cscss -o out.cs.json
cartosym examples/13-vector-point-circle.cscss -t sld -o out.sld
cartosym examples/sld/1-polygon-fill-stroke.sld -t maplibre -o out.json
```

## Python API

Most users work through the `cartosym` CLI above. The `cql2` submodule also
exposes CQL2 (the OGC 21-065r2 query-expression sublanguage that
CartoSym-CSS embeds in `[ filter ]` selectors and CS-JSON encodes as
`{"op": …, "args": …}`) as a stable, importable API:

```python
from pycartosym import cql2

# CQL2-Text -> expression model
expr = cql2.parse_text("population > 1000")

# Expression model -> CQL2-JSON
cql2.to_cql2_json(expr)
# {'op': '>', 'args': [{'property': 'population'}, 1000]}

# CQL2-JSON selector dict -> CartoSym-CSS filter text
cql2.to_cql2_text({
    "op": "and",
    "args": [
        {"op": "=", "args": [{"property": "a"}, 1]},
        {"op": "like", "args": [{"property": "b"}, "x%"]},
    ],
})
# "a = 1 and b like 'x%'"

# Operator/function vocabulary, derived from the CQL2 Pydantic models
cql2.vocab.SPATIAL_RELATE                       # 's_relate'
"s_intersects" in cql2.vocab.KNOWN_CQL2_CALLS   # True
```

`cql2.parse_tree` is a lower-level entry point for converting an
already-parsed ANTLR `expression` context (as produced while walking the
CartoSym-CSS grammar) — most callers want `parse_text`.

## Development

```bash
uv sync --all-extras
uv run pytest
```

## License

See [LICENSE](https://github.com/maxcollombin/pycartosym/blob/main/LICENSE).
