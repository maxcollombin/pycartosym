# Vendored OGC SLD 1.1.0 / SE 1.1.0 XML Schemas

This directory holds a **local, self-contained copy** of the OGC schema graph
needed to XML-Schema-validate SLD *style documents* produced (and consumed) by
`pycartosym.codecs.sld` (SE 1.1.0 dialect). Shipped with the package:
`pycartosym.validation.sld_errors` validates with it (`cartosym validate`,
`--validate`), and so do the SLD tests.

## Provenance

- Source: <http://schemas.opengis.net/> (the canonical OGC schema repository)
- Retrieved: 2026-08-27
- Entry point: `sld/1.1.0/StyledLayerDescriptor.xsd` (SLD 1.1.0), which pulls in
  transitively: SE 1.1.0 (`se/1.1.0/`), Filter Encoding 1.1.0 (`filter/1.1.0/`),
  GML 3.1.1 base (`gml/3.1.1/base/`, `gml/3.1.1/smil/`), and the two W3C
  schemas `xlink.xsd` / `xml.xsd`.
- Fetched with `xmlschema.download_schemas(...)`, which mirrors every remote
  `schemaLocation` under `http/<host>/<path>`; the locations are then made
  relative (below), so the graph loads from this directory alone.

## Local modifications

- **`schemaLocation`s**: every `http://` location is rewritten to the relative
  path of its copy under `http/`, so that libxml2 (`lxml`) loads the graph
  without network access or a catalog.

Exactly one file is patched, and two groups of files are removed:

- **`sldAll.xsd`** — reduced to an empty schema for the `sld` namespace.
  Upstream, `StyledLayerDescriptor.xsd` does `<xsd:include schemaLocation="sldAll.xsd"/>`,
  and `sldAll.xsd` in turn includes `DescribeLayer.xsd`, `GetMap.xsd` and
  `sld_capabilities.xsd` — the WMS *operation* request/response schemas. Those
  drag in the entire WMS 1.3.0 / WFS 1.1.0 / OWS 1.0.0 schema graph, none of
  which is relevant to validating an SLD *style document*
  (`StyledLayerDescriptor` / `NamedLayer` / `UserStyle` / `FeatureTypeStyle` /
  `CoverageStyle` / `Rule` / symbolizers — all declared directly in
  `StyledLayerDescriptor.xsd` or the SE schemas).
- Removed as now-unreferenced: `DescribeLayer.xsd`, `GetMap.xsd`,
  `sld_capabilities.xsd`, and the `http/schemas.opengis.net/{ows,wfs,wms}/`
  subtrees.

## GML 3.1.1 note

GML 3.1.1 is not strictly XSD-1.0-valid (a well-known defect: e.g.
`AbstractReferenceSystemBaseType` in `referenceSystems.xsd` is an illegal
`<xsd:restriction>`). libxml2 (`lxml` 4.9 to 6.2, libxml2 2.9 to 2.14, checked)
builds the graph regardless once the `schemaLocation`s are local. SLD style
documents use no GML content: the GML subgraph is only pulled in to satisfy
the imports.

## Licence

OGC schemas are published by the Open Geospatial Consortium under terms that
permit redistribution (see the `<copyright>` annotation inside each `.xsd` and
<https://www.ogc.org/legal/>). The two W3C schemas are under the W3C Software
and Document licence.
