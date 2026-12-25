#!/usr/bin/env python3
"""Deterministic SVG logo generator for OpenRackSupply in the OpenVVVF style.

Typesets with Saira 900 Italic using OpenVVVF's wordmark metrics (tracking,
extra lean, and slanted underline) and bakes glyph outlines into SVG
<path>/<polygon> elements, so viewing the SVGs does not require a font.

Requires fonttools (pip install fonttools). Uses the vendored Saira font
(SIL Open Font License) next to this script.

Coordinate convention: y increases downward and baseline is y = 0, matching
the font's descender positions (positive values below the baseline).

Usage:
    python generate_logos.py [--outdir OUTPUT_DIR]
"""
import argparse
import math
from dataclasses import dataclass
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SCRIPT_DIR = Path(__file__).resolve().parent
FONT_PATH = SCRIPT_DIR / "Saira-Italic-900.ttf"

ITALIC_ANGLE_DEG = 12.0       # Saira italic design angle
EXTRA_LEAN_SHEAR = 0.15       # OpenVVVF wordmark's extra lean on top of the italic angle
LEAN_SLOPE = math.tan(math.radians(ITALIC_ANGLE_DEG)) + EXTRA_LEAN_SHEAR  # rightward dx per unit of upward rise
TRACKING_EM = -0.035          # letter tracking in em
TRACKING_AFTER_FIRST_EM = -0.03  # extra tightening after the first character
MARGIN_RATIO = 0.012          # outer padding as fraction of logo width

DESCENDER_GAP_PAD = 0.012 * 4815.0  # gap padding around descenders, in font units
TAIL_CURVE_TOP_Y = 50.0       # y-down position where y's tail begins curving inward
BAR_HEIGHT_RATIO = 0.75       # underline height relative to (descender bottom - TAIL_CURVE_TOP_Y)

DEFAULT_WIDTH_PX = 2000
COLORS = (
    ("white", "#FFFFFF"),
    ("purple", "#81469e"),
)
# (internal logo style key, text, output filename stem)
LOGO_STYLES = (
    ("ors", "ORS", "openracksupply-logo-short"),
    ("opcs", "OPCS", "opcs-logo"),
    ("openracksupply", "OpenRackSupply", "openracksupply-logo"),
)
LOGO_TEXT = {style: text for style, text, _ in LOGO_STYLES}


def format_number(value):
    text = f"{value:.2f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def linspace(start, stop, count):
    step = (stop - start) / (count - 1)
    return [start + i * step for i in range(count)]


def fit_line_x_of_y(ys, xs):
    """Least-squares fit for x = slope * y + intercept; returns (slope, intercept)."""
    mean_y = sum(ys) / len(ys)
    mean_x = sum(xs) / len(xs)
    variance = sum((y - mean_y) ** 2 for y in ys)
    slope = sum((y - mean_y) * (x - mean_x) for y, x in zip(ys, xs)) / variance
    return slope, mean_x - slope * mean_y


def make_bar_polygon(left_bottom_x, right_bottom_x, top_y, bottom_y):
    """Parallelogram bar leaning right at the top with slope LEAN_SLOPE."""
    top_shift = LEAN_SLOPE * (bottom_y - top_y)
    return [
        (left_bottom_x + top_shift, top_y),
        (right_bottom_x + top_shift, top_y),
        (right_bottom_x, bottom_y),
        (left_bottom_x, bottom_y),
    ]


@dataclass(frozen=True)
class PlacedGlyph:
    char: str
    glyph: object
    x_offset: float

    def matrix(self, translate_x=0.0, translate_y=0.0):
        # font units (y-up) -> layout units (y-down, baseline at 0) with extra lean
        return Transform(1, 0, EXTRA_LEAN_SHEAR, -1,
                         self.x_offset + translate_x, translate_y)


@dataclass(frozen=True)
class TextLayout:
    placed_glyphs: tuple
    min_x: float
    min_y: float
    max_x: float
    max_y: float
    o_left_slope: float      # dx/dy of O's straight left contour
    o_left_intercept: float  # x = o_left_slope * y + o_left_intercept
    rightmost_x: float
    rightmost_y: float


class LogoGenerator:
    def __init__(self, font_path):
        self.font = TTFont(str(font_path))
        self.glyph_set = self.font.getGlyphSet()
        self.char_map = self.font.getBestCmap()
        self.units_per_em = self.font["head"].unitsPerEm

        bounds_pen = BoundsPen(self.glyph_set)
        self.glyph_set[self.char_map[ord("p")]].draw(bounds_pen)
        self.p_descender_bottom = -bounds_pen.bounds[1]
        self.underline_height = (
            (self.p_descender_bottom - TAIL_CURVE_TOP_Y) * BAR_HEIGHT_RATIO
        )

    def sample_contours(self, glyph, matrix, steps=32):
        """Flatten a transformed glyph into closed polylines of (x, y) points."""
        recording = RecordingPen()
        glyph.draw(TransformPen(recording, matrix))

        contours = []
        points = []
        current = None

        for op, args in recording.value:
            if op == "moveTo":
                if points:
                    contours.append(points)
                current = args[0]
                points = [current]
            elif op == "lineTo":
                current = args[0]
                points.append(current)
            elif op == "qCurveTo":
                ctrl = list(args)
                if ctrl[-1] is None:
                    ctrl[-1] = current
                off_curves, end = ctrl[:-1], ctrl[-1]
                quads = []
                if len(off_curves) == 1:
                    quads = [(current, off_curves[0], end)]
                else:
                    seg_start = current
                    for j, ctrl_pt in enumerate(off_curves):
                        if j + 1 < len(off_curves):
                            next_ctrl = off_curves[j + 1]
                            midpoint = ((ctrl_pt[0] + next_ctrl[0]) / 2,
                                        (ctrl_pt[1] + next_ctrl[1]) / 2)
                            quads.append((seg_start, ctrl_pt, midpoint))
                            seg_start = midpoint
                        else:
                            quads.append((seg_start, ctrl_pt, end))
                for p0, p1, p2 in quads:
                    for k in range(steps):
                        t = k / steps
                        u = 1 - t
                        points.append((
                            u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                            u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
                        ))
                points.append(end)
                current = end
            elif op == "curveTo":
                p0 = current
                p1, p2, p3 = args

                def cubic_point(t):
                    u = 1 - t
                    return (
                        u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                        u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1],
                    )

                for k in range(steps):
                    points.append(cubic_point(k / steps))
                current = p3
                points.append(current)
        if points:
            contours.append(points)
        return contours

    def horizontal_crossings(self, glyph, matrix, y_position):
        """Sorted x positions where a horizontal line crosses the glyph outline."""
        crossings = []

        def intersect_segment(p0, p1):
            if (p0[1] <= y_position < p1[1]) or (p1[1] <= y_position < p0[1]):
                t = (y_position - p0[1]) / (p1[1] - p0[1])
                crossings.append(p0[0] + t * (p1[0] - p0[0]))

        for contour in self.sample_contours(glyph, matrix, steps=32):
            closed = contour + [contour[0]] if contour[0] != contour[-1] else contour
            for p0, p1 in zip(closed, closed[1:]):
                intersect_segment(p0, p1)
        return sorted(crossings)

    def rightmost_point(self, placed_glyphs):
        """Rightmost sampled outline point, keeping the first (topmost) at max x."""
        best_x, best_y = -math.inf, 0.0
        for item in placed_glyphs:
            for contour in self.sample_contours(item.glyph, item.matrix(), steps=20):
                for x, y in contour:
                    if x > best_x:
                        best_x, best_y = x, y
        return best_x, best_y

    def layout_text(self, text):
        placed = []
        x_offset = 0.0
        for i, char in enumerate(text):
            glyph = self.glyph_set[self.char_map[ord(char)]]
            placed.append(PlacedGlyph(char, glyph, x_offset))
            tracking_em = TRACKING_EM + (TRACKING_AFTER_FIRST_EM if i == 0 else 0.0)
            x_offset += glyph.width + tracking_em * self.units_per_em

        bounds = []
        for item in placed:
            bounds_pen = BoundsPen(self.glyph_set)
            item.glyph.draw(TransformPen(bounds_pen, item.matrix()))
            bounds.append(bounds_pen.bounds)

        min_x = min(b[0] for b in bounds)
        min_y = min(b[1] for b in bounds)
        max_x = max(b[2] for b in bounds)
        max_y = max(b[3] for b in bounds)

        # Fit O's straight left contour segment (x as a function of y) for bar alignment
        o_item = placed[0]
        sample_ys = linspace(-450, -180, 60)
        sample_xs = [min(self.horizontal_crossings(o_item.glyph, o_item.matrix(), y))
                     for y in sample_ys]
        o_slope, o_intercept = fit_line_x_of_y(sample_ys, sample_xs)

        rightmost_x, rightmost_y = self.rightmost_point(placed)

        return TextLayout(
            placed_glyphs=tuple(placed),
            min_x=min_x, min_y=min_y, max_x=max_x, max_y=max_y,
            o_left_slope=o_slope, o_left_intercept=o_intercept,
            rightmost_x=rightmost_x, rightmost_y=rightmost_y,
        )

    def build_text_path_d(self, layout, translate_x, translate_y):
        path_parts = []
        for item in layout.placed_glyphs:
            pen = SVGPathPen(self.glyph_set, ntos=format_number)
            item.glyph.draw(TransformPen(pen, item.matrix(translate_x, translate_y)))
            path_parts.append(pen.getCommands())
        return " ".join(path_parts)

    def compute_descender_gaps(self, layout, bar_bottom_y, scan_top_y, scan_bottom_y):
        """Gap (left_x, right_x) at bar_bottom_y that clears each descender over [scan_top_y, scan_bottom_y]."""
        gaps = []
        for item in layout.placed_glyphs:
            if item.char in ("p", "y"):
                matrix = item.matrix()
                left_lines = []
                right_lines = []
                for y in linspace(scan_top_y, scan_bottom_y, 80):
                    xs = self.horizontal_crossings(item.glyph, matrix, y)
                    if xs:
                        # A gap edge parallel to LEAN_SLOPE passing through x_bot at y=bar_bottom_y
                        # satisfies x_bot = x(y) + LEAN_SLOPE * (y - bar_bottom_y).
                        left_lines.append(min(xs) + LEAN_SLOPE * (y - bar_bottom_y))
                        right_lines.append(max(xs) + LEAN_SLOPE * (y - bar_bottom_y))
                gaps.append((min(left_lines) - DESCENDER_GAP_PAD,
                             max(right_lines) + DESCENDER_GAP_PAD))
        return gaps

    def build_underline_bars(self, style, layout):
        bottom_y = self.p_descender_bottom
        top_y = bottom_y - self.underline_height
        left_end_x = layout.o_left_slope * bottom_y + layout.o_left_intercept

        if style in ("ors", "opcs"):
            right_end_x = layout.rightmost_x - LEAN_SLOPE * (bottom_y - layout.rightmost_y)
            return [make_bar_polygon(left_end_x, right_end_x, top_y, bottom_y)]

        # Full logo: break the underline around each p and y descender, and
        # stop at y's break (no underline continuing past y's tail).
        gaps = self.compute_descender_gaps(layout, bottom_y, top_y, bottom_y - 1.0)
        bars = []
        segment_start_x = left_end_x
        for gap_left_x, gap_right_x in gaps:
            if gap_left_x > segment_start_x:
                bars.append(make_bar_polygon(segment_start_x, gap_left_x, top_y, bottom_y))
            segment_start_x = gap_right_x
        return bars

    def build_svg(self, style, color, width=DEFAULT_WIDTH_PX):
        if style not in LOGO_TEXT:
            raise ValueError(f"unknown logo style: {style}")
        text = LOGO_TEXT[style]
        layout = self.layout_text(text)
        bars = self.build_underline_bars(style, layout)

        bar_xs = [p[0] for bar in bars for p in bar]
        bar_ys = [p[1] for bar in bars for p in bar]
        min_x = min([layout.min_x] + bar_xs)
        max_x = max([layout.max_x] + bar_xs)
        min_y = min([layout.min_y] + bar_ys)
        max_y = max([layout.max_y] + bar_ys)

        pad = (max_x - min_x) * MARGIN_RATIO
        view_width = max_x - min_x + 2 * pad
        view_height = max_y - min_y + 2 * pad
        height = width * view_height / view_width

        path_d = self.build_text_path_d(layout, -(min_x - pad), -(min_y - pad))
        lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height:.2f}" viewBox="0 0 {view_width:.2f} {view_height:.2f}">',
            f'  <path d="{path_d}" fill="{color}"/>',
        ]
        for bar in bars:
            points = " ".join(f"{x - min_x + pad:.2f},{y - min_y + pad:.2f}" for x, y in bar)
            lines.append(f'  <polygon points="{points}" fill="{color}"/>')
        lines.append("</svg>")
        return "\n".join(lines) + "\n"

    def generate_all(self, outdir):
        outdir = Path(outdir)
        outdir.mkdir(parents=True, exist_ok=True)
        written = []
        for style, _, filename_stem in LOGO_STYLES:
            for color_suffix, color_hex in COLORS:
                path = outdir / f"{filename_stem}-{color_suffix}.svg"
                path.write_text(self.build_svg(style, color_hex), encoding="utf-8")
                written.append(path)
        return written


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", default=str(SCRIPT_DIR),
                        help="output directory (default: script directory)")
    args = parser.parse_args()

    generator = LogoGenerator(FONT_PATH)
    for path in generator.generate_all(args.outdir):
        print("wrote", path)


if __name__ == "__main__":
    main()
