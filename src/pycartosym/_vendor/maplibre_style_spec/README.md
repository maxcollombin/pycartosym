# MapLibre style validator (vendored)

`gl-style-validate.mjs` is the validator of the MapLibre style specification,
`dist/gl-style-validate.mjs` of the npm package
`@maplibre/maplibre-gl-style-spec` **27.0.0**, copied unchanged. It is a single
self-contained ES module (its dependencies are bundled in it) and imports only
Node's built-in modules; `pycartosym.validation.maplibre_errors` runs it with
`node`, under Node's permission model (read access to this file and to the
style only: no writing, no child process, no worker).

- npm tarball integrity: `sha512-hNd4aBbIyPmIgCxftG5vIknRa0oSG1aJ349pziQj29iH6OSdplWxibkebHw2WPuKpq8VBNx3bJtC9oKpSxyyoQ==`
- `gl-style-validate.mjs` SHA-256: `efa0ab93c190433bf278647a1d7a5c0705a973b01f76c78eff126b77369f2ec8`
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
