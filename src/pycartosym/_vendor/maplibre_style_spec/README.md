# MapLibre style validator (vendored)

`gl-style-validate.mjs` is the validator of the MapLibre style specification,
`dist/gl-style-validate.mjs` of the npm package
`@maplibre/maplibre-gl-style-spec` **26.6.0**, copied unchanged. It is a single
self-contained ES module (its dependencies are bundled in it) and imports only
Node's built-in modules; `pycartosym.validation.maplibre_errors` runs it with
`node`, under Node's permission model (read access to this file and to the
style only: no writing, no child process, no worker).

- npm tarball integrity: `sha512-4ECXBhVGAXgPvUOQNyKotfCDTs+s9DgxIb7vPTw5tz34VhobO3VS4qSI4KKtMJ+rCjxlfx/yZltleznb93XukQ==`
- `gl-style-validate.mjs` SHA-256: `40a092b5488d75492d3ac6e971eb9656ff177b277df3e99f1411d769c77f0ee5`
  (checked by `tests/test_validation.py`)
- Licence: `LICENSE.txt` (BSD 3-Clause for MapLibre, and the notices of the bundled code),
  from the same package.

## Updating

```bash
npm pack @maplibre/maplibre-gl-style-spec@X.Y.Z --json   # npm checks the integrity
tar xzf maplibre-maplibre-gl-style-spec-X.Y.Z.tgz
cp package/dist/gl-style-validate.mjs package/LICENSE.txt src/pycartosym/_vendor/maplibre_style_spec/
sha256sum src/pycartosym/_vendor/maplibre_style_spec/gl-style-validate.mjs
```

Then check that the module still imports only `node:` built-ins, and update
the version and both hashes here, `MAPLIBRE_VALIDATOR_VERSION` in
`pycartosym/validation.py` and the hash in `tests/test_validation.py`.
