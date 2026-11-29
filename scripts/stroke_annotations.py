#!/usr/bin/env python3
"""Deterministic, frame-driven, transparent SVG handwriting overlays.

Python's standard library is sufficient for SVG. PNG export optionally uses
CairoSVG. See ../references/hybrid-annotations.md for the schema and workflow.
This is a centerline stroke alphabet, not a font/shaping engine. Unsupported
characters fail explicitly; no text-element or font fallback is used.
"""

from __future__ import annotations

import argparse
from bisect import bisect_right
from dataclasses import dataclass
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys
from typing import Any, Mapping, Sequence
from xml.sax.saxutils import quoteattr

Point = tuple[float, float]
EPS = 1e-9

# Original, single-line technical handwriting in a 1-unit cap-height grid.
# Every string is one pen-down stroke. Curves are sampled once, not per frame.
_GLYPH_SOURCE: dict[str, tuple[float, tuple[str, ...]]] = {
    " ": (.38, ()),
    "0": (.72, ("M .36 .04 C -.03 .02 -.03 1.02 .36 1 C .75 1.02 .75 .02 .36 .04",)),
    "1": (.63, ("M .10 .25 L .35 .04 L .35 1", "M .10 1 L .59 1")),
    "2": (.72, ("M .06 .23 Q .15 -.03 .42 .05 Q .78 .18 .49 .48 L .06 1 L .66 1",)),
    "3": (.71, ("M .07 .10 Q .72 -.14 .61 .27 Q .58 .47 .30 .48 Q .75 .42 .63 .80 Q .52 1.13 .06 .92",)),
    "4": (.73, ("M .51 1 L .51 .04 L .04 .69 L .68 .69",)),
    "5": (.72, ("M .64 .05 L .12 .05 L .08 .48 Q .65 .28 .66 .73 Q .63 1.13 .06 .93",)),
    "6": (.73, ("M .60 .07 Q .13 .02 .08 .57 Q .02 1.01 .36 1 Q .71 1 .65 .69 Q .61 .39 .10 .59",)),
    "7": (.72, ("M .04 .05 L .67 .05 L .22 1",)),
    "8": (.73, ("M .36 .49 C -.10 .30 .09 -.10 .39 .05 C .83 .19 .51 .44 .36 .49 C -.12 .68 .03 1.09 .40 .99 C .83 .88 .61 .56 .36 .49",)),
    "9": (.73, ("M .63 .45 Q .07 .67 .07 .28 Q .12 -.08 .45 .05 Q .75 .16 .60 .65 Q .47 1.03 .12 1",)),
    "A": (.79, ("M .03 1 L .38 .03 L .75 1", "M .15 .66 L .61 .66")),
    "B": (.77, ("M .09 1 L .09 .05 L .38 .05 Q .87 .13 .42 .49 L .09 .49", "M .38 .49 Q .92 .62 .51 .98 L .09 1")),
    "C": (.77, ("M .69 .14 C -.10 -.31 -.12 1.34 .70 .90",)),
    "D": (.81, ("M .09 1 L .09 .04 Q .85 -.02 .73 .63 Q .68 1 .09 1",)),
    "E": (.70, ("M .65 .05 L .09 .05 L .09 1 L .65 1", "M .09 .49 L .55 .49")),
    "F": (.69, ("M .10 1 L .10 .05 L .65 .05", "M .10 .49 L .56 .49")),
    "G": (.82, ("M .72 .14 C -.08 -.30 -.10 1.31 .73 .90 L .73 .55 L .43 .55",)),
    "H": (.81, ("M .09 .04 L .09 1", "M .71 .04 L .71 1", "M .09 .50 L .71 .50")),
    "I": (.48, ("M .04 .05 L .43 .05", "M .24 .05 L .24 1", "M .04 1 L .43 1")),
    "J": (.67, ("M .59 .05 L .59 .76 Q .53 1.15 .07 .94 L .04 .79",)),
    "K": (.79, ("M .09 .04 L .09 1", "M .69 .04 L .10 .61", "M .34 .39 L .75 1")),
    "L": (.68, ("M .09 .04 L .09 1 L .64 1",)),
    "M": (.99, ("M .08 1 L .08 .05 L .48 .66 L .90 .05 L .90 1",)),
    "N": (.83, ("M .09 1 L .09 .05 L .73 1 L .73 .05",)),
    "O": (.84, ("M .43 .04 C -.10 .03 -.09 1.03 .43 1 C .97 1.03 .95 .03 .43 .04",)),
    "P": (.76, ("M .09 1 L .09 .05 L .42 .05 Q .91 .29 .44 .54 L .09 .54",)),
    "Q": (.86, ("M .43 .04 C -.10 .03 -.09 1.03 .43 1 C .97 1.03 .95 .03 .43 .04", "M .47 .77 L .83 1.11")),
    "R": (.80, ("M .09 1 L .09 .05 L .42 .05 Q .91 .29 .44 .54 L .09 .54", "M .39 .54 L .75 1")),
    "S": (.75, ("M .65 .13 C .02 -.27 -.21 .37 .36 .49 C 1.00 .65 .66 1.29 .06 .91",)),
    "T": (.78, ("M .03 .05 L .74 .05", "M .39 .05 L .39 1")),
    "U": (.82, ("M .09 .04 L .09 .72 Q .09 1.28 .72 .91 L .72 .04",)),
    "V": (.78, ("M .04 .05 L .38 1 L .73 .05",)),
    "W": (1.08, ("M .03 .05 L .27 1 L .53 .42 L .79 1 L 1.04 .05",)),
    "X": (.79, ("M .05 .05 L .73 1", "M .73 .05 L .05 1")),
    "Y": (.78, ("M .04 .05 L .39 .51 L .73 .05", "M .39 .51 L .39 1")),
    "Z": (.77, ("M .05 .05 L .71 .05 L .05 1 L .72 1",)),
    "a": (.66, ("M .56 .43 C -.10 .05 -.07 1.32 .56 .91 L .56 .36 L .56 1",)),
    "b": (.68, ("M .09 .03 L .09 1", "M .09 .51 C .75 -.12 .84 1.24 .09 .94",)),
    "c": (.62, ("M .54 .43 C -.09 -.02 -.12 1.34 .55 .92",)),
    "d": (.69, ("M .58 .43 C -.10 .05 -.07 1.32 .58 .91", "M .58 .03 L .58 1")),
    "e": (.65, ("M .10 .66 L .57 .66 C .62 .20 -.07 .19 .07 .79 Q .18 1.12 .57 .93",)),
    "f": (.50, ("M .46 .09 Q .13 -.09 .17 .32 L .17 1", "M .02 .41 L .43 .41")),
    "g": (.69, ("M .57 .43 C -.09 .05 -.07 1.32 .57 .91", "M .57 .36 L .57 1.10 Q .48 1.43 .09 1.22")),
    "h": (.70, ("M .09 .03 L .09 1", "M .09 .54 Q .60 .11 .60 .61 L .60 1")),
    "i": (.30, ("M .15 .38 L .15 1", "M .15 .13 L .155 .14")),
    "j": (.38, ("M .25 .38 L .25 1.12 Q .22 1.37 -.02 1.22", "M .25 .13 L .255 .14")),
    "k": (.65, ("M .09 .03 L .09 1", "M .58 .36 L .10 .78", "M .30 .61 L .61 1")),
    "l": (.32, ("M .12 .03 L .12 .89 Q .12 1.02 .26 .98",)),
    "m": (.99, ("M .09 1 L .09 .37 L .09 .56 Q .48 .11 .47 .62 L .47 1", "M .47 .56 Q .90 .12 .89 .62 L .89 1")),
    "n": (.69, ("M .09 1 L .09 .37 L .09 .56 Q .61 .10 .59 .62 L .59 1",)),
    "o": (.68, ("M .34 .37 C -.07 .33 -.06 1.03 .34 1 C .77 1.03 .75 .33 .34 .37",)),
    "p": (.68, ("M .09 1.28 L .09 .37", "M .09 .51 C .75 -.12 .84 1.24 .09 .94",)),
    "q": (.69, ("M .58 .43 C -.10 .05 -.07 1.32 .58 .91", "M .58 .36 L .58 1.28")),
    "r": (.53, ("M .09 1 L .09 .37 L .09 .57 Q .28 .30 .48 .41",)),
    "s": (.61, ("M .54 .43 C .12 .15 -.16 .61 .30 .68 C .81 .78 .48 1.21 .06 .94",)),
    "t": (.51, ("M .20 .16 L .20 .84 Q .21 1.08 .46 .94", "M .04 .40 L .46 .40")),
    "u": (.70, ("M .09 .37 L .09 .80 Q .15 1.19 .59 .83 L .59 .37 L .59 1",)),
    "v": (.65, ("M .04 .38 L .32 1 L .60 .38",)),
    "w": (.92, ("M .04 .38 L .24 1 L .46 .55 L .68 1 L .88 .38",)),
    "x": (.65, ("M .06 .38 L .58 1", "M .58 .38 L .06 1")),
    "y": (.65, ("M .04 .38 L .31 .98", "M .60 .38 L .27 1.17 Q .19 1.34 .03 1.23")),
    "z": (.62, ("M .06 .38 L .56 .38 L .06 1 L .57 1",)),
    ".": (.25, ("M .12 .97 L .13 .98",)),
    ",": (.26, ("M .16 .96 L .09 1.14",)),
    ":": (.26, ("M .13 .44 L .14 .45", "M .13 .96 L .14 .97")),
    "·": (.26, ("M .12 .56 L .13 .57",)),
    "-": (.56, ("M .06 .56 L .50 .56",)),
    "+": (.62, ("M .06 .56 L .56 .56", "M .31 .31 L .31 .81")),
    "=": (.64, ("M .07 .43 L .57 .43", "M .07 .70 L .57 .70")),
    "/": (.51, ("M .46 .02 L .05 1.08",)),
    "%": (.86, ("M .24 .05 C -.02 .01 -.01 .44 .24 .42 C .51 .45 .50 .01 .24 .05", "M .75 .05 L .10 1", "M .62 .61 C .36 .59 .37 1.03 .62 1 C .89 1.04 .88 .58 .62 .61")),
    "×": (.64, ("M .08 .32 L .56 .82", "M .56 .32 L .08 .82")),
    "±": (.63, ("M .06 .42 L .57 .42", "M .31 .16 L .31 .68", "M .06 .91 L .57 .91")),
    "°": (.43, ("M .21 .03 C -.02 .01 -.02 .35 .21 .34 C .46 .35 .45 .01 .21 .03",)),
    "²": (.43, ("M .04 .10 Q .16 -.04 .29 .03 Q .45 .14 .25 .29 L .04 .48 L .38 .48",)),
    "³": (.42, ("M .04 .05 Q .39 -.08 .35 .14 Q .32 .24 .18 .24 Q .46 .24 .34 .43 Q .24 .55 .04 .46",)),
    "µ": (.71, ("M .10 .38 L .10 1.28", "M .10 .77 Q .17 1.18 .59 .84 L .59 .38 L .59 1")),
    "Ω": (.89, ("M .04 1 L .27 1 C -.16 .54 .08 .04 .44 .04 C .82 .03 1.05 .56 .62 1 L .85 1",)),
    "θ": (.70, ("M .35 .04 C -.02 .02 -.03 1.02 .35 1 C .75 1.03 .73 .02 .35 .04", "M .07 .53 L .62 .53")),
    "ω": (.95, ("M .15 .38 C -.18 1.22 .49 1.17 .47 .58 C .41 1.17 1.11 1.20 .80 .38",)),
    "τ": (.66, ("M .05 .39 L .61 .39", "M .32 .40 L .32 .84 Q .33 1.07 .55 .95")),
    "(": (.36, ("M .29 .01 Q -.10 .54 .29 1.15",)),
    ")": (.36, ("M .07 .01 Q .46 .54 .07 1.15",)),
    "[": (.37, ("M .31 .02 L .09 .02 L .09 1.12 L .31 1.12",)),
    "]": (.37, ("M .06 .02 L .28 .02 L .28 1.12 L .06 1.12",)),
}
_GLYPH_SOURCE["μ"] = _GLYPH_SOURCE["µ"]
_GLYPH_SOURCE["−"] = _GLYPH_SOURCE["-"]


def _flatten(source: str) -> tuple[Point, ...]:
    """Flatten our internal M/L/Q/C glyph paths with a fixed sampling count."""
    tokens = re.findall(r"[MLQC]|[-+]?(?:\d*\.\d+|\d+\.?\d*)", source)
    points: list[Point] = []
    i = 0
    while i < len(tokens):
        cmd = tokens[i]
        i += 1
        count = {"M": 2, "L": 2, "Q": 4, "C": 6}[cmd]
        values = [float(v) for v in tokens[i:i + count]]
        i += count
        target = (values[-2], values[-1])
        if cmd in ("M", "L"):
            points.append(target)
            continue
        start = points[-1]
        for step in range(1, 17):
            t = step / 16
            u = 1 - t
            if cmd == "Q":
                points.append(tuple(u*u*start[k] + 2*u*t*values[k] + t*t*target[k] for k in (0, 1)))
            else:
                points.append(tuple(u**3*start[k] + 3*u*u*t*values[k] + 3*u*t*t*values[k+2] + t**3*target[k] for k in (0, 1)))
    return tuple(points)


GLYPHS = {char: (advance, tuple(_flatten(p) for p in paths))
          for char, (advance, paths) in _GLYPH_SOURCE.items()}


def supported_glyphs() -> str:
    return "".join(GLYPHS)


def _keys(data: Mapping[str, Any], allowed: set[str], where: str) -> None:
    if not isinstance(data, Mapping):
        raise ValueError(f"{where} must be an object")
    extra = set(data) - allowed
    if extra:
        raise ValueError(f"{where}: unsupported keys {sorted(extra)}")


def _number(value: Any, name: str, low: float | None = None,
            high: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    result = float(value)
    if not math.isfinite(result) or (low is not None and result < low) or (high is not None and result > high):
        raise ValueError(f"{name} is out of range")
    return result


def _integer(value: Any, name: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}]")
    return value


def _point(value: Any, name: str) -> Point:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f"{name} must be [x, y]")
    return (_number(value[0], name + '.x'), _number(value[1], name + '.y'))


def _visible(value: Any, name: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{name} must be a boolean")
    return value


def _fmt(value: float) -> str:
    return f"{value:.4f}".rstrip("0").rstrip(".") or "0"


@dataclass(frozen=True)
class Stroke:
    points: tuple[Point, ...]
    length: float

    @classmethod
    def create(cls, points: Sequence[Point]) -> "Stroke":
        cleaned = tuple(p for i, p in enumerate(points) if i == 0 or p != points[i - 1])
        length = sum(math.dist(a, b) for a, b in zip(cleaned, cleaned[1:]))
        if len(cleaned) < 2 or length <= EPS or not math.isfinite(length):
            raise ValueError("Every pen-down path needs at least two distinct finite points")
        return cls(cleaned, length)

    def prefix(self, distance: float) -> tuple[Point, ...]:
        """Return only drawn geometry; undrawn coordinates never enter the SVG."""
        if distance <= EPS:
            return ()
        if distance >= self.length:
            return self.points
        drawn = [self.points[0]]
        for start, end in zip(self.points, self.points[1:]):
            length = math.dist(start, end)
            if distance >= length:
                drawn.append(end)
                distance -= length
            else:
                if distance > EPS:
                    t = distance / length
                    drawn.append((start[0] + t*(end[0]-start[0]), start[1] + t*(end[1]-start[1])))
                break
        return tuple(drawn) if len(drawn) >= 2 else ()


@dataclass(frozen=True)
class Anchor:
    x: float
    y: float
    visible: bool = True


@dataclass(frozen=True)
class Track:
    frames: tuple[int, ...]
    samples: tuple[Anchor, ...]

    def at(self, frame: int) -> Anchor:
        i = bisect_right(self.frames, frame) - 1
        if i < 0:
            return self.samples[0]
        if i >= len(self.frames) - 1:
            return self.samples[-1]
        a, b = self.samples[i:i + 2]
        t = (frame-self.frames[i]) / (self.frames[i+1]-self.frames[i])
        # Visibility is discrete and takes effect on the sample's own frame.
        return Anchor(a.x + t*(b.x-a.x), a.y + t*(b.y-a.y), a.visible)


@dataclass(frozen=True)
class Annotation:
    id: str
    strokes: tuple[Stroke, ...]
    at: Point
    start: int
    draw_frames: int
    end: int
    fade_out_frames: int
    anchor: str | None
    color: str
    stroke_width: float
    opacity: float

    @property
    def length(self) -> float:
        return sum(s.length for s in self.strokes)


def _annotation(data: Mapping[str, Any], total_frames: int, index: int) -> Annotation:
    common = {"id", "kind", "at", "start", "draw_frames", "end", "fade_out_frames",
              "anchor", "color", "stroke_width", "opacity"}
    kinds = {"label": {"text", "size", "tracking"}, "arrow": {"points", "head_length"},
             "circle": {"radius"}, "strokes": {"paths"}}
    if not isinstance(data, Mapping) or data.get("kind") not in kinds:
        raise ValueError(f"annotations[{index}].kind must be label, arrow, circle, or strokes")
    kind = data["kind"]
    _keys(data, common | kinds[kind], f"annotations[{index}]")
    name = data.get("id", f"annotation-{index}")
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", name):
        raise ValueError("annotation id must be a nonempty XML-safe identifier")
    at = _point(data.get("at", [0, 0]), name + '.at')
    start = _integer(data.get("start", 0), name + '.start', 0, total_frames - 1)
    draw_frames = _integer(data.get("draw_frames", 30), name + '.draw_frames', 2, total_frames)
    end = _integer(data.get("end", total_frames), name + '.end', 1, total_frames)
    if start + draw_frames >= end:
        raise ValueError(f"{name}: end must exceed start + draw_frames so a completed frame exists")
    fade = _integer(data.get("fade_out_frames", 0), name + '.fade_out_frames', 0, end-start-draw_frames-1)
    anchor = data.get("anchor")
    if anchor is not None and (not isinstance(anchor, str) or not anchor):
        raise ValueError(f"{name}.anchor must be a nonempty name")
    color = data.get("color", "#f5f4ef")
    if not isinstance(color, str) or not re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})", color):
        raise ValueError(f"{name}.color must be #RGB or #RRGGBB")
    width = _number(data.get("stroke_width", 3), name + '.stroke_width', .1, 256)
    opacity = _number(data.get("opacity", 1), name + '.opacity', 0, 1)
    paths: list[Sequence[Point]] = []
    if kind == "label":
        text = data.get("text")
        if not isinstance(text, str) or not text.strip() or len(text) > 100:
            raise ValueError(f"{name}.text must be a nonempty single-line label of at most 100 characters")
        missing = sorted(set(text) - set(GLYPHS))
        if missing:
            raise ValueError(f"{name}: unsupported glyphs {missing!r}; author explicit strokes or shorten the label")
        size = _number(data.get("size", 36), name + '.size', 1, 2048)
        tracking = _number(data.get("tracking", .10), name + '.tracking', 0, 2)
        cursor = 0.0
        for char in text:
            advance, glyph_paths = GLYPHS[char]
            paths.extend(tuple(((x+cursor)*size, y*size) for x, y in path) for path in glyph_paths)
            cursor += advance + tracking
    elif kind == "arrow":
        points = data.get("points")
        if not isinstance(points, list) or len(points) < 2:
            raise ValueError(f"{name}.points needs at least two [x, y] pairs")
        shaft = Stroke.create(tuple(_point(p, name+'.points') for p in points))
        paths.append(shaft.points)
        head = _number(data.get("head_length", min(16, shaft.length*.18)), name+'.head_length', .1)
        a, b = shaft.points[-2:]
        angle = math.atan2(b[1]-a[1], b[0]-a[0])
        spread = math.radians(28)
        left = (b[0]-head*math.cos(angle-spread), b[1]-head*math.sin(angle-spread))
        right = (b[0]-head*math.cos(angle+spread), b[1]-head*math.sin(angle+spread))
        paths.append((left, b, right))
    elif kind == "circle":
        radius = _number(data.get("radius"), name+'.radius', .1)
        paths.append(tuple((radius*math.cos(-math.pi/2 + 2*math.pi*i/96),
                            radius*math.sin(-math.pi/2 + 2*math.pi*i/96)) for i in range(97)))
    else:
        raw_paths = data.get("paths")
        if not isinstance(raw_paths, list) or not raw_paths:
            raise ValueError(f"{name}.paths must be a nonempty list of pen-down point lists")
        for path in raw_paths:
            if not isinstance(path, list):
                raise ValueError(f"{name}.paths entries must be point lists")
            paths.append(tuple(_point(p, name+'.paths') for p in path))
    return Annotation(name, tuple(Stroke.create(p) for p in paths), at, start, draw_frames,
                      end, fade, anchor, color, width, opacity)


@dataclass(frozen=True)
class AnnotationScene:
    width: int
    height: int
    fps: Fraction
    frames: int
    mode: str
    annotations: tuple[Annotation, ...]
    tracks: Mapping[str, Track]

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "AnnotationScene":
        _keys(data, {"width", "height", "fps", "frames", "mode", "annotations", "tracks"}, "scene")
        width = _integer(data.get("width"), "width", 1, 16384)
        height = _integer(data.get("height"), "height", 1, 16384)
        value = data.get("fps")
        if isinstance(value, bool) or not isinstance(value, (str, int, float)):
            raise ValueError("fps must be a positive number or rational string, e.g. '30000/1001'")
        try:
            fps = Fraction(str(value))
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError("fps must be a finite positive number or rational string") from exc
        if fps <= 0 or fps > 240:
            raise ValueError("fps must be in (0, 240]")
        frames = _integer(data.get("frames"), "frames", 1, math.floor(180*fps))
        mode = data.get("mode", "clean")
        if mode not in ("clean", "annotated"):
            raise ValueError("mode must be clean or annotated")
        raw = data.get("annotations", [])
        if not isinstance(raw, list):
            raise ValueError("annotations must be a list")
        annotations = tuple(_annotation(a, frames, i) for i, a in enumerate(raw))
        ids = [a.id for a in annotations]
        if len(ids) != len(set(ids)):
            raise ValueError("annotation ids must be unique")
        raw_tracks = data.get("tracks", {})
        if not isinstance(raw_tracks, Mapping):
            raise ValueError("tracks must be an object keyed by anchor name")
        tracks: dict[str, Track] = {}
        for name, samples in raw_tracks.items():
            if not isinstance(name, str) or not name or not isinstance(samples, list) or not samples:
                raise ValueError("Each track needs a name and a nonempty list of samples")
            times: list[int] = []
            anchors: list[Anchor] = []
            for sample in samples:
                _keys(sample, {"frame", "x", "y", "visible"}, 'track '+name)
                time = _integer(sample.get("frame"), name+'.frame', 0, frames-1)
                if times and time <= times[-1]:
                    raise ValueError(f"Track {name!r} frames must increase strictly; duplicates are invalid")
                times.append(time)
                anchors.append(Anchor(_number(sample.get("x"), name+'.x'),
                                      _number(sample.get("y"), name+'.y'),
                                      _visible(sample.get("visible", True), name+'.visible')))
            tracks[name] = Track(tuple(times), tuple(anchors))
        return cls(width, height, fps, frames, mode, annotations, tracks)

    def render_svg(self, frame: int, *, mode: str | None = None,
                   anchors: Mapping[str, Mapping[str, Any] | Sequence[float]] | None = None) -> str:
        """Render a 0-based absolute frame; dynamic anchors override saved tracks.

        anchors={"shaft": {"x": 900, "y": 400, "visible": True}} or
        anchors={"shaft": (900, 400)}. Call independently in any frame order.
        """
        _integer(frame, "frame", 0, self.frames-1)
        mode = self.mode if mode is None else mode
        if mode not in ("clean", "annotated"):
            raise ValueError("mode must be clean or annotated")
        output = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}">']
        if mode == "clean":
            return output[0] + '</svg>\n'
        for a in self.annotations:
            if frame <= a.start or frame >= a.end:
                continue
            anchor = Anchor(0, 0)
            if a.anchor is not None:
                if anchors is not None and a.anchor in anchors:
                    supplied = anchors[a.anchor]
                    if isinstance(supplied, Mapping):
                        _keys(supplied, {"x", "y", "visible"}, 'dynamic anchor '+a.anchor)
                        anchor = Anchor(_number(supplied.get("x"), a.anchor+'.x'),
                                        _number(supplied.get("y"), a.anchor+'.y'),
                                        _visible(supplied.get("visible", True), a.anchor+'.visible'))
                    else:
                        anchor = Anchor(*_point(supplied, a.anchor))
                elif a.anchor in self.tracks:
                    anchor = self.tracks[a.anchor].at(frame)
                else:
                    raise ValueError(f"Missing anchor {a.anchor!r} at frame {frame}; supply a track or per-frame anchor")
            if not anchor.visible:
                continue
            progress = min(1.0, (frame-a.start)/a.draw_frames)
            remaining = a.length*progress
            opacity = a.opacity
            if a.fade_out_frames:
                opacity *= min(1.0, (a.end-frame)/a.fade_out_frames)
            if opacity <= 0:
                continue
            x, y = a.at[0]+anchor.x, a.at[1]+anchor.y
            output.append(f'<g id={quoteattr(a.id)} transform="translate({_fmt(x)} {_fmt(y)})" fill="none" stroke={quoteattr(a.color)} stroke-width="{_fmt(a.stroke_width)}" stroke-linecap="round" stroke-linejoin="round" opacity="{_fmt(opacity)}">')
            for stroke in a.strokes:
                visible_points = stroke.prefix(remaining)
                if visible_points:
                    path = 'M ' + ' L '.join(f'{_fmt(px)} {_fmt(py)}' for px, py in visible_points)
                    output.append(f'<path d="{path}"/>')
                remaining -= stroke.length
                if remaining <= EPS:
                    break
            output.append('</g>')
        output.append('</svg>\n')
        return ''.join(output)


def render_svg(spec: Mapping[str, Any], frame: int, *, mode: str | None = None,
               anchors: Mapping[str, Mapping[str, Any] | Sequence[float]] | None = None) -> str:
    """Convenience API. Compile AnnotationScene once when rendering a sequence."""
    return AnnotationScene.from_dict(spec).render_svg(frame, mode=mode, anchors=anchors)


def _write(svg: str, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.suffix.lower() == '.svg':
        output.write_text(svg, encoding='utf-8')
    elif output.suffix.lower() == '.png':
        try:
            import cairosvg
        except ImportError as exc:
            raise ValueError("PNG export requires CairoSVG in this Python environment; SVG export needs no packages") from exc
        cairosvg.svg2png(bytestring=svg.encode('utf-8'), write_to=str(output))
    else:
        raise ValueError("Output must have an .svg or .png suffix")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spec', type=Path, required=True, help='JSON scene specification')
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--frame', type=int, help='Render one absolute, 0-based frame')
    action.add_argument('--sequence', type=Path, help='Write frame_000000.svg/png, etc., to this folder')
    action.add_argument('--validate', action='store_true', help='Validate schema, glyphs, and 180-second cap')
    parser.add_argument('--output', type=Path, help='Single-frame .svg or .png output')
    parser.add_argument('--mode', choices=['clean', 'annotated'], help='Override spec mode; missing spec mode means clean')
    parser.add_argument('--format', choices=['svg', 'png'], default='svg', help='Sequence output format')
    parser.add_argument('--start', type=int, default=0, help='Sequence first frame, inclusive')
    parser.add_argument('--stop', type=int, help='Sequence last boundary, exclusive; default entire composition')
    args = parser.parse_args(argv)
    try:
        scene = AnnotationScene.from_dict(json.loads(args.spec.read_text(encoding='utf-8')))
        if args.validate:
            print(json.dumps({'width': scene.width, 'height': scene.height, 'fps': str(scene.fps),
                              'frames': scene.frames, 'duration_seconds': float(scene.frames/scene.fps),
                              'mode': args.mode or scene.mode, 'annotations': len(scene.annotations)}))
        elif args.frame is not None:
            if args.output is None:
                raise ValueError('--frame requires --output')
            _write(scene.render_svg(args.frame, mode=args.mode), args.output)
        else:
            if args.output is not None:
                raise ValueError('--output is only for --frame; use --sequence for a directory')
            stop = scene.frames if args.stop is None else args.stop
            _integer(args.start, 'start', 0, scene.frames-1)
            _integer(stop, 'stop', args.start+1, scene.frames)
            for frame in range(args.start, stop):
                _write(scene.render_svg(frame, mode=args.mode), args.sequence / f'frame_{frame:06d}.{args.format}')
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
