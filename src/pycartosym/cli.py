"""Command-line interface for CartoSym Transcoder.

``cartosym convert`` (the default command, so ``cartosym IN -o OUT`` works)
and ``cartosym validate``; ``parse`` is a deprecated alias of ``validate``.
"""

from __future__ import annotations

import argparse
import copy
import json
import logging
import os
import sys
import tempfile
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import NoReturn

from jsonschema import ValidationError
from jsonschema import validate as jsonschema_validate

from . import __version__
from .cli_style import (
    ExitCode,
    error,
    format_syntax_errors,
    hint,
    set_quiet,
    success,
    warn,
)
from .converter import Converter
from .exceptions import CartoSymSyntaxError
from .parser import CartoSymParser
from .validation import (
    MIN_NODE_VERSION,
    ValidatorUnavailable,
    maplibre_errors,
    maplibre_validator_available,
    sld_errors,
)

# When no target is given and the output is stdout, convert to the "other"
# text encoding.
_DEFAULT_TARGET = {"cscss": "csjson", "csjson": "cscss"}

_COMMANDS = ("convert", "validate", "parse")

# Options valid before the command name, and those of them that take a value:
# needed to find where the command name is (or would be) in argv.
_GLOBAL_FLAGS = frozenset({"-q", "--quiet", "--log-level"})
_GLOBAL_VALUE_FLAGS = frozenset({"--log-level"})

_LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

_SLD_FORMATS = ["sld", "sld:1.0.0", "sld:1.1.0", "sld:geoserver"]
_ALL_FORMATS = ["cscss", "csjson", *_SLD_FORMATS, "maplibre"]

# File extension written for each target format (batch conversion into a folder).
_EXTENSIONS = {
    "cscss": ".cscss",
    "csjson": ".cs.json",
    "maplibre": ".maplibre.json",
    **dict.fromkeys(_SLD_FORMATS, ".sld"),
}
# Suffixes removed from an input name to build the output name.
_KNOWN_SUFFIXES = (".cs.json", ".maplibre.json", ".cscss", ".sld", ".se", ".json")

# Schema version that `--validate` checks for each SLD target format.
_SLD_SCHEMA_VERSIONS = {
    "sld": "1.1.0",
    "sld:1.1.0": "1.1.0",
    "sld:1.0.0": "1.0.0",
    "sld:geoserver": "1.0.0",
}

_FORMAT_NAMES = {
    "cscss": "CartoSym-CSS",
    "csjson": "CartoSym-JSON",
    "maplibre": "MapLibre",
    **{f: f"SLD {v}" for f, v in _SLD_SCHEMA_VERSIONS.items()},
}

_STDIO = Path("-")


class _ArgumentParser(argparse.ArgumentParser):
    """Report a usage error with :attr:`ExitCode.USAGE`.

    argparse exits with status 2, which this CLI uses for a missing file.
    """

    def error(self, message: str) -> NoReturn:
        self.print_usage(sys.stderr)
        self.exit(ExitCode.USAGE, f"{self.prog}: error: {message}\n")


def _with_default_command(argv: list[str]) -> list[str]:
    """Insert ``convert`` where the command name is missing.

    ``cartosym IN -o OUT`` is ``cartosym convert IN -o OUT``. Global options
    (``-q``, ``--log-level X``) may come before the command name.
    """
    i = 0
    while i < len(argv):
        token = argv[i]
        name = token.split("=", 1)[0]
        if name in _GLOBAL_FLAGS:
            i += 2 if token in _GLOBAL_VALUE_FLAGS else 1
            continue
        if token in _COMMANDS or token in ("-h", "--help", "--version"):
            return argv
        return [*argv[:i], "convert", *argv[i:]]
    return argv


def _tolerate_console_encoding() -> None:
    """Never fail on a character the console cannot encode (``→`` on cp1252).

    A message that cannot be written must not turn a successful conversion
    into a non-zero exit: unencodable characters print as ``?`` instead.
    """
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(errors="replace")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI.

    Args:
        argv: The arguments, without the program name; ``sys.argv[1:]`` if
            omitted.

    Returns:
        The process exit status (:class:`ExitCode`).
    """
    _tolerate_console_encoding()
    tokens = list(sys.argv[1:] if argv is None else argv)
    parser = _create_parser()
    if not tokens:
        parser.print_help()
        return ExitCode.USAGE
    args = parser.parse_args(_with_default_command(tokens))
    set_quiet(args.quiet)
    # The CLI owns the process's logging: library modules call basicConfig
    # at INFO, which is noise here. force=True so this wins regardless of
    # import order. Default WARNING; --quiet pins it there.
    log_level = "WARNING" if args.quiet else (args.log_level or "WARNING")
    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(levelname)s: %(message)s",
        force=True,
    )
    try:
        return int(args.func(args))
    except FileNotFoundError as e:
        error(f"file not found: {e.filename or e}")
        return ExitCode.NOT_FOUND
    except Exception as e:  # noqa: BLE001 - top-level guard, reported to the user
        error(str(e))
        return ExitCode.USAGE


def _global_options(*, suppress: bool) -> _ArgumentParser:
    """Options accepted both before and after the command name.

    The copy given to the commands uses ``SUPPRESS`` defaults so that a value
    given before the command name is not reset by the command's parser.
    """
    options = _ArgumentParser(add_help=False)
    options.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        default=argparse.SUPPRESS if suppress else False,
        help="Suppress progress output; only warnings and errors are shown",
    )
    options.add_argument(
        "--log-level",
        type=str.upper,
        choices=_LOG_LEVELS,
        default=argparse.SUPPRESS if suppress else None,
        help="Set the logging level, in any case (default: WARNING; "
        "--quiet sets WARNING)",
    )
    return options


def _add_convert_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "inputs",
        nargs="+",
        type=Path,
        metavar="INPUT",
        help="File(s) to convert (.cscss, .cs.json, .sld, .maplibre.json; a "
        ".json or .xml file is recognised from its content), or - for stdin",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="OUTPUT",
        help="Output file, or folder (existing, or ending with /) for several "
        "inputs; stdout if omitted or -",
    )
    parser.add_argument(
        "-f",
        "--from",
        "--from-format",
        dest="from_format",
        choices=_ALL_FORMATS,
        help="Source format (default: from the file extension or content; a "
        "plain '.sld' auto-detects SLD 1.0.0 vs 1.1.0)",
    )
    parser.add_argument(
        "-t",
        "--to",
        "--to-format",
        dest="to_format",
        choices=_ALL_FORMATS,
        help="Target format (default: from the output extension; to stdout, "
        "the other text encoding: .cscss <-> .cs.json). 'sld' writes "
        "1.1.0/SE, 'sld:1.0.0' pure OGC SLD 1.0.0, 'sld:geoserver' SLD 1.0.0 "
        "with GeoServer <VendorOption>s",
    )
    parser.add_argument(
        "--print",
        action="store_true",
        help="Also print the result to stdout when writing a file",
    )
    parser.add_argument(
        "--force", action="store_true", help="Overwrite an existing output file"
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Check an SLD/SE or MapLibre input before converting it, and the "
        "output: CartoSym-JSON against its schema, CartoSym-CSS by reading it "
        "back, SLD/SE against the OGC schemas, MapLibre with the specification's "
        "validator (needs Node.js)",
    )
    parser.add_argument(
        "--domain",
        action="append",
        default=[],
        metavar="NAME=V1,V2,...",
        type=_parse_domain,
        help="The values a property can take, for a rendering pass that depends "
        "on it ([viz.pass = 2 * level + 1] needs 'level'); repeat for each "
        "property",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with status 6 when the conversion reports a warning (a value "
        "dropped or not converted); the output is still written",
    )
    parser.set_defaults(func=convert_command)


def _parse_domain(text: str) -> tuple[str, list[bool | int | float | str]]:
    """Read ``name=v1,v2``: the values are numbers, true/false or text."""
    name, separator, values = text.partition("=")
    if not name or not separator or not values:
        raise argparse.ArgumentTypeError(f"expected NAME=V1,V2,... not '{text}'")
    parsed: list[bool | int | float | str] = []
    for value in values.split(","):
        if value in ("true", "false"):
            parsed.append(value == "true")
            continue
        for kind in (int, float):
            try:
                parsed.append(kind(value))
                break
            except ValueError:
                continue
        else:
            parsed.append(value)
    return name, parsed


def _create_parser() -> argparse.ArgumentParser:
    parser = _ArgumentParser(
        prog="cartosym",
        description="CartoSym transcoder: convert between CartoSym-CSS (.cscss), "
        "CartoSym-JSON (.cs.json), SLD/SE and MapLibre",
        parents=[_global_options(suppress=False)],
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "'convert' is the default command:\n"
            "  cartosym style.cscss -o style.cs.json\n"
            "  cartosym style.cs.json            (prints CartoSym-CSS)\n"
            "  cartosym style.cscss -t sld -o style.sld\n"
            "  cartosym *.cscss -t csjson -o out/\n"
            "  cat style.cscss | cartosym - -t maplibre\n"
            "  cartosym validate style.cscss other.cs.json\n"
        ),
    )
    parser.add_argument(
        "--version", action="version", version=f"pycartosym {__version__}"
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    common = [_global_options(suppress=True)]

    convert = commands.add_parser(
        "convert",
        help="Convert between formats (default command)",
        description="Convert styles between formats.",
        parents=common,
    )
    _add_convert_arguments(convert)

    description = (
        "Check CartoSym-CSS files against the grammar, CartoSym-JSON files "
        "against their schema, SLD/SE files against the OGC schemas and "
        "MapLibre styles with the specification's validator (needs Node.js)."
    )
    validate_parsers = [
        commands.add_parser(
            "validate",
            help="Check .cscss, .cs.json, .sld or .maplibre.json files",
            description=description,
            parents=common,
        ),
        # Deprecated alias of `validate`; without `help` it is not listed.
        commands.add_parser("parse", description=description, parents=common),
    ]
    for validate in validate_parsers:
        validate.add_argument(
            "inputs", nargs="+", type=Path, metavar="INPUT", help="File(s) to check"
        )
        validate.add_argument(
            "--json",
            action="store_true",
            help="Print one machine-readable JSON object per file",
        )
        validate.set_defaults(func=validate_command)
    return parser


def create_argument_parser() -> argparse.ArgumentParser:
    """Return a parser of the ``convert`` arguments alone (for tests and tools)."""
    parser = _ArgumentParser(
        prog="cartosym convert", parents=[_global_options(suppress=False)]
    )
    _add_convert_arguments(parser)
    return parser


def _report_syntax_errors(
    path: Path, errors: list[tuple[int, int, str]], source: str | None = None
) -> None:
    error(f"{path}: {len(errors)} syntax error(s)")
    if source is None:
        source = path.read_text(encoding="utf-8")
    sys.stderr.write(
        format_syntax_errors(errors, source.splitlines(), str(path)) + "\n"
    )


def _validate_csjson_instance(path: Path) -> str | None:
    """Return an error message if the CS-JSON file at *path* is invalid, else None."""
    return _csjson_text_problem(path.read_text(encoding="utf-8"))


def _csjson_text_problem(text: str) -> str | None:
    """Return an error message if *text* is not valid CS-JSON, else None."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        return f"not valid JSON: {e}"
    schema_path = Path(__file__).parent / "schemas" / "CartoSym-JSON.schema.json"
    with open(schema_path, encoding="utf-8") as sf:
        schema = json.load(sf)
    try:
        jsonschema_validate(instance=data, schema=schema)
    except ValidationError as e:
        return f"does not match the CartoSym-JSON schema: {e.message}"
    return None


def detect_format(path: Path) -> str | None:
    """Detect the format of a file from its extension."""
    name = path.name.lower()
    if name.endswith(".cscss"):
        return "cscss"
    if name.endswith(".cs.json"):
        return "csjson"
    if name.endswith(".sld") or name.endswith(".se"):
        return "sld"
    if name.endswith(".maplibre.json"):
        return "maplibre"
    return None


def sniff_format(text: str) -> str | None:
    """Detect the format of a style from its content.

    A JSON object with ``"version": 8`` and ``layers`` is MapLibre, one with
    ``stylingRules`` or ``metadata`` CartoSym-JSON; an XML document with an
    SLD or SE root is SLD; anything else that is not JSON or XML is taken as
    CartoSym-CSS.
    """
    head = text.lstrip("﻿ \t\r\n")
    if head.startswith("{"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return None
        if not isinstance(data, dict):
            return None
        if data.get("version") == 8 and "layers" in data:
            return "maplibre"
        if "stylingRules" in data or "metadata" in data:
            return "csjson"
        return None
    if head.startswith("<"):
        start = head[:4096]
        if any(tag in start for tag in ("StyledLayerDescriptor", "FeatureTypeStyle")):
            return "sld"
        return None
    return "cscss" if head else None


def _input_format(path: Path, text: str | None) -> str | None:
    """Return the format of *path* from its extension, else from *text*."""
    by_name = None if path == _STDIO else detect_format(path)
    if by_name is not None or text is None:
        return by_name
    return sniff_format(text)


@contextmanager
def _stdin_file(text: str, fmt: str) -> Iterator[Path]:
    """Yield a temporary file holding *text*, read from stdin.

    The conversion reads from a path (CartoSym-CSS includes are resolved
    relative to it, so an included file is looked up from a temporary folder).
    """
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / f"stdin{_EXTENSIONS.get(fmt, '.txt')}"
        copy.write_text(text, encoding="utf-8")
        yield copy


def _output_problem(text: str, to_format: str) -> str | None:
    """Return an error message if the converted *text* is invalid, else None.

    Raises:
        ValidatorUnavailable: if the validator of *to_format* cannot run.
    """
    if to_format == "csjson":
        return _csjson_text_problem(text)
    if to_format == "cscss":
        try:
            CartoSymParser().parse_string(text)
        except CartoSymSyntaxError as e:
            first = (e.error_tuples or [(0, 0, str(e))])[0]
            return f"not valid CartoSym-CSS: line {first[0]}: {first[2]}"
        return None
    errors = (
        maplibre_errors(text)
        if to_format == "maplibre"
        else sld_errors(
            text,
            _SLD_SCHEMA_VERSIONS[to_format],
            geoserver=to_format == "sld:geoserver",
        )
    )
    if not errors:
        return None
    more = f" (and {len(errors) - 1} more)" if len(errors) > 1 else ""
    return f"not valid {_FORMAT_NAMES[to_format]}: {errors[0]}{more}"


def _input_problems(source: Path, from_format: str) -> list[str]:
    """Return the schema errors of an SLD/SE or MapLibre input file."""
    text = source.read_text(encoding="utf-8")
    if from_format == "maplibre":
        return maplibre_errors(text)
    # A plain "sld" input may be 1.0.0 or 1.1.0: the document says which.
    version = None if from_format == "sld" else _SLD_SCHEMA_VERSIONS[from_format]
    # sld:geoserver accepts GeoServer's extensions, sld:1.0.0 / sld:1.1.0 do
    # not; a plain "sld" accepts them when the document has any.
    geoserver = {"sld:geoserver": True, "sld": None}.get(from_format, False)
    return sld_errors(text, version, geoserver=geoserver)


def _write_output(output: Path, text: str) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")


def _output_name(input_path: Path, to_format: str) -> str:
    """Return the file name of *input_path* converted to *to_format*."""
    name = "stdin" if input_path == _STDIO else input_path.name
    for suffix in _KNOWN_SUFFIXES:
        if name.lower().endswith(suffix):
            name = name[: -len(suffix)]
            break
    return name + _EXTENSIONS[to_format]


def _is_folder(output: str | None) -> bool:
    """Whether the ``-o`` value names a folder: an existing one, or ending with /."""
    return output is not None and (
        output.endswith(("/", os.sep)) or Path(output).is_dir()
    )


def convert_command(args: argparse.Namespace) -> int:
    """Handle ``convert``: one input to a file or stdout, or several into a folder.

    Returns the highest exit status of the inputs.
    """
    inputs: list[Path] = args.inputs
    raw_output: str | None = None if args.output in (None, "-") else str(args.output)
    if inputs.count(_STDIO) > 1:
        error("stdin (-) can be read only once")
        return ExitCode.USAGE
    if len(inputs) > 1 or _is_folder(raw_output):
        if raw_output is None or not _is_folder(raw_output):
            error("several inputs need -o FOLDER")
            return ExitCode.USAGE
        if args.to_format is None:
            error("converting into a folder needs -t/--to")
            return ExitCode.USAGE
        folder = Path(raw_output)
        return max(
            _convert_one(args, path, folder / _output_name(path, args.to_format))
            for path in inputs
        )
    return _convert_one(
        args, inputs[0], None if raw_output is None else Path(raw_output)
    )


def _convert_one(
    args: argparse.Namespace, input_path: Path, output: Path | None
) -> int:
    """Convert *input_path* to *output* (stdout if None)."""
    if input_path == _STDIO:
        text: str | None = sys.stdin.read()
    elif not input_path.exists():
        error(f"file not found: {input_path}")
        return ExitCode.NOT_FOUND
    else:
        text = None
    if args.from_format is None and detect_format(input_path) is None and text is None:
        text = input_path.read_text(encoding="utf-8")
    from_format = args.from_format or _input_format(input_path, text)
    to_format = args.to_format or (detect_format(output) if output else None)
    if from_format and not to_format and output is None:
        to_format = _DEFAULT_TARGET.get(from_format)
    if not from_format or not to_format:
        error(f"{input_path}: could not determine the conversion")
        hint(
            f"from={from_format or '?'} to={to_format or '?'} — "
            "pass -f/--from and -t/--to, or use recognised extensions"
        )
        return ExitCode.UNSUPPORTED
    if (
        args.validate
        and "maplibre" in (from_format, to_format)
        and not maplibre_validator_available()
    ):
        error("--validate for MapLibre needs Node.js, not found or too old")
        hint(
            f"install Node.js {'.'.join(map(str, MIN_NODE_VERSION))} or later "
            "(https://nodejs.org); nothing else is needed"
        )
        return ExitCode.USAGE
    if output is not None and output.exists() and not args.force:
        error(f"{output} exists (use --force to overwrite)")
        return ExitCode.USAGE

    if input_path != _STDIO:
        return _convert_file(
            args, input_path, input_path, output, from_format, to_format
        )
    with _stdin_file(text or "", from_format) as source:
        return _convert_file(args, input_path, source, output, from_format, to_format)


def _convert_file(
    args: argparse.Namespace,
    input_path: Path,
    source: Path,
    output: Path | None,
    from_format: str,
    to_format: str,
) -> int:
    """Convert the readable file *source* (named *input_path* in messages)."""
    # CSCSS syntax is validated by the real parse inside _run_conversion
    # itself (caught below) rather than a separate throwaway parse here.
    # SLD and MapLibre have no include: merge the included files for them.
    converter = Converter(inline_includes=to_format not in ("csjson", "cscss"))
    if from_format == "csjson":
        problem = _validate_csjson_instance(source)
        if problem is not None:
            error(f"{input_path}: {problem}")
            return ExitCode.INPUT_INVALID
    elif args.validate and from_format in ("maplibre", *_SLD_SCHEMA_VERSIONS):
        # Check the input before converting it, so that a conversion error is
        # not mistaken for a defect of the converter.
        try:
            problems = _input_problems(source, from_format)
        except ValidatorUnavailable as e:
            error(f"--validate: {e}")
            return ExitCode.USAGE
        if problems:
            error(f"{input_path}: {len(problems)} schema error(s) in the input")
            for message in problems:
                hint(message)
            return ExitCode.INPUT_INVALID

    warnings = _WarningCounter()
    if args.strict:
        logging.getLogger().addHandler(warnings)
    try:
        output_str = _run_conversion(
            converter, source, from_format, to_format, dict(args.domain)
        )
    except CartoSymSyntaxError as e:
        _report_syntax_errors(
            input_path, e.error_tuples or [], source.read_text(encoding="utf-8")
        )
        return ExitCode.INPUT_INVALID
    except NotImplementedError as e:
        error(f"{input_path}: {from_format} → {to_format}: {e}")
        return ExitCode.TRANSCODE_GAP
    except _UnsupportedConversion:
        error(f"conversion from {from_format} to {to_format} is not supported yet")
        return ExitCode.UNSUPPORTED
    except FileNotFoundError as e:
        error(f"file not found: {e.filename or e}")
        return ExitCode.NOT_FOUND
    except Exception as e:  # noqa: BLE001 - reported to the user
        error(f"{input_path}: conversion failed: {e}")
        return ExitCode.INPUT_INVALID
    finally:
        logging.getLogger().removeHandler(warnings)

    if output is None or args.print:
        sys.stdout.write(output_str if output_str.endswith("\n") else output_str + "\n")
    if output is not None:
        _write_output(output, output_str)
    if args.validate:
        try:
            problem = _output_problem(output_str, to_format)
        except ValidatorUnavailable as e:
            error(f"--validate: {e}")
            return ExitCode.USAGE
        if problem is not None:
            error(f"output {output or '(stdout)'}: {problem}")
            return ExitCode.INPUT_INVALID
    if output is not None:
        success(f"{input_path} → {output}")
    if args.strict and warnings.count:
        error(f"--strict: the conversion reported {warnings.count} warning(s)")
        return ExitCode.WARNINGS
    return ExitCode.OK


class _WarningCounter(logging.Handler):
    """Count the warnings logged during a conversion, for ``--strict``."""

    def __init__(self) -> None:
        super().__init__(level=logging.WARNING)
        self.count = 0

    def emit(self, record: logging.LogRecord) -> None:
        self.count += 1


class _UnsupportedConversion(Exception):
    """No codec path exists for the requested (from, to) formats."""


def _run_conversion(
    converter: Converter,
    source: Path,
    from_format: str,
    to_format: str,
    domains: dict[str, list[bool | int | float | str]] | None = None,
) -> str:
    """Run the conversion and return the serialised output as a string."""
    if from_format == "cscss" and to_format == "csjson":
        result = converter.cscss_to_csjson(source)
        return json.dumps(result, indent=2, ensure_ascii=False)
    if from_format == "csjson" and to_format == "cscss":
        return converter.csjson_to_cscss(source)
    if from_format == "csjson" and to_format == "csjson":
        style = converter.csjson_to_style(source)
        return json.dumps(style.to_dict(), indent=2, ensure_ascii=False)

    from .codecs import get_codec

    src_codec = get_codec(from_format)
    dst_codec = get_codec(to_format)
    if not (src_codec and dst_codec and src_codec.reader and dst_codec.writer):
        raise _UnsupportedConversion
    if from_format == "cscss":  # honour the converter's include handling
        style = converter.parser.parse_file_to_pydantic(source)
    else:
        style = src_codec.read(source)
    writer = copy.copy(dst_codec.writer)
    writer.property_domains = domains or None
    result = writer.write(style)
    if isinstance(result, dict):
        return json.dumps(result, indent=2, ensure_ascii=False)
    return str(result)


def _print_json(data: dict) -> None:
    sys.stdout.write(json.dumps(data) + "\n")


def validate_command(args: argparse.Namespace) -> int:
    """Handle ``validate``: check each input; return the highest exit status."""
    if args.command == "parse":
        warn("'cartosym parse' is deprecated, use 'cartosym validate'")
    return max(_validate_one(path, args.json) for path in args.inputs)


def _validate_one(input_path: Path, as_json: bool) -> int:
    path_str = str(input_path)
    if not input_path.exists():
        if as_json:
            _print_json({"valid": False, "file": path_str, "error": "file not found"})
        else:
            error(f"file not found: {input_path}")
        return ExitCode.NOT_FOUND

    fmt = detect_format(input_path)
    if fmt is None and input_path.suffix.lower() in (".json", ".xml"):
        fmt = sniff_format(input_path.read_text(encoding="utf-8"))
    if fmt == "cscss":
        try:
            stylesheet = CartoSymParser().parse_file(input_path)
        except CartoSymSyntaxError as e:
            errors = e.error_tuples or []
            if as_json:
                _print_json(
                    {
                        "valid": False,
                        "file": path_str,
                        "format": "cscss",
                        "errors": [
                            {"line": line, "column": col + 1, "message": msg}
                            for line, col, msg in errors
                        ],
                    }
                )
            else:
                _report_syntax_errors(input_path, errors)
            return ExitCode.INPUT_INVALID
        n_rules = len(stylesheet.styling_rules.rules) if stylesheet.styling_rules else 0
        n_meta = len(stylesheet.metadata)
        if as_json:
            _print_json(
                {
                    "valid": True,
                    "file": path_str,
                    "format": "cscss",
                    "metadata": n_meta,
                    "stylingRules": n_rules,
                }
            )
        else:
            success(
                f"valid CSCSS: {input_path} "
                f"({n_meta} metadata entr{'y' if n_meta == 1 else 'ies'}, "
                f"{n_rules} styling rule{'' if n_rules == 1 else 's'})"
            )
        return ExitCode.OK
    if fmt == "csjson":
        problem = _validate_csjson_instance(input_path)
        if problem is not None:
            if as_json:
                _print_json(
                    {
                        "valid": False,
                        "file": path_str,
                        "format": "csjson",
                        "errors": [{"message": problem}],
                    }
                )
            else:
                error(f"{input_path}: {problem}")
            return ExitCode.INPUT_INVALID
        if as_json:
            _print_json({"valid": True, "file": path_str, "format": "csjson"})
        else:
            success(f"valid CartoSym-JSON: {input_path}")
        return ExitCode.OK

    if fmt in ("sld", "maplibre"):
        text = input_path.read_text(encoding="utf-8")
        try:
            problems = sld_errors(text) if fmt == "sld" else maplibre_errors(text)
        except ValidatorUnavailable as e:
            if as_json:
                _print_json({"valid": None, "file": path_str, "error": str(e)})
            else:
                error(f"{input_path}: {e}")
            return ExitCode.USAGE
        name = "SLD/SE" if fmt == "sld" else "MapLibre"
        if as_json:
            result: dict = {"valid": not problems, "file": path_str, "format": fmt}
            if problems:
                result["errors"] = [{"message": m} for m in problems]
            _print_json(result)
        elif problems:
            error(f"{input_path}: {len(problems)} {name} schema error(s)")
            for message in problems:
                hint(message)
        else:
            success(f"valid {name}: {input_path}")
        return ExitCode.INPUT_INVALID if problems else ExitCode.OK

    if as_json:
        _print_json(
            {
                "valid": False,
                "file": path_str,
                "error": "unrecognised extension for validation",
            }
        )
    else:
        error(f"unrecognised extension for validation: {input_path}")
        hint("expected a .cscss, .cs.json, .sld or .maplibre.json file")
    return ExitCode.USAGE


if __name__ == "__main__":
    sys.exit(main())
