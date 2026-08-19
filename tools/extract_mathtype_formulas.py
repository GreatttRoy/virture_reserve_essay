#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract editable TeX from legacy MathType OLE equations in a DOCX.

This tool reads the ``Equation Native`` MTEF stream embedded in every
``Equation.DSMT4`` OLE object and passes it to the locally installed
MathType 7 SDK translator.  It does not rasterize or OCR formulas.

Usage:
    python tools/extract_mathtype_formulas.py source.docx refs/mathtype_formulas.json

Requirements:
    * Windows with MathType 7 installed (the normal Word integration
      installation includes ``MT6.dll`` and the TeX translators).
    * Python standard library only.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import platform
import posixpath
import re
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable
from zipfile import ZipFile

import xml.etree.ElementTree as ET


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "o": "urn:schemas-microsoft-com:office:office",
}
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
W_P = f"{{{NS['w']}}}p"
W_T = f"{{{NS['w']}}}t"
W_PSTYLE = f"{{{NS['w']}}}pStyle"
W_JC = f"{{{NS['w']}}}jc"
W_VAL = f"{{{NS['w']}}}val"
O_OLE = f"{{{NS['o']}}}OLEObject"
R_ID = f"{{{NS['r']}}}id"


class CompoundFileError(RuntimeError):
    """Raised for a malformed OLE Compound File Binary Format stream."""


class CompoundFile:
    """Small read-only CFB reader sufficient for MathType OLE objects."""

    FREESECT = 0xFFFFFFFF
    ENDOFCHAIN = 0xFFFFFFFE
    FATSECT = 0xFFFFFFFD
    DIFSECT = 0xFFFFFFFC

    def __init__(self, data: bytes) -> None:
        if data[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
            raise CompoundFileError("not an OLE Compound File")
        if len(data) < 512:
            raise CompoundFileError("truncated OLE Compound File")
        self.data = data
        self.sector_size = 1 << struct.unpack_from("<H", data, 30)[0]
        self.mini_sector_size = 1 << struct.unpack_from("<H", data, 32)[0]
        self.num_fat_sectors = struct.unpack_from("<I", data, 44)[0]
        self.first_directory_sector = struct.unpack_from("<I", data, 48)[0]
        self.mini_stream_cutoff = struct.unpack_from("<I", data, 56)[0]
        self.first_mini_fat_sector, self.num_mini_fat_sectors = struct.unpack_from(
            "<II", data, 60
        )
        self.first_difat_sector, self.num_difat_sectors = struct.unpack_from(
            "<II", data, 68
        )

        self.fat_sector_ids = self._read_difat()
        if len(self.fat_sector_ids) < self.num_fat_sectors:
            raise CompoundFileError("OLE DIFAT is shorter than declared")
        self.fat_sector_ids = self.fat_sector_ids[: self.num_fat_sectors]
        self.fat = self._read_fat()
        self.directory = self._read_directory()
        self.root = next((entry for entry in self.directory if entry["type"] == 5), None)
        if self.root is None:
            raise CompoundFileError("OLE root storage is missing")
        self.mini_stream = self._read_regular_stream(
            self.root["start"], self.root["size"]
        )
        self.mini_fat = self._read_mini_fat()

    def _sector_bytes(self, sector_id: int) -> bytes:
        if sector_id >= self.ENDOFCHAIN:
            raise CompoundFileError(f"invalid regular sector id {sector_id:#x}")
        start = (sector_id + 1) * self.sector_size
        end = start + self.sector_size
        if end > len(self.data):
            raise CompoundFileError("OLE sector points beyond the file")
        return self.data[start:end]

    @staticmethod
    def _valid_sector_id(sector_id: int) -> bool:
        return sector_id < CompoundFile.DIFSECT

    def _read_difat(self) -> list[int]:
        ids = [
            sector_id
            for sector_id in struct.unpack_from("<109I", self.data, 76)
            if self._valid_sector_id(sector_id)
        ]
        sector_id = self.first_difat_sector
        max_entries = self.sector_size // 4 - 1
        seen: set[int] = set()
        for _ in range(self.num_difat_sectors):
            if sector_id in seen or not self._valid_sector_id(sector_id):
                raise CompoundFileError("invalid DIFAT chain")
            seen.add(sector_id)
            sector = self._sector_bytes(sector_id)
            ids.extend(
                entry
                for entry in struct.unpack_from(f"<{max_entries}I", sector, 0)
                if self._valid_sector_id(entry)
            )
            sector_id = struct.unpack_from("<I", sector, max_entries * 4)[0]
        return ids

    def _read_fat(self) -> list[int]:
        entries_per_sector = self.sector_size // 4
        fat: list[int] = []
        for sector_id in self.fat_sector_ids:
            fat.extend(struct.unpack(f"<{entries_per_sector}I", self._sector_bytes(sector_id)))
        return fat

    def _chain(self, start_sector: int, table: list[int]) -> list[int]:
        if start_sector == self.ENDOFCHAIN:
            return []
        chain: list[int] = []
        seen: set[int] = set()
        sector_id = start_sector
        while sector_id != self.ENDOFCHAIN:
            if sector_id in seen or sector_id >= len(table):
                raise CompoundFileError("invalid or cyclic OLE sector chain")
            seen.add(sector_id)
            chain.append(sector_id)
            sector_id = table[sector_id]
        return chain

    def _read_regular_stream(self, start_sector: int, size: int) -> bytes:
        if not size:
            return b""
        data = b"".join(self._sector_bytes(sector_id) for sector_id in self._chain(start_sector, self.fat))
        return data[:size]

    def _read_directory(self) -> list[dict[str, Any]]:
        raw = self._read_regular_stream(self.first_directory_sector, len(self.data))
        entries: list[dict[str, Any]] = []
        for offset in range(0, len(raw) - 127, 128):
            entry = raw[offset : offset + 128]
            name_length = struct.unpack_from("<H", entry, 64)[0]
            if name_length >= 2:
                name = entry[: name_length - 2].decode("utf-16le", errors="replace")
            else:
                name = ""
            entry_type = entry[66]
            if entry_type:
                start_sector = struct.unpack_from("<I", entry, 116)[0]
                stream_size = struct.unpack_from("<Q", entry, 120)[0]
                entries.append(
                    {
                        "name": name,
                        "type": entry_type,
                        "start": start_sector,
                        "size": stream_size,
                    }
                )
        return entries

    def _read_mini_fat(self) -> list[int]:
        if not self.num_mini_fat_sectors:
            return []
        raw = self._read_regular_stream(
            self.first_mini_fat_sector,
            self.num_mini_fat_sectors * self.sector_size,
        )
        return list(struct.unpack(f"<{len(raw) // 4}I", raw))

    def _read_mini_stream(self, start_sector: int, size: int) -> bytes:
        if not size:
            return b""
        chunks = []
        for sector_id in self._chain(start_sector, self.mini_fat):
            start = sector_id * self.mini_sector_size
            chunks.append(self.mini_stream[start : start + self.mini_sector_size])
        return b"".join(chunks)[:size]

    def stream(self, name: str) -> bytes:
        entry = next(
            (candidate for candidate in self.directory if candidate["type"] == 2 and candidate["name"] == name),
            None,
        )
        if entry is None:
            raise CompoundFileError(f"OLE stream not found: {name}")
        if entry["size"] < self.mini_stream_cutoff:
            return self._read_mini_stream(entry["start"], entry["size"])
        return self._read_regular_stream(entry["start"], entry["size"])


class MathTypeConverter:
    """Thin wrapper over the official local MathType 7 SDK (MT6.dll)."""

    MT_OK = 0
    MT_MEMORY = -9
    MTFORM_LOCAL = -3
    MTFORM_MTEF = 4
    MTFORM_TEXT = 7
    STATUS_ACTUAL_LENGTH = -1
    STATUS_TRANSLATOR = -2

    def __init__(self, translator: str) -> None:
        if os.name != "nt":
            raise RuntimeError("MathType SDK conversion is available only on Windows")
        bits = "64" if platform.architecture()[0].startswith("64") else "32"
        dll_path = (
            Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
            / "MathType"
            / "System"
            / bits
            / "MT6.dll"
        )
        if not dll_path.is_file():
            raise RuntimeError(f"MathType SDK DLL not found: {dll_path}")

        self.dll_path = str(dll_path)
        self.translator = translator.encode("ascii")
        self.dll = ctypes.WinDLL(self.dll_path)
        self._configure_functions()
        rc = self.dll.MTAPIConnect(0, 30)  # Launch MathType only when required.
        if rc != self.MT_OK:
            raise RuntimeError(f"MathType MTAPIConnect failed with status {rc}")
        self.connected = True

    def _configure_functions(self) -> None:
        self.dll.MTAPIConnect.argtypes = [ctypes.c_short, ctypes.c_short]
        self.dll.MTAPIConnect.restype = ctypes.c_int
        self.dll.MTAPIDisconnect.argtypes = []
        self.dll.MTAPIDisconnect.restype = ctypes.c_int
        self.dll.MTXFormReset.argtypes = []
        self.dll.MTXFormReset.restype = ctypes.c_int
        self.dll.MTXFormSetTranslator.argtypes = [ctypes.c_ushort, ctypes.c_char_p]
        self.dll.MTXFormSetTranslator.restype = ctypes.c_int
        self.dll.MTXFormEqn.argtypes = [
            ctypes.c_short,
            ctypes.c_short,
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.c_short,
            ctypes.c_short,
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_void_p,
        ]
        self.dll.MTXFormEqn.restype = ctypes.c_int
        self.dll.MTXFormGetStatus.argtypes = [ctypes.c_short]
        self.dll.MTXFormGetStatus.restype = ctypes.c_int

    def close(self) -> None:
        if getattr(self, "connected", False):
            self.dll.MTAPIDisconnect()
            self.connected = False

    def __enter__(self) -> "MathTypeConverter":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _set_translator(self) -> None:
        # MathType's transform options are stateful. Resetting then selecting
        # the translator before every equation prevents state leakage.
        rc = self.dll.MTXFormReset()
        if rc != self.MT_OK:
            raise RuntimeError(f"MathType MTXFormReset failed with status {rc}")
        rc = self.dll.MTXFormSetTranslator(0, self.translator)
        if rc != self.MT_OK:
            raise RuntimeError(
                f"MathType could not load translator {self.translator!r}: status {rc}"
            )

    def convert(self, mtef: bytes) -> tuple[str, int, int, int]:
        self._set_translator()
        source = ctypes.create_string_buffer(mtef, len(mtef))
        dimensions = ctypes.create_string_buffer(128)  # Required non-null SDK output buffer.

        def run(buffer_size: int) -> tuple[int, bytes, int, int]:
            output = ctypes.create_string_buffer(buffer_size)
            rc = self.dll.MTXFormEqn(
                self.MTFORM_LOCAL,
                self.MTFORM_MTEF,
                ctypes.byref(source),
                len(mtef),
                self.MTFORM_LOCAL,
                self.MTFORM_TEXT,
                ctypes.byref(output),
                len(output),
                b"",
                ctypes.byref(dimensions),
            )
            return (
                rc,
                output.value,
                self.dll.MTXFormGetStatus(self.STATUS_ACTUAL_LENGTH),
                self.dll.MTXFormGetStatus(self.STATUS_TRANSLATOR),
            )

        rc, output, actual_length, translator_status = run(8192)
        if rc == self.MT_MEMORY and actual_length > 0:
            self._set_translator()
            rc, output, actual_length, translator_status = run(actual_length + 1)
        # A small number of legacy MTEF records cause MathType to return its
        # generic translator error even though it has produced a complete text
        # result (verified against the output length reported by the SDK). Keep
        # that result, but expose the non-zero status to the caller for review.
        if rc != self.MT_OK and not (rc == -14 and actual_length > 0 and output):
            raise RuntimeError(
                "MathType MTXFormEqn failed "
                f"(status={rc}, required_or_actual_bytes={actual_length}, "
                f"translator_status={translator_status})"
            )
        return output.decode("mbcs", errors="replace"), actual_length, translator_status, rc


def normalized_relationship_target(target: str) -> str:
    """Resolve a target from word/_rels/document.xml.rels into DOCX ZIP form."""
    if target.startswith("/"):
        return target.lstrip("/")
    return posixpath.normpath(posixpath.join("word", target))


def document_relationships(docx: ZipFile) -> dict[str, str]:
    root = ET.fromstring(docx.read("word/_rels/document.xml.rels"))
    return {
        relationship.get("Id", ""): normalized_relationship_target(relationship.get("Target", ""))
        for relationship in root.findall(f"{{{REL_NS}}}Relationship")
    }


def paragraph_context(paragraph: ET.Element) -> tuple[str, str | None, str | None, list[tuple[str, str]]]:
    events: list[tuple[str, str]] = []
    for element in paragraph.iter():
        if element.tag == O_OLE:
            events.append(("ole", element.get(R_ID, "")))
        elif element.tag == W_T:
            events.append(("text", element.text or ""))
    paragraph_text = "".join(text for kind, text in events if kind == "text")
    p_pr = paragraph.find(f"{{{NS['w']}}}pPr")
    style = None
    alignment = None
    if p_pr is not None:
        style_element = p_pr.find(W_PSTYLE)
        alignment_element = p_pr.find(W_JC)
        style = style_element.get(W_VAL) if style_element is not None else None
        alignment = alignment_element.get(W_VAL) if alignment_element is not None else None
    return paragraph_text, style, alignment, events


_NUMBER_ONLY = re.compile(
    r"^[\s\(\)\[\]{}（）【】.\-—–:：]*[0-9]+(?:[.\-][0-9]+)*[\s\(\)\[\]{}（）【】.\-—–:：]*$"
)
_EQUATION_NUMBER = re.compile(r"[（(]\s*[0-9]+(?:[.\-][0-9]+)*\s*[）)]")


def infer_layout(text_before: str, text_after: str, alignment: str | None) -> tuple[bool, str]:
    """Provide a conservative layout inference, retaining source context in JSON."""
    surrounding = (text_before + text_after).strip()
    if not surrounding:
        return False, "standalone paragraph"
    number_text_removed = _EQUATION_NUMBER.sub("", surrounding)
    if _NUMBER_ONLY.fullmatch(surrounding) or not number_text_removed.strip():
        return False, "standalone equation with number-only text"
    if alignment in {"center", "both"} and len(surrounding) <= 24:
        return False, f"short centered paragraph ({alignment})"
    return True, "surrounding prose/text in paragraph"


def strip_math_delimiters(latex: str) -> str:
    stripped = latex.strip()
    pairs = ((r"\(", r"\)"), (r"\[", r"\]"), ("$$", "$$"), ("$", "$"))
    for opening, closing in pairs:
        if stripped.startswith(opening) and stripped.endswith(closing):
            return stripped[len(opening) : len(stripped) - len(closing)].strip()
    return stripped


_MATHTYPE_OVERBAR = re.compile(
    r"\\mathop\s+([A-Za-z]|\\[A-Za-z]+|\{[^{}]+\})\s*\\limits\s*\^\s*-\s*_"
)


def make_tex_safe(latex: str) -> str:
    """Normalize MathType's legacy overbar serialization into valid LaTeX.

    MathType's translators use ``\\mathop y\\limits^ - _{...}`` for a barred
    symbol. It is normally accepted until a genuine superscript follows, at
    which point TeX reports a double superscript.  ``\\overline{y}_{...}``
    preserves the visual intent and remains valid in both inline and display
    contexts.
    """

    return _MATHTYPE_OVERBAR.sub(lambda match: rf"\overline{{{match.group(1)}}}_", latex)


def native_mtef(ole_data: bytes) -> tuple[bytes, int]:
    native = CompoundFile(ole_data).stream("Equation Native")
    if len(native) < 5:
        raise CompoundFileError("Equation Native stream is too short")
    header_size = struct.unpack_from("<I", native, 0)[0]
    if header_size < 4 or header_size >= len(native):
        raise CompoundFileError(f"invalid Equation Native header length: {header_size}")
    mtef = native[header_size:]
    if not mtef or mtef[0] not in {3, 4, 5}:
        raise CompoundFileError("Equation Native stream does not contain a recognizable MTEF header")
    return mtef, header_size


def extract(docx_path: Path, output_path: Path, translator: str) -> dict[str, Any]:
    with ZipFile(docx_path) as docx:
        relationships = document_relationships(docx)
        document = ET.fromstring(docx.read("word/document.xml"))
        occurrences: list[dict[str, Any]] = []
        sequence = 0
        paragraph_index = 0

        for paragraph in document.iter(W_P):
            paragraph_index += 1
            paragraph_text, style, alignment, events = paragraph_context(paragraph)
            for event_index, (kind, relationship_id) in enumerate(events):
                if kind != "ole":
                    continue
                sequence += 1
                target = relationships.get(relationship_id)
                if not target:
                    raise RuntimeError(
                        f"missing relationship target for formula {sequence}: {relationship_id}"
                    )
                if target not in docx.namelist():
                    raise RuntimeError(f"missing embedded object for formula {sequence}: {target}")
                text_before = "".join(
                    text for event_kind, text in events[:event_index] if event_kind == "text"
                )
                text_after = "".join(
                    text
                    for event_kind, text in events[event_index + 1 :]
                    if event_kind == "text"
                )
                inline, layout_evidence = infer_layout(text_before, text_after, alignment)
                ole_data = docx.read(target)
                mtef, header_size = native_mtef(ole_data)
                occurrences.append(
                    {
                        "sequence": sequence,
                        "relationship_id": relationship_id,
                        "ole_path": target,
                        "ole_filename": Path(target).name,
                        "paragraph_index": paragraph_index,
                        "paragraph_style": style,
                        "paragraph_alignment": alignment,
                        "paragraph_text": paragraph_text,
                        "text_before": text_before,
                        "text_after": text_after,
                        "inline_inferred": inline,
                        "layout_evidence": layout_evidence,
                        "equation_native_header_bytes": header_size,
                        "mtef_bytes": len(mtef),
                        "mtef_sha256": hashlib.sha256(mtef).hexdigest(),
                    }
                )

        conversion_errors: list[dict[str, Any]] = []
        conversion_warnings: list[dict[str, Any]] = []
        with MathTypeConverter(translator) as converter:
            for item in occurrences:
                mtef, _ = native_mtef(docx.read(item["ole_path"]))
                try:
                    latex, actual_length, translator_status, conversion_status = converter.convert(mtef)
                except RuntimeError as error:
                    message = str(error)
                    item["latex"] = None
                    item["latex_body"] = None
                    item["translation_error"] = message
                    conversion_errors.append(
                        {
                            "sequence": item["sequence"],
                            "ole_filename": item["ole_filename"],
                            "error": message,
                        }
                    )
                    continue
                item["latex"] = latex
                item["latex_body"] = strip_math_delimiters(latex)
                tex_safe = make_tex_safe(latex)
                item["latex_texsafe"] = tex_safe
                item["latex_body_texsafe"] = strip_math_delimiters(tex_safe)
                if tex_safe != latex:
                    item["tex_normalization"] = (
                        "Converted MathType's legacy overbar serialization "
                        "(\\mathop X\\limits^ - _) to \\overline{X}_."
                    )
                item["translation_bytes"] = actual_length
                item["translator_status"] = translator_status
                item["conversion_status"] = conversion_status
                if conversion_status != MathTypeConverter.MT_OK:
                    warning = (
                        "MathType returned a non-zero translation status but produced "
                        "non-empty TeX; visually verify this formula."
                    )
                    item["translation_warning"] = warning
                    conversion_warnings.append(
                        {
                            "sequence": item["sequence"],
                            "ole_filename": item["ole_filename"],
                            "conversion_status": conversion_status,
                            "translator_status": translator_status,
                            "warning": warning,
                        }
                    )

    inline_count = sum(1 for item in occurrences if item["inline_inferred"])
    return {
        "source_docx": str(docx_path.resolve()),
        "translator": translator,
        "formula_count": len(occurrences),
        "success_count": len(occurrences) - len(conversion_errors),
        "error_count": len(conversion_errors),
        "errors": conversion_errors,
        "warning_count": len(conversion_warnings),
        "warnings": conversion_warnings,
        "inline_inferred_count": inline_count,
        "display_inferred_count": len(occurrences) - inline_count,
        "formulas": occurrences,
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path, help="source DOCX containing MathType OLE equations")
    parser.add_argument("output", type=Path, help="destination JSON mapping")
    parser.add_argument(
        "--translator",
        default="MathJax-LaTeX.tdl",
        help="MathType translator filename (default: MathJax-LaTeX.tdl)",
    )
    args = parser.parse_args(argv)
    if not args.docx.is_file():
        parser.error(f"source DOCX does not exist: {args.docx}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = extract(args.docx, args.output, args.translator)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        "Extracted "
        f"{result['success_count']}/{result['formula_count']} formulas "
        f"({result['error_count']} conversion errors, {result['warning_count']} warnings; "
        f"({result['inline_inferred_count']} inline, "
        f"{result['display_inferred_count']} display) to {args.output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
