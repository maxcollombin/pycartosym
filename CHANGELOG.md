# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.10.0] - 2026-12-13

### Changed

- CartoSym-CSS: `-a ^ 2` is read as `-(a ^ 2)` and `-2 ^ 2` as -4, as in the specification; they were read as `(-a) ^ 2` and `(-2) ^ 2` ([#316](https://github.com/maxcollombin/pycartosym/issues/316)).
- CartoSym-JSON: member access and indexing are the operations `.` and `[]` (`a[0].b`), as in the specification, and a quoted `"a.b"` is one property; they were a property named `a[0].b`. The SLD/SE and MapLibre writers refuse these operations; a style that relied on a dotted property name must quote it ([#340](https://github.com/maxcollombin/pycartosym/issues/340)).
- CartoSym-JSON: a text alignment is written `horizontal` and `vertical`, as in the specification; it was written `hAlignment` and `vAlignment`, which are still read.

### Removed

- CartoSym-CSS and CartoSym-JSON: a fill has `randomDots: { density }` and a `stipple` that is a bitmask of 32 integers or a name (`faint` to `veryHeavy`), as in the specification; `dotpattern` and the former `stipple: { ratio }` are no longer read. Rewrite them as `randomDots` ([#334](https://github.com/maxcollombin/pycartosym/issues/334)).
- CartoSym-JSON: the system identifiers `dataLayer.featuresGeometryDimensions` and `feature.geometryDimensions` are no longer read; the specification names them without the final `s`. Rename them to `dataLayer.featuresGeometryDimension` and `feature.geometryDimension` in existing styles.

### Fixed

- CartoSym-CSS: adjacent text literals are joined with nothing added (`'a' 'b'` is `ab`), in expressions, text values and metadata, as in the specification; expressions kept the inner quotes (`a' 'b`) and metadata joined with a space ([#229](https://github.com/maxcollombin/pycartosym/issues/229)).
- CartoSym-CSS and CartoSym-JSON: a `font` on the symbolizer, a marker or a label is read and written back; it was rejected on the symbolizer and dropped on a marker or a label ([#250](https://github.com/maxcollombin/pycartosym/issues/250)).
- CartoSym-CSS: an Image `size` of two values (`6 mm 4 mm`) or of one axis (`size.x: 6 mm`) is read as a point `{ "x": ..., "y": ... }`; it was a string or a key `size.x` ([#251](https://github.com/maxcollombin/pycartosym/issues/251)).
- CartoSym-CSS: a CartoSym-JSON negation (`-` with one argument) is written `-a`, and a negative base of `^` in parentheses; the negation was written as a Python dict ([#317](https://github.com/maxcollombin/pycartosym/issues/317)).
- MapLibre and SLD/SE: a rule that tests `viz.pass` or `feature.pass` combines with any number of overlapping sibling rules and their nested rules, one layer per distinct drawing; it was limited to the sibling rules that did not overlap ([#323](https://github.com/maxcollombin/pycartosym/issues/323)).
- CartoSym-CSS: a comment inside an array or a nested object, such as a `colorMap` entry list or a `stroke` block, is skipped; it raised an error or dropped the member after it ([#331](https://github.com/maxcollombin/pycartosym/issues/331)).
- CartoSym-CSS and CartoSym-JSON: `cap` is read and written inside a stroke's `casing` and `center`, as in the specification; it was dropped without a warning ([#332](https://github.com/maxcollombin/pycartosym/issues/332)).
- SLD/SE and MapLibre: an element update with an index past the end of the array is ignored with a warning, and only the index right after the last element adds one; it padded the array with empty elements ([#336](https://github.com/maxcollombin/pycartosym/issues/336)).
- CartoSym-CSS and CartoSym-JSON: a marker's `placement` (`at`: points, vertices, interior, first, last, centroids) is read and written; it was dropped without a warning from CartoSym-CSS and rejected in CartoSym-JSON ([#339](https://github.com/maxcollombin/pycartosym/issues/339)).
- MapLibre and SLD/SE: two nested rules that select the same feature are resolved together, the properties of the later one no longer repaint those of the earlier one ([#357](https://github.com/maxcollombin/pycartosym/issues/357)).
- MapLibre and SLD/SE: the rules of a data layer are resolved pass by pass and scale by scale when a rule tests `viz.pass`, `feature.pass` or `viz.sd`, or when nested rules can select the same feature; rules that test the same pass, a pass test inside a rule that tests another one, scale ranges that overlap, and rules that set different parts of the symbolizer no longer repaint one another or multiply the layers ([#358](https://github.com/maxcollombin/pycartosym/issues/358)).
- MapLibre and SLD/SE: a rule without a selector at the root of a style sheet applies to every other rule, which overrides it; MapLibre refused such a style, and SLD/SE wrote it as a rule of its own ([#359](https://github.com/maxcollombin/pycartosym/issues/359)).
- MapLibre and SLD/SE: a rule that tests `viz.pass` or `feature.pass` merges the rules of the whole style sheet that select the same feature, and its own nested rules, in document order; a nested rule that sets nothing is no longer drawn over another nested rule.

## [0.9.0] - 2026-12-06

### Added

- SLD 1.0 reader: a `ColorMap` of type `values` or `intervals`, and a per-entry `opacity`, are now read (as conditional channels and an `opacityMap`); they raised before ([#308](https://github.com/maxcollombin/pycartosym/issues/308)).
- CartoSym-CSS and CartoSym-JSON: a label `placement` accepts `curvesWithLine` and `alternate` (a boolean or a boolean expression), read and written; both were rejected ([#315](https://github.com/maxcollombin/pycartosym/issues/315)).

### Changed

- CartoSym-CSS and CartoSym-JSON: a resource has `url`, as in the specification, and `uri` is still read as `url`; `uri` was written. Write `url` from now on; files with `uri` need no change ([#321](https://github.com/maxcollombin/pycartosym/issues/321)).

### Fixed

- CartoSym-CSS to CS-JSON: a bare boolean selector in a chain (`[class = 'path'][marked]`) is kept; it was dropped without a warning ([#305](https://github.com/maxcollombin/pycartosym/issues/305)).
- CartoSym-CSS and CartoSym-JSON: a variable can hold a whole stroke or fill (`@outline = { color: #232323; width: 0.2 m }`, `stroke: @outline`); the instance was written as text and the property using it dropped ([#307](https://github.com/maxcollombin/pycartosym/issues/307)).
- CartoSym-CSS: a `colorMap` or `opacityMap` entry may carry its legend name as `{value, color, 'name'}`, read and written; the name was dropped on write and the entry garbled on read ([#310](https://github.com/maxcollombin/pycartosym/issues/310)).
- CartoSym-JSON, CartoSym-CSS and SLD/SE: a style `metadata.id` is read and written (`.id` in CartoSym-CSS, `UserStyle` name in SLD/SE); it was rejected ([#318](https://github.com/maxcollombin/pycartosym/issues/318)).
- CartoSym-CSS and CartoSym-JSON: a style `abstract` is read as `description`, and `.description` is written; `.abstract` was written, which the specification does not have ([#319](https://github.com/maxcollombin/pycartosym/issues/319)).
- CartoSym-JSON: marker element updates are written as an array of `{index, value}`, as the schema now requires, and every update of a rule is kept; the lone object was written and later updates were dropped ([#320](https://github.com/maxcollombin/pycartosym/issues/320)).
- SLD: the feature type named in `LayerFeatureConstraints` selects the data layer of a style whose `FeatureTypeStyle` names none; it was ignored ([#322](https://github.com/maxcollombin/pycartosym/issues/322)).

## [0.8.1] - 2026-11-29

### Fixed

- CartoSym-CSS reader: a graphic's `transform.translation` (`2 3`, `2 px 3 px`) is read as a point and written back; it was kept as text, and the CartoSym-CSS writer dropped it. The SLD/SE writer writes it as `se:Displacement`, added to the `position` when both are plain numbers ([#282](https://github.com/maxcollombin/pycartosym/issues/282)).
- CartoSym-CSS: a multi graphic inside a multi graphic (`Graphic { elements: [ ... ] }`) and the `element` of a `GraphicInstance` are read and written back; the nested graphics were read as one string and written as an empty `Graphic { }` ([#283](https://github.com/maxcollombin/pycartosym/issues/283)).
- CartoSym-CSS reader: an unsupported member of `fill` or `stroke`, such as a `gradient`, is reported with a warning; it was dropped without one ([#284](https://github.com/maxcollombin/pycartosym/issues/284)).
- CartoSym-CSS reader: the `size` of an Image `outline` is a number; it was kept as text. The SLD/SE and MapLibre writers refuse an Image outline, which they have no form for, instead of dropping it ([#285](https://github.com/maxcollombin/pycartosym/issues/285)).
- CQL2-JSON: `T_METBY`, `T_OVERLAPPEDBY`, `T_STARTEDBY` and `T_FINISHEDBY` are written `t_metBy`, `t_overlappedBy`, `t_startedBy` and `t_finishedBy`, as in CQL2; they were written in lower case. The lower-case names are still read ([#287](https://github.com/maxcollombin/pycartosym/issues/287)).
- CartoSym-CSS reader: the geometry manipulation functions of the geometry part (`s_offsetCurve`, `s_centroid`, `s_voronoiLines`, `s_voronoiPolygons`, `s_delaunayTriangles`) are read with their own casing, whatever the case written; `S_OFFSETCURVE` stayed upper case, so a style did not read back as written ([#288](https://github.com/maxcollombin/pycartosym/issues/288)).
- Validation: GeoServer's other SLD 1.0.0 extensions (`Displacement` and `AnchorPoint` in a `Graphic`, `Priority` and a shield `Graphic` in a `TextSymbolizer`, `PerpendicularOffset` on a line, `Transformation`, `Background`, an expression in `Geometry`, and more) are accepted, in any order, when checking GeoServer SLD; GeoServer's own `poi.sld` was reported as invalid ([#297](https://github.com/maxcollombin/pycartosym/issues/297)).
- SLD/SE: a `RasterSymbolizer` without channels, colour map or relief (GeoServer's default raster style, `<Opacity>` only) reads as a rule selecting `dataLayer.type = coverage`, and such a rule is written back as a `RasterSymbolizer`; the raster was lost, and the style could not be written back ([#298](https://github.com/maxcollombin/pycartosym/issues/298)).

## [0.8.0] - 2026-11-28

### Added

- CLI: `cartosym validate` and `--validate` check SLD/SE against the OGC schemas (SLD 1.0.0, SLD/SE 1.1.0, shipped with the package, validated by lxml; GeoServer `<VendorOption>`s by GeoServer's rules) and MapLibre styles with the specification's validator, shipped with the package and run by Node.js 22.13 or later under its permission model. `--validate` also checks an SLD/SE or MapLibre input before converting it; for these formats it checked nothing, without saying so. `pycartosym.validation` exposes `sld_errors()` and `maplibre_errors()` ([#293](https://github.com/maxcollombin/pycartosym/issues/293)).
- CLI: `-` reads the input from stdin; a `.json` or `.xml` input (and stdin) is recognised from its content (CartoSym-JSON, MapLibre, SLD/SE, else CartoSym-CSS).
- CLI: `-f`/`--from` and `-t`/`--to`, short forms of `--from-format` and `--to-format`.
- CLI: `cartosym convert` names the conversion command, which stays the default (`cartosym IN -o OUT` still works); `cartosym --help` lists the commands.
- CLI: several inputs convert into a folder (`cartosym *.cscss -t csjson -o out/`); `validate` checks several files. The exit status is the highest of the files.
- `python -m pycartosym` runs the CLI, and `pycartosym.cli.main()` takes the argument list.

### Changed

- CLI: `validate` on a CartoSym-CSS file also gives the number of metadata entries and styling rules (`--json`: `metadata`, `stylingRules`).
- CLI: without `-o` (or with `-o -`), the result is printed to stdout, as with `--print`; it was an error. `--print` now only adds stdout when writing a file.

### Deprecated

- CLI: `cartosym parse` is an alias of `cartosym validate` and warns; it will be removed in a later minor release.

### Fixed

- CLI: `--log-level` accepts the level in any case (`debug`).
- CLI: `--validate` checks CartoSym-CSS output too (it reads it back), and output printed with `--print`; it checked only a CS-JSON output file.
- CLI: a missing output folder is created; the error was `file not found` with the output path. An existing output file is refused before the conversion runs, not after.
- CLI: an unknown option or a bad argument exits with status 1 (usage); it exited with argparse's 2, the status of a missing file.

## [0.7.0] - 2026-11-28

### Added

- CLI: `--strict` exits with status 6 when the conversion reports a warning (a value dropped or not converted), so a script can tell a lossy conversion from a clean one; the output is still written. The README lists the exit statuses.

### Changed

- Metadata: the specification has a `title` and a `description`, no `abstract` ([opengeospatial/cartographic-symbology#137](https://github.com/opengeospatial/cartographic-symbology/issues/137)). SLD/SE reads a style's `Abstract` as the `description` and writes the `description` as the `Abstract`; a style with both an `abstract` and a `description` is refused, as SLD/SE has one `Abstract`. The `abstract` field is still read and written back as given, so a file that has one still converts. The examples use `.description`.
- CartoSym-CSS metadata: `.author`, `.keyword` and `.geoDataClass` take one value per line, as in [opengeospatial/cartographic-symbology#259](https://github.com/opengeospatial/cartographic-symbology/issues/259). The reader refused these lines (a style written with authors did not read back), and the writer now emits one line per value instead of a comma-separated `.keywords` / `.geoDataClasses`. The plural lines are still read.
- CS-JSON writer: a stroke's center line is written as `center`, the name in the specification text, the UML and the revised schema (it was written `centerLine`, the name of the earlier schema). `centerLine` is still read.

### Fixed

- CQL2-JSON: an empty `in` list (`x in ()`, allowed by CartoSym though not by CQL2) is written `[]`; it was written `{}` ([#241](https://github.com/maxcollombin/pycartosym/issues/241)).
- CartoSym-CSS reader: a conditional (`c ? a : b`) given as an argument of a function call with several arguments, such as `concatenate(class = 'european' ? 'E' : 'F', number)`, is read as a conditional; its condition took in the rest as a string ([#242](https://github.com/maxcollombin/pycartosym/issues/242)).
- CQL2-JSON: a bare word in an operation on a System Identifier, such as `viz.sd / scale` or `viz.sd > scale`, is a property reference; it was written as the text `"scale"`, which changed the meaning without a warning. Only a bare word compared with `dataLayer.id`, `dataLayer.type` or a `month` System Identifier is a value (`dataLayer.type = vector`) ([#253](https://github.com/maxcollombin/pycartosym/issues/253)).
- CartoSym-CSS reader: an expression for the `opacity` of a graphic (`Dot { opacity: confidence * 0.5 }`), of a font or of a font outline is converted to CQL2-JSON; it was written as the text of the expression, which the schema rejects for a font. The CartoSym-CSS writer writes a font or outline expression back as CartoSym-CSS instead of a Python dict ([#252](https://github.com/maxcollombin/pycartosym/issues/252)).
- CartoSym-CSS reader: a resource member of an Image given by an expression, such as `uri: concatenate('symbols/', kind, '.svg')` or `uri: kind`, is converted to CQL2-JSON; it was written as the text of the expression, which named a file `concatenate(...)` and still passed `--validate`. The CartoSym-CSS writer writes it back as an expression, and the SLD/SE writer refuses it with a clear message, as `xlink:href` is a fixed URI ([#255](https://github.com/maxcollombin/pycartosym/issues/255)).
- CartoSym-CSS reader: an unquoted bound of `INTERVAL(...)`, such as `INTERVAL(plannedStart, plannedEnd)`, is a property reference (or a System Identifier, or an expression); it was written as the text of its name, which could not be told from an instant string and which the schema rejects. The CartoSym-CSS writer writes such a bound back without quotes ([#256](https://github.com/maxcollombin/pycartosym/issues/256)).
- CartoSym-CSS reader: assigning a member of a marker element, such as `marker.elements[1].tint: purple` or `marker.elements[1].image.uri: 'a.svg'`, alters only that member of the element (`{"index": 1, "value": {"type": "Image", "alter": true, "tint": "purple"}}`), the `type` taken from the enclosing rule's marker; the rule lost its whole symbolizer without a warning. A `marker.elements[N]` value that is not a graphic is now reported ([#257](https://github.com/maxcollombin/pycartosym/issues/257)).
- CartoSym-CSS reader: an unknown symbolizer property (`foo: 1`, `extrusion: { ... }`) is ignored on its own with a warning naming it, as the core clause asks for what a Consumer does not understand. A plain value was dropped without a warning, and an object value made the whole symbolizer of the rule be dropped ([#254](https://github.com/maxcollombin/pycartosym/issues/254)).
- CartoSym-CSS reader: a property whose name starts like a System Identifier (`visible`, `visitors`, `dataLayerName`) is a property; it was read as a System Identifier, since only the start of the name was compared. A boolean property used as a selector (`[visible]`, also in a nested rule) is kept; it was dropped, so the rule applied to every feature. The SLD/SE and MapLibre writers write it as an equality with `true` ([#225](https://github.com/maxcollombin/pycartosym/issues/225), [#267](https://github.com/maxcollombin/pycartosym/issues/267)).
- CartoSym-CSS reader: `label.elements: [ ... ]` and `marker.elements: [ ... ]` set only the elements (`"alter": true`), and the writer writes such an alteration back in that form; the rule lost its whole symbolizer without a warning, and the properties of the graphics in the array were reported as unknown symbolizer properties. Another unknown member such as `marker.opacity` is now reported ([#226](https://github.com/maxcollombin/pycartosym/issues/226)).
- CartoSym-CSS reader: an indexed update of a marker element that CS-JSON cannot hold is reported: a second one in the same rule (CS-JSON has one `{"index", "value"}` object per marker), or one in a rule that also sets the whole marker. Both were dropped without a warning ([#264](https://github.com/maxcollombin/pycartosym/issues/264)).
- CartoSym-CSS reader: an expression for the `opacity` of the `fill` or `outline` of a shape graphic (`Circle { fill: { opacity: confidence } }`) is converted to CQL2-JSON; it was written as the text of the expression ([#265](https://github.com/maxcollombin/pycartosym/issues/265)).
- CartoSym-CSS reader: a graphic's `transform.scaling` given as an array (`(a, b)`) or an object (`{ x: speed / 10; y: 2 }`), whose factors may be expressions, is converted to CS-JSON (`[...]` / `{"x": ..., "y": ...}`, the two forms of a point); it was written as text. The CartoSym-CSS writer writes such a scaling back ([#266](https://github.com/maxcollombin/pycartosym/issues/266)).

## [0.6.7] - 2026-11-24

### Added

- MapLibre: `viz.pass` orders the layers (a layer of a pass comes after those of the previous pass; a rule without a pass is in pass 0). `feature.pass` still raises, it has no MapLibre equivalent.
- `examples/passes/`: CartoSym-CSS cases for nested-rule overriding, `feature.pass`, `viz.pass`, casing and `zOrder`, with the SLD/SE and MapLibre that pycartosym writes from them.

### Changed

- SLD/SE writer: a rule that does not test `viz.pass` applies in pass 0 only, as settled in [opengeospatial/cartographic-symbology#198](https://github.com/opengeospatial/cartographic-symbology/issues/198), so it goes into the first `se:FeatureTypeStyle`; a style that mixed rules with and without `viz.pass` was refused.

### Fixed

- Bundled schema: replaced by the revised CartoSym-JSON schema of the specification (`capabilities`, `viz.pass`, `feature.pass`, `fill`/`stroke` `null`, expressions of any type as arguments, `horizontal`/`vertical`), keeping the Part 2 additions pycartosym reads and writes (`Circle`, `Arc`, `SectorArc`, `ChordArc`, shape `outline`, stroke `cap`/`join`/`patternGap`).
- `examples/passes/`: `marker: null;` on each top-level rule, so that the default Dot is not drawn on every feature ([opengeospatial/cartographic-symbology#212](https://github.com/opengeospatial/cartographic-symbology/issues/212)). The MapLibre files of 01 and 02 (written with ids the writer no longer produces) are removed and 08 is regenerated; a test now checks each example against what the writers produce.
- CartoSym-CSS and CS-JSON: a call without argument as the value of a property (`opacity: random()`) is read and written back; it was refused with a validation error. SLD/SE and MapLibre have no equivalent and still refuse it, with a clear error.
- CQL2-Text writer: a property named `null`, `true`, `false` or another keyword, or whose name is not a plain identifier, is written double-quoted; written bare, `"null"` read back as the `null` literal.
- CartoSym-CSS writer: `%` is written as an infix operator with the precedence of `*` and `/`; a right operand of the same precedence keeps its brackets (`a - (b - c)` was written `a - b - c`), and so does a nested `and` / `or` written as a later operand.
- CartoSym-CSS writer: the `tint` and `blackTint` of an Image are written as colors; the `[r, g, b]` array was read back as a string.
- CartoSym-CSS and CS-JSON: `fill: null` and `stroke: null` are kept (they were dropped when reading CartoSym-CSS and refused by the bundled schema). `null` means the entity is not drawn by that property, as for `marker` and `label`; SLD/SE and MapLibre write nothing for it.
- SLD/SE and MapLibre: a rule with refinements no longer draws the features its refinements select (they were drawn twice, the parent's stroke under the refinement's). The parent's selector now excludes its refinements' property selectors; refinements that test a system identifier (`viz.pass`, `feature.pass`, scale) still stack. Two refinements that select the same feature are both still drawn.
- CS-JSON: a `marker` given as an expression (`{"property": "m"}`, a variable reference) is read and kept, as the revised schema allows. It has no CartoSym-CSS or SLD/SE or MapLibre form and is refused with a clear error by the writers.
- CS-JSON: shapes that are valid in the revised schema and were rejected are read: a boolean `selector` (`true` selects everything, `false` nothing; written as `[true]` in CartoSym-CSS, no filter in SLD/SE and MapLibre), `stroke.center` (the name in the specification text, read as `centerLine`), the unit key `inch` (read as `in`), an RGB colour whose components are expressions or that only overrides some of them (`{"alter": true, "r": 100}`), and a variable reference into an included file (`"base.cs.json#/$variables/w"`, written as `@w`). The bundled schema accepts `inch` and the file-qualified reference. A colour with expression or partial components has no CartoSym-CSS or SLD/SE form and is refused with a clear error.
- CartoSym-CSS: a nested rule without a selector keeps none, instead of receiving a copy of its parent's selector, so it merges into its parent (the last of several siblings wins) in SLD/SE and MapLibre; it was written as a separate rule that was drawn too ([#190](https://github.com/maxcollombin/pycartosym/issues/190)).
- SLD/SE: the vertical offset of a graphic or label `position` is written as the opposite `se:DisplacementY` and read back the same way: a positive `y` points down in CartoSym and up in `se:DisplacementY`. Offsets were written with the wrong vertical direction.
- The colour name `fuchsia` (the spelling of the revised schema) is accepted next to the misspelled `fuschia`, in CS-JSON, CartoSym-CSS and SLD/SE; each is kept as given.
- CQL2-JSON writer: a `capabilities.*` System Identifier (such as `capabilities.opacity`) is written as `sysId`, like `viz.*` and `dataLayer.*`; it was written as a property.
- CartoSym-CSS and CS-JSON: a conditional expression whose branches are colors (`color: class = 'european' ? #d0483a : #9a958b;`) is read and written as a CQL2-JSON expression, and written back as CartoSym-CSS.
- CartoSym-CSS and CS-JSON: an expression as the value of `zOrder` (`zOrder: z_order;`, `zOrder: 0 - z_order;`) and a bare property as the value of `opacity` are read and written as CQL2-JSON instead of text or dropped.

## [0.6.6] - 2026-11-18

### Added

- `feature.pass` is a system identifier: CartoSym-CSS `[feature.pass = 0]` is read as `{"sysId": "feature.pass"}` instead of a property, and the SLD/SE writer turns rules that differ only by their `feature.pass` into the symbolizers of one `se:Rule`, in pass order; the SLD/SE reader reads a symbolizer kind repeated in one `se:Rule` (casing, parallel strokes, which the second used to override) as one rule per `feature.pass` ([#203](https://github.com/maxcollombin/pycartosym/issues/203)).

### Fixed

- Bundled schema: a stroke accepts `dashOffset` (a unit value), as the converters already read and write it ([#182](https://github.com/maxcollombin/pycartosym/issues/182)).
- SLD/SE and MapLibre writers: a nested rule without a selector refines its parent (its symbolizer is merged into the parent's, as if its curly brackets were removed) instead of becoming an `se:ElseFilter` rule that lost the parent's selector, or an error in MapLibre; the SLD reader reads an `se:ElseFilter` rule as the negation of the earlier rules' selectors ([#190](https://github.com/maxcollombin/pycartosym/issues/190)).
- CartoSym-CSS: a string literal that reads like a number, a boolean or `null` (`'1000'`, `'true'`, `'null'`) is written with its quotes, so it reads back as a string ([#192](https://github.com/maxcollombin/pycartosym/issues/192)).
- CartoSym-CSS: `not` over `and` / `or` is written with its brackets (`not (a = 1 or b = 2)`) instead of changing its meaning ([#193](https://github.com/maxcollombin/pycartosym/issues/193)).
- CartoSym-CSS: a graphic's `transform.scaling` is written (`transform: {orientation: 45; scaling: 2 3}`) and read back as `[x, y]` instead of being dropped ([#195](https://github.com/maxcollombin/pycartosym/issues/195)).
- CartoSym-CSS: symbolizer vendor properties (`vendor.<vendorName>.<propertyName>`) are written and read back instead of being dropped; a value without a CartoSym-CSS form is reported ([#196](https://github.com/maxcollombin/pycartosym/issues/196)).
- CartoSym-CSS: a property path with a numeric part (`purpose.0`, `purpose.0.general`) in a conditional is read as one property instead of a tuple or a garbled comparison ([#194](https://github.com/maxcollombin/pycartosym/issues/194)).
- CS-JSON: an angle given as the schema's `{"deg": …}` / `{"rad": …}` object (e.g. `transform.orientation` of a fill or stroke pattern) is accepted and kept as given instead of failing validation; CartoSym-CSS writes one holding an expression instead of failing ([#191](https://github.com/maxcollombin/pycartosym/issues/191)).
- A one-line source string longer than a file name may be (a CS-JSON or CartoSym-CSS style passed to `read`) is read as content instead of raising `OSError: File name too long` on Python 3.10-3.13 ([#199](https://github.com/maxcollombin/pycartosym/issues/199)).
- MapLibre: `isNull` is written as `["==", ["get", k], null]` and its negation as `["!=", ["get", k], null]`, which also hold for a property set to null, instead of `!has` / `has`; both are read back as `isNull` ([#197](https://github.com/maxcollombin/pycartosym/issues/197)).
- MapLibre: a symbolizer with only vendor properties raises the unknown-vendor-extension error instead of being dropped without a warning ([#198](https://github.com/maxcollombin/pycartosym/issues/198)).

## [0.6.5] - 2026-11-16

### Fixed

- CartoSym-CSS: `marker` and `label` set to `null`, to an empty `{ }` or to `{ elements: [] }` are kept in both directions instead of being merged into one form ([#174](https://github.com/maxcollombin/pycartosym/issues/174)).
- CartoSym-CSS: a style with many rules converts instead of failing on the depth of the parse tree, which is now walked iteratively ([#178](https://github.com/maxcollombin/pycartosym/issues/178)).
- CartoSym-CSS: `colorChannels` and `singleChannel` expressions are written back as infix CartoSym-CSS ([#172](https://github.com/maxcollombin/pycartosym/issues/172)), and `contains`, `startsWith` and `endsWith` as lower-camel-case function calls ([#173](https://github.com/maxcollombin/pycartosym/issues/173)).
- CartoSym-CSS: `stroke.dashOffset` is kept (it was dropped without a warning) and written back ([#182](https://github.com/maxcollombin/pycartosym/issues/182)). SLD/SE and MapLibre raise a clear error for it, as neither has a mapping.
- CartoSym-CSS: a `dashPattern` with units (`[ 8 px, 4 mm ]`) is read as unit values instead of being ignored ([#183](https://github.com/maxcollombin/pycartosym/issues/183)). SLD/SE writes lengths in pixels only; a length in another unit raises an error.
- CartoSym-CSS: a bare name in label placement (`priority: elevation`) is a property reference, not a string ([#184](https://github.com/maxcollombin/pycartosym/issues/184)).
- CartoSym-CSS: the hex colour of a `Dot`, and the `tint` and `blackTint` of an `Image`, are written as `[r, g, b]` like other colours ([#185](https://github.com/maxcollombin/pycartosym/issues/185)).
- CartoSym-CSS: `''` and `\'` in a styling rule name are read as a quote, and the name is written back escaped ([#179](https://github.com/maxcollombin/pycartosym/issues/179)).
- CartoSym-CSS: a call with several arguments in a property value (`stroke: { width: min(a, b) }`, `stroke.width: abs(a)`) is converted to an operation instead of being cut at the comma or turned into text; a quoted string or a `//` comment containing `,` or `;` no longer splits a block ([#187](https://github.com/maxcollombin/pycartosym/issues/187)).

## [0.6.4] - 2026-11-09

### Fixed

- CartoSym-CSS: `a ? b : c ? d : e` is read right to left, as `a ? b : (c ? d : e)` ([#167](https://github.com/maxcollombin/pycartosym/issues/167)).
- CartoSym-CSS: a function call or `^` in `colorChannels` / `singleChannel` is kept as an operation instead of becoming a property named after the text ([#168](https://github.com/maxcollombin/pycartosym/issues/168)).
- CartoSym-CSS: data layer names in a selector are combined with OR, and with the other selectors with AND (`Roads Railways[level < 4]`); the writer emits that form back ([#169](https://github.com/maxcollombin/pycartosym/issues/169)).

## [0.6.3] - 2026-11-03

### Fixed

- CartoSym-CSS: a graphic's `transform: {orientation: ...}` is read on a label's `Text` (it failed with a validation error) and on a marker (the value stayed text) as an angle or a CQL2 expression, and is written back instead of being dropped.
- CartoSym-CSS: a text alignment given by expressions is written as `alignment: {expr, expr}` instead of a Python dict, and read back.
- SLD/SE: a label whose text is a `concatenate` of properties and text is written as the mixed content of `se:Label`.
- CartoSym-CSS: a boolean literal in a selector is written `true` / `false`, not `True` / `False`.
- CartoSym-CSS: a single quote inside a string is doubled when writing (`'it''s'`) in selectors and metadata, and metadata strings read `''` and `\'` as a quote instead of a space or a backslash.
- SLD/SE: a selector with `in` is written as an `ogc:Or` of `ogc:PropertyIsEqualTo` (Filter Encoding 1.1 has no `IN`).
- SLD/SE: an image given by `path` is written as a relative `xlink:href` (as in the Annex B example) instead of failing; `se:Format` is taken from `type` or the file extension, and a scheme-less `xlink:href` is read back as `path` ([#158](https://github.com/maxcollombin/pycartosym/issues/158)).
- SLD/SE: sizes keep their unit. `mm`, `cm`, `in` and `pt` are converted to pixels at 0.28 mm per pixel (the CartoSym default) and `uom` is written as `pixel`; `m` and `ft` are written with `uom` `metre` / `foot`; a symbolizer that mixes ground and pixel sizes, or an `em` / `pc` size, raises a clear error. A symbolizer's `uom` is read back ([#160](https://github.com/maxcollombin/pycartosym/issues/160)).
- SLD/SE: a conditional expression (`cond ? a : b`) in a symbolizer is written as one rule per branch, filtered by the condition and its negation (SE has no conditional in a parameter value); a condition used twice splits once, a chain gives one rule more than its conditions, and a condition on the scale becomes a scale range. More than 16 rules raises an error ([#159](https://github.com/maxcollombin/pycartosym/issues/159)).

## [0.6.2] - 2026-11-03

### Fixed

- CQL2: a double-quoted word compared with a system identifier (`dataLayer.type = "coverage"`) is read as a property reference, not an enumeration value or a string, and is written back with its double quotes.

## [0.6.1] - 2026-10-21

### Fixed

- CartoSym-CSS: a coverage's colour channels set one at a time (`colorChannels.r: B04 / 2500;`, as in the specification's Sentinel-2 example) are read as the `{alter, r, g, b}` colour object instead of being dropped, and written back one line per channel instead of a Python dict.
- CQL2: an array that is a function argument is written as an array (`A_EQUALS([1, 2, 3], [1, 2])`), not as quoted text, and a bracketed array is read as an array; CQL2-JSON → CQL2-Text → CQL2-JSON no longer turns it into a string.

## [0.6.0] - 2026-10-19

### Changed

- **Breaking** (Python API): `UnitType.PICAS` is now `UnitType.PERCENT`. `pc` is percent in CartoSym-CSS (an Image's `hotSpot`, `50 pc 50 pc`), never picas; the value `"pc"` is unchanged.

### Fixed

- CLI: a console that cannot encode a character of a message (`→` on a Windows cp1252 console) prints `?` instead of ending a successful conversion with exit code 1.
- `import pycartosym` no longer needs `lxml` (the `sld` extra): the MapLibre writer imported a helper from the SLD codec. CartoSym-CSS, CS-JSON, MapLibre and the `cql2` API work with the core dependencies; SLD/SE is registered only when `lxml` is installed.
- CartoSym-CSS: a pattern stroke (`pattern`, `patternGap`, `patternInitialGap`) is read and written back instead of being dropped; the gaps accept units (`20 px`) in CartoSym-CSS and CS-JSON, and the SLD writer takes them in pixels.
- CartoSym-CSS: inches are `inch` as the specification writes them (`2 inch` is `{"in": 2}` in CS-JSON, and is written back as `inch`); `2 in` was written but could not be read back.
- CartoSym-CSS: a graphic's `position` with units (`3 px 4 px`) is read, instead of dropping the whole marker.
- Dot pattern `distance`: the `{horizontal, vertical}` object and the `[h, v]` array are read, kept in CS-JSON and written back to CartoSym-CSS, instead of becoming text (CartoSym-CSS) or a validation error (CS-JSON).
- CQL2: an expression that is only a string literal (`'abc'`) is the string `"abc"`, not a property reference; a label's `Text { text: 'Oslo' }` is the text Oslo, not the value of a property named Oslo.
- CartoSym-CSS: a stroke's `cap`, `join`, `dashPattern` (tuple `5 5` or array `[2, 1]`), `casing` and `center` (or `centerLine`) are read, also in the `stroke.casing: {...}` form, instead of being dropped without a trace; an unreadable `dashPattern` logs a warning. The writer writes them back instead of raising `NotImplementedError`. A stroke `pattern` graphic still raises.
- CartoSym-CSS: a hexadecimal colour that is not 3, 6 or 8 digits (`#57510`) is a syntax error with its line and column, instead of passing through as an unreadable colour.
- CQL2: an identifier on the right of a comparison (`a = b`) is a property reference, not the text `b`; a double-quoted token (`"my col" = 1`) is an identifier, not a string. A bare word against a system identifier (`dataLayer.type = vector`) stays an enumeration value.

## [0.5.0] - 2026-10-16

### Changed

- **Breaking** (CS-JSON): CartoSym-CSS `.include 'x.cscss'` is written as `$include` (a string, or an array for several files) instead of merging the included rules and variables into the output, as the CartoSym 2.0 draft requires. The included files are still parsed, so `@name` in the including file references a variable they define. `Converter(inline_includes=True)` and `CartoSymParser(inline_includes=True)` keep the old merging; the CLI applies it automatically for SLD and MapLibre output, which have no include. The MapLibre writer raises `NotImplementedError` on `$include`, like the SLD writer.
- **Breaking** (CS-JSON): variables follow the CartoSym 2.0 draft. `$variables` is an object `{name: value}` (was a list of `{name, value}`), and every `@name` reference is written `{"$ref": "#/$variables/name"}`, in plain property values (`color: @c`) and inside expressions (`@w * 2 px` → `{"px": {"op": "*", "args": [{"$ref": ...}, 2]}}`). References are no longer replaced by the variable's value. The old list form is still read. A variable value may be an expression (`@a = 2 px`).
- SLD and MapLibre writers write a reference as its value. The SLD writer no longer refuses a style with `$variables`, but a width computed by an expression has no SLD form and raises `NotImplementedError`.
- Bundled schema: `variableRef` is accepted wherever `propertyRef` is, and the `{r, g, b}` colour object rejects other keys (a `{"property": …}` or `$ref` colour matched both branches of its `oneOf`).

### Fixed

- Expressions with units, as property values: `6 px` stays `{"px": 6}` inside `? :` and operations, and a unit shared by an arithmetic expression is written around it (`lanes * 2 px` ↔ `{"px": {"op": "*", ...}}`, the schema's `unitValue`). `stroke.width: lanes > 2 ? 6 px : 2 px` and any other operation are converted instead of kept as text. Mixed units in one operation are rejected. Written back to CartoSym-CSS as expressions (`? :`, `^`, parentheses), not Python reprs.
- CartoSym-CSS → CS-JSON: an operation used as a property value (`text: upperCase(name)`, `opacity: 2 ^ -1`) becomes CQL2-JSON instead of a property named `upperCase(name)` or a dropped value; an `opacity` that cannot be parsed logs a warning. `-1` is the number -1, not a unary operation.
- CQL2-JSON: array literals are JSON arrays (`a_overlaps(tags, ('water', 'river'))` was mangled into one string), `c ? a : b` is the schema's `{"op": "?:"}` and `^` is `{"op": "^"}` (was `**`). A `[selector]` is now parsed from its original text with the CQL2-Text grammar.
- CQL2: a single-quoted string used as a function argument, or on the left of `like`, stays a string literal instead of becoming a property reference (`contains(name, 'sl')` now selects the text `sl`, not the property `sl`).
- CartoSym-CSS → CS-JSON: a file with `.include` and its own variables no longer silently loses its own rules and variables. Included stylesheets are now parsed separately and merged (their variables and rules come before the file's own). Input left unparsed after a point where parsing cannot continue (such as a variable after a rule) is now a syntax error instead of being dropped.
- CS-JSON: `metadata.keywords` is also accepted as a comma-separated string (as CartoSym-CSS `.keywords 'a, b'` writes it), not only as an array.

## [0.4.1] - 2026-10-14

### Added

- CartoSym-CSS → CS-JSON: a comment on the lines just before a styling rule becomes the rule's `$comment`; comments before a rule's properties become its symbolizer's `$comment` (joined with newlines), and before a property inside a graphic element, that element's. A comment that follows code on the same line (`a: 1; // note`) is not attached to anything.

### Fixed

- CartoSym-CSS → CS-JSON: a file with `.include` and its own variables (or any input after a point where parsing cannot continue, such as a variable after a rule) no longer silently loses its own rules and variables. Included stylesheets are now parsed separately and merged (variables and rules before the file's own); input left unparsed is a syntax error.
- CS-JSON → CartoSym-CSS: `$comment` on the style, the metadata, a symbolizer and a marker element is written as a comment, not only a rule's (those four were silently dropped). A multi-line comment, or one containing `*/`, is written as `//` lines.

## [0.4.0] - 2026-10-14

### Changed

- **Breaking** (CS-JSON): a styling rule's name is now the single `name` key, as in the schema and Annex B (`name` ↔ `se:Name`). The non-standard `stylingRuleName` key is gone and is rejected on read. `name` only holds an explicit `.name 'x'` (CSCSS) or `se:Name`; it no longer repeats the layer id of a layer shorthand (`Roads[...]`), which lives in the `dataLayer.id` selector only. Old files that carried the layer id in `name` now round-trip it as `.name '…'`.
- SLD/SE: `se:Rule/se:Name` ↔ `name` (was `stylingRuleName`); `se:Title` is only the fallback `name` when there is no `se:Name`, and is written as a copy of `name`.
- MapLibre writer: a rule without `name` takes its layer id from its `dataLayer.id` selector.

## [0.3.9] - 2026-10-13

### Fixed

- CQL2 text fallback: `x NOT ILIKE 'a'` was read as `ILIKE` on a mangled identifier; it is now `NOT (x ILIKE 'a')`.
- CQL2 text fallback: `a = 1 AND|OR x BETWEEN 1 AND 2` was split on the `AND` that belongs to the `BETWEEN`.
- MapLibre codec: arithmetic on a system identifier other than `viz.sd` is no longer sampled as a scale denominator.
- MapLibre codec: a `dataLayer.id` comparison against another expression is no longer silently dropped from the filter (only `dataLayer.id = <literal>` is).
- MapLibre codec: `viz.sd <> N` now works with the operands in either order.
- MapLibre codec: a malformed value dict raises `NotImplementedError` instead of a raw pydantic `ValidationError`.
- Docstrings and comments that contradicted the code (model `extra` handling, SLD/MapLibre/CQL2 scope notes).

## [0.3.8] - 2026-10-07

### Added

- `Stroke.patternGap` and `Stroke.patternInitialGap` map to `se:Gap` and `se:InitialGap` of `se:GraphicStroke` (SE 1.1.0).
- `WELL_KNOWN_SHAPES` is part of the public API.

## [0.3.7] - 2026-10-06

### Added

- `viz.pass` maps to the order of `se:FeatureTypeStyle` elements in SLD/SE, on read and write.

## [0.3.6] - 2026-10-02

### Added

- `<>` (not equal) is accepted in CartoSym-CSS selectors; it was a syntax error before.

### Changed

- Not equal is now `<>` in CS-JSON and is written back as `<>` in CartoSym-CSS (it was `!=`). `!=` is still accepted on input and normalized to `<>`.
- CQL2 keywords are case-insensitive in CartoSym-CSS (`AND`, `OR`, `IN`, `IS NULL`, ...). Previously an upper-case keyword was silently mis-parsed as an identifier.

### Fixed

- Precedence of the unary `not` and `-` operators in CartoSym-CSS expressions: `not a = 1 and b = 2` was read as `not (a = 1 and b = 2)`; they now bind to their own operand.
- Exponent literals such as `2e3` are read as floats (they were split into `2` and an identifier `e3`).

## [0.3.5] - 2026-09-17

### Added

- SLD/SE: `se:Mark` with `wellKnownName` `triangle`, `star`, `cross` or `x` maps to a Part 2 `ClosedPath` shape.

### Fixed

- `pip install pycartosym[all]` no longer installs the development tooling.

## [0.3.4] - 2026-09-13

### Added

- SLD/SE (1.1.0): a single-character `Text` element inside a `Marker` maps to a font-glyph `se:Mark` (`ttf://` resource with `MarkIndex`).

## [0.3.3] - 2026-09-13

### Fixed

- SLD/SE: a color-map entry carrying a label raised a bare `ValueError` instead of `NotImplementedError` on `se:Categorize`.

## [0.3.2] - 2026-09-12

### Fixed

- `UnitPoint.x` and `.y` accept the `{unit: value}` shorthand (e.g. `ImageGraphic(hot_spot=[{"pc": 50}, {"pc": 50}])`).
- SLD/SE writer: `se:AnchorPoint` was silently not written for an `ImageGraphic` built through the typed API, because `hot_spot` is only reachable through its `hotSpot` alias.

## [0.3.1] - 2026-09-12

### Changed

- Documentation and package description now use the OGC name "Cartographic Symbology".

## [0.3.0] - 2026-09-12

### Added

- SLD/SE: `Fill.pattern` and `Stroke.pattern` map to `se:GraphicFill` and `se:GraphicStroke`, on read and write.

### Fixed

- `Font` accepts `color`, `opacity` and `outline`, as the CartoSym-JSON schema defines.

## [0.2.2] - 2026-09-12

### Fixed

- PyPI page: relative links in the README, which do not resolve on PyPI, point to the repository.

## [0.2.1] - 2026-09-12

### Fixed

- PyPI page: the description was the README of an earlier version.

## [0.2.0] - 2026-09-12

### Added

- First release on PyPI: CartoSym-CSS ↔ CS-JSON conversion, SLD/SE and MapLibre codecs, CQL2 and the `cartosym` CLI.

[Unreleased]: https://github.com/maxcollombin/pycartosym/compare/v0.10.0...HEAD
[0.10.0]: https://github.com/maxcollombin/pycartosym/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/maxcollombin/pycartosym/compare/v0.8.1...v0.9.0
[0.8.1]: https://github.com/maxcollombin/pycartosym/compare/v0.8.0...v0.8.1
[0.8.0]: https://github.com/maxcollombin/pycartosym/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/maxcollombin/pycartosym/compare/v0.6.7...v0.7.0
[0.6.7]: https://github.com/maxcollombin/pycartosym/compare/v0.6.6...v0.6.7
[0.6.6]: https://github.com/maxcollombin/pycartosym/compare/v0.6.5...v0.6.6
[0.6.5]: https://github.com/maxcollombin/pycartosym/compare/v0.6.4...v0.6.5
[0.6.4]: https://github.com/maxcollombin/pycartosym/compare/v0.6.3...v0.6.4
[0.6.3]: https://github.com/maxcollombin/pycartosym/compare/v0.6.2...v0.6.3
[0.6.2]: https://github.com/maxcollombin/pycartosym/compare/v0.6.1...v0.6.2
[0.6.1]: https://github.com/maxcollombin/pycartosym/compare/v0.6.0...v0.6.1
[0.6.0]: https://github.com/maxcollombin/pycartosym/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/maxcollombin/pycartosym/compare/v0.4.1...v0.5.0
[0.4.1]: https://github.com/maxcollombin/pycartosym/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/maxcollombin/pycartosym/compare/v0.3.9...v0.4.0
[0.3.9]: https://github.com/maxcollombin/pycartosym/compare/v0.3.8...v0.3.9
[0.3.8]: https://github.com/maxcollombin/pycartosym/compare/v0.3.7...v0.3.8
[0.3.7]: https://github.com/maxcollombin/pycartosym/compare/v0.3.6...v0.3.7
[0.3.6]: https://github.com/maxcollombin/pycartosym/compare/v0.3.5...v0.3.6
[0.3.5]: https://github.com/maxcollombin/pycartosym/compare/v0.3.4...v0.3.5
[0.3.4]: https://github.com/maxcollombin/pycartosym/compare/v0.3.3...v0.3.4
[0.3.3]: https://github.com/maxcollombin/pycartosym/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/maxcollombin/pycartosym/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/maxcollombin/pycartosym/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/maxcollombin/pycartosym/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/maxcollombin/pycartosym/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/maxcollombin/pycartosym/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/maxcollombin/pycartosym/releases/tag/v0.2.0
