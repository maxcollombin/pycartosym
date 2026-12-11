"""Abstract base class for format codecs.

Each codec provides a reader (format → Style) and a writer (Style → format).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from ..models.styles import Style


class CodecReader(ABC):
    """Abstract reader: converts a specific format into a Style model."""

    @abstractmethod
    def read(self, source: str | Path) -> Style:
        """Read *source* (file path or string content) and return a Style model.

        Parameters
        ----------
        source : str | Path
            Either a filesystem path to the input file, or the raw string
            content in the source format.

        Returns:
        -------
        Style
            Validated Pydantic Style model.
        """
        ...


class CodecWriter(ABC):
    """Abstract writer: converts a Style model into a specific format.

    Attributes:
    ----------
    property_domains : Mapping[str, Sequence[Any]] | None
        The values that properties can take, by name. A writer that has to draw
        a rendering pass that depends on a property (``viz.pass = 2 * level +
        1``) needs them to know the passes.
    """

    property_domains: Mapping[str, Sequence[Any]] | None = None

    @abstractmethod
    def write(self, style: Style) -> Any:
        """Serialise *style* into the target format.

        Parameters
        ----------
        style : Style
            Pydantic Style model to serialise.

        Returns:
        -------
        str | dict
            The serialised output (string for text formats, dict for JSON).
        """
        ...


class Codec:
    """Container that pairs a reader and a writer for a given format.

    Attributes:
    ----------
    format_name : str
        Human-readable name of the format (e.g. ``"CartoSym-CSS"``).
    extensions : list[str]
        File extensions handled by this codec, **with leading dot**
        (e.g. ``[".cscss"]``).
    reader : CodecReader | None
        Reader instance, or *None* if the format is write-only.
    writer : CodecWriter | None
        Writer instance, or *None* if the format is read-only.
    """

    def __init__(
        self,
        format_name: str,
        extensions: list[str],
        reader: CodecReader | None = None,
        writer: CodecWriter | None = None,
    ):
        """Store the codec's format name, extensions and reader/writer pair."""
        self.format_name = format_name
        self.extensions = extensions
        self.reader = reader
        self.writer = writer

    def read(self, source: str | Path) -> Style:
        """Delegate to the reader."""
        if self.reader is None:
            raise NotImplementedError(
                f"Reading is not supported for format '{self.format_name}'"
            )
        return self.reader.read(source)

    def write(self, style: Style) -> Any:
        """Delegate to the writer."""
        if self.writer is None:
            raise NotImplementedError(
                f"Writing is not supported for format '{self.format_name}'"
            )
        return self.writer.write(style)

    def __repr__(self) -> str:
        """Return a short ``<Codec name [R][W]>`` representation."""
        r = "R" if self.reader else "-"
        w = "W" if self.writer else "-"
        return f"<Codec '{self.format_name}' [{r}{w}] {self.extensions}>"
