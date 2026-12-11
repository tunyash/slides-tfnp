"""Manim components for top-down illustrations of vintage logic boards."""

from functools import cache
from pathlib import Path

import cairo
import numpy as np
from PIL import Image, ImageFilter
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Camera,
    CapStyleType,
    Circle,
    ManimColor,
    MathTex,
    RoundedRectangle,
    Text,
    VGroup,
    VMobject,
    interpolate_color,
)


WIRE_COLOR = "#D5A44F"
WIRE_SHADOW = "#5A3426"
SIGNAL_COLOR = "#FFEA92"
PIN_COLOR = "#D8AA60"

PHOTO_DIR = Path(__file__).resolve().parent / "assets" / "direct_product"
# Unlettered areas of the U.S. Mint photos. Each entry gives the source, crop,
# tile size in Manim units, and opacity of highlights and shadows.
PHOTO_GRAIN = {
    "copper": ("penny-tails.png", (246, 500, 501, 565), (1.25, 0.32), 0.18, 0.27),
    "package": ("penny-heads.png", (564, 246, 702, 489), (0.78, 1.37), 0.09, 0.16),
}


@cache
def _photo_grain(material):
    name, crop, *_ = PHOTO_GRAIN[material]
    with Image.open(PHOTO_DIR / name) as photo:
        patch = photo.crop(crop).convert("L")
    # Remove lighting and preserve the spatial detail of the photographed surface.
    detail = np.asarray(patch, dtype=float) - np.asarray(patch.filter(ImageFilter.GaussianBlur(6)))
    scale = max(1, np.percentile(np.abs(detail), 95))
    return np.clip(detail / scale, -1, 1)


@cache
def _texture_surface(material, opacity_step):
    grain = _photo_grain(material)
    *_, highlight, shadow = PHOTO_GRAIN[material]
    alpha = np.abs(grain) * np.where(grain > 0, highlight, shadow) * (opacity_step / 16)
    pixels = np.empty((*grain.shape, 4), dtype=np.uint8)
    pixels[..., 3] = np.rint(alpha * 255)
    # Cairo's ARGB32 stores premultiplied channels in native byte order.
    pixels[..., :3] = np.where(grain > 0, pixels[..., 3], 0)[..., None]
    height, width = grain.shape
    return cairo.ImageSurface.create_for_data(pixels, cairo.FORMAT_ARGB32, width, height)


class CircuitCamera(Camera):
    """Clip photographic grain to the original animated fills and trace strokes."""

    def _texture_pattern(self, vmobject, material, opacity):
        # Share a small set of surfaces during fades, including fully opaque ones.
        opacity_step = round(opacity * 16)
        if not opacity_step:
            return None
        surface = _texture_surface(material, opacity_step)
        _, _, (tile_width, tile_height), _, _ = PHOTO_GRAIN[material]
        sx = surface.get_width() / tile_width
        sy = -surface.get_height() / tile_height
        x, y, _ = vmobject.get_start()
        pattern = cairo.SurfacePattern(surface)
        pattern.set_extend(cairo.Extend.REFLECT)
        pattern.set_filter(cairo.Filter.BILINEAR)
        pattern.set_matrix(cairo.Matrix(sx, 0, 0, sy, -sx * x, -sy * y))
        return pattern

    def apply_fill(self, ctx, vmobject):
        super().apply_fill(ctx, vmobject)
        material = getattr(vmobject, "fill_texture", None)
        if material:
            pattern = self._texture_pattern(vmobject, material, vmobject.get_fill_opacity())
            if pattern is not None:
                ctx.set_source(pattern)
                ctx.fill_preserve()
        return self

    def apply_stroke(self, ctx, vmobject, background=False):
        super().apply_stroke(ctx, vmobject, background=background)
        material = getattr(vmobject, "stroke_texture", None)
        if material and not background and vmobject.get_stroke_width():
            pattern = self._texture_pattern(vmobject, material, vmobject.get_stroke_opacity())
            if pattern is not None:
                ctx.set_source(pattern)
                ctx.stroke_preserve()
        return self


def _plate(width, height, radius, fill, edge=None, stroke_width=1):
    return RoundedRectangle(
        width=width, height=height, corner_radius=radius,
        fill_color=fill, fill_opacity=1, stroke_color=edge or fill,
        stroke_width=stroke_width,
    )


class CircuitBoard(VGroup):
    """An amber laminate board with an etched border and plated holes."""

    def __init__(self, width, height):
        shadow = _plate(width + 0.06, height + 0.03, 0.13, "#423222", stroke_width=0)
        shadow.shift(DOWN * 0.083 + RIGHT * 0.037).set_fill(opacity=0.19)
        edge = _plate(width, height, 0.09, "#68422D", "#503324").shift(DOWN * 0.048)
        face = _plate(width, height, 0.09, "#B88358", "#815134", stroke_width=1.4)
        face.set_sheen_direction(UP + LEFT * 0.4)
        face.set_fill(["#99643F", "#B88358", "#CEA079"])
        rail = _plate(width - 0.14, height - 0.14, 0.055, "#B88358", "#FFE3A2")
        rail.set_fill(opacity=0).set_stroke(width=0.85, opacity=0.6)

        grain = VGroup()
        rng = np.random.default_rng(1974)
        for color, opacity in (("#70432E", 0.29), ("#FFE1B5", 0.36)):
            flecks = VMobject(cap_style=CapStyleType.ROUND).set_stroke(color, 0.62, opacity)
            for x, y, length in rng.uniform(-1, 1, (200, 3)):
                point = np.array([x * (width / 2 - 0.17), y * (height / 2 - 0.12), 0])
                flecks.start_new_path(point)
                flecks.add_line_to(point + RIGHT * (0.016 + length * 0.011) + UP * 0.003)
            grain.add(flecks)

        holes = VGroup(*[
            Circle(
                radius=0.043, fill_color="#60422B", fill_opacity=1,
                stroke_color=PIN_COLOR, stroke_width=1.5,
            ).move_to((x, y, 0))
            for x in (-width / 2 + 0.15, width / 2 - 0.15)
            for y in (-height / 2 + 0.15, height / 2 - 0.15)
        ])
        vias = VGroup(*[
            Circle(radius=0.015, fill_color="#885F3C", fill_opacity=1,
                   stroke_color="#E2BA79", stroke_width=0.7).move_to((x, y, 0))
            for x in (-width / 2 + 0.15, width / 2 - 0.15)
            for y in np.linspace(-height / 2 + 0.34, height / 2 - 0.34, 7)
        ])
        super().__init__(shadow, edge, face, grain, rail, holes, vias)
        self.face = face


class Terminal(Circle):
    """A flat copper pad at a trace endpoint or junction."""

    def __init__(self, position, radius=0.050, *, color=PIN_COLOR):
        super().__init__(
            radius=radius, fill_color=color, fill_opacity=1,
            stroke_color="#875B31", stroke_width=0.8,
        )
        self.fill_texture = "copper"
        self.move_to(position)


def _package_outline(width, height):
    """Chamfered corners and the semicircular orientation notch of a DIP."""
    x, y = width / 2, height / 2
    bevel = min(0.049, height * 0.13)
    notch = min(0.088, height * 0.21)
    shell = VMobject()
    shell.set_points_as_corners([
        (-x + bevel, y, 0), (x - bevel, y, 0), (x, y - bevel, 0),
        (x, -y + bevel, 0), (x - bevel, -y, 0), (-x + bevel, -y, 0),
        (-x, -y + bevel, 0), (-x, -notch, 0),
    ])
    shell.add_cubic_bezier_curve_to(
        (-x + notch * 4 / 3, -notch, 0), (-x + notch * 4 / 3, notch, 0), (-x, notch, 0),
    )
    shell.add_line_to(np.array([-x, y - bevel, 0]))
    shell.close_path()
    return shell


class Chip(VGroup):
    """A notched package with one flat pad per input and output."""

    def __init__(
        self, label, width=0.54, height=0.29, *,
        inputs=(-0.18, 0.18), outputs=(0,), color="#343741", label_size=15, math_label=False,
    ):
        depth = min(0.083, height * 0.19)
        pad_length = min(0.13, height * 0.34)
        pad_width = min(0.13, width * 0.18)
        color = ManimColor(color)
        dark = interpolate_color(color, ManimColor("#101114"), 0.84)
        bevel = interpolate_color(color, ManimColor("#8993AA"), 0.50)
        outline = _package_outline(width, height)
        skirt = outline.copy().set_fill(dark, opacity=1).set_stroke("#151417", 1.4)
        skirt.shift(DOWN * depth + RIGHT * 0.012)
        shadow = skirt.copy().shift(DOWN * 0.018 + RIGHT * 0.019)
        shadow.set_fill("#42291C", opacity=0.40).set_stroke(width=0)
        face = outline.set_stroke("#25242A", 1.3).set_sheen_direction(UP + LEFT * 0.36)
        face.set_fill([dark, color, bevel], opacity=1)
        face.fill_texture = "package"
        inset = _package_outline(width - 0.041, height - 0.035)
        inset.set_stroke(bevel, 0.85, opacity=0.68)
        index_dot = Circle(
            radius=min(0.028, height * 0.064), stroke_color=bevel, stroke_width=0.8,
            fill_color=dark, fill_opacity=1,
        ).move_to((-width / 2 + min(0.15, width * 0.20), height * 0.27, 0))
        if math_label:
            marking = MathTex(label, font_size=label_size, color="#EEE6CB")
        else:
            marking = Text(
                label, font="monospace", font_size=label_size, color="#EEE6CB",
                weight="SEMIBOLD",
            )
        if marking.width > width * 0.68:
            marking.scale_to_fit_width(width * 0.68)
        label_height = height * (0.66 if math_label else 0.55)
        if marking.height > label_height:
            marking.scale_to_fit_height(label_height)
        marking.move_to(face)

        input_contacts, output_contacts = VGroup(), VGroup()
        for offsets, contacts, y in (
            (inputs, input_contacts, (height + pad_length) / 2),
            (outputs, output_contacts, -(height + pad_length) / 2 - depth),
        ):
            for x in offsets:
                pad = _plate(pad_width, pad_length + 0.018, 0.012, PIN_COLOR, "#875B31", 0.8)
                pad.fill_texture = "copper"
                contacts.add(pad.move_to((x, y, 0)))

        super().__init__(shadow, input_contacts, output_contacts, skirt, face, inset,
                         index_dot, marking)
        self.face = face
        self.input_contacts = input_contacts
        self.output_contacts = output_contacts

    def input_pin(self, index=0):
        return self.input_contacts[index].get_center()

    def output_pin(self, index=0):
        return self.output_contacts[index].get_center()


class Wire(VGroup):
    """A gold board trace, drawn from its start to its end.

    Pass two points for 45-degree routing with vertical approaches. Use
    intermediate waypoints for manually routed traces with clipped corners,
    or pass two cubic controls for a curved lead.
    """

    def __init__(
        self, *points, controls=None, color=WIRE_COLOR, width=5.0, radius=0.09,
        start_terminal=False, end_terminal=False,
    ):
        self.radius = radius
        self.shadow = VMobject(cap_style=CapStyleType.ROUND).set_stroke(WIRE_SHADOW, width + 2, 0.35)
        self.glow = VMobject(cap_style=CapStyleType.ROUND).set_stroke(SIGNAL_COLOR, width + 8, 0)
        self.edge = VMobject(cap_style=CapStyleType.ROUND).set_stroke(width=width + 1.10)
        self.conductor = VMobject(cap_style=CapStyleType.ROUND).set_stroke(width=width)
        self.conductor.stroke_texture = "copper"
        self.highlight = VMobject(cap_style=CapStyleType.ROUND).set_stroke(width=width * 0.35)
        self.start_terminal = Terminal((0, 0, 0)) if start_terminal else None
        self.end_terminal = Terminal((0, 0, 0)) if end_terminal else None
        super().__init__(self.shadow, self.glow, self.edge, self.conductor, self.highlight)
        self.add(*(contact for contact in (self.start_terminal, self.end_terminal) if contact is not None))
        self.set_route(*points, controls=controls)
        self.set_signal_color(color)

    def set_signal_color(self, color, *, glow=0):
        color = ManimColor(color)
        self.glow.set_stroke(color, opacity=glow)
        self.edge.set_stroke(interpolate_color(color, ManimColor("#59321B"), 0.72))
        self.conductor.set_stroke(color)
        self.highlight.set_stroke(interpolate_color(color, ManimColor("#FFF5D1"), 0.67))
        return self

    def activate(self):
        """Brighten the gold trace as the signal passes through it."""
        return self.set_signal_color(SIGNAL_COLOR, glow=0.38)

    def set_route(self, *points, controls=None):
        if len(points) < 2 or (controls is not None and len(points) != 2):
            raise ValueError("A wire needs two endpoints, with either waypoints or cubic controls.")
        start, *waypoints, end = map(lambda point: np.asarray(point, dtype=float), points)
        path = self.conductor
        path.clear_points()
        path.start_new_path(start)
        if controls is not None:
            path.add_cubic_bezier_curve_to(*map(np.asarray, controls), end)
        elif waypoints:
            vertices = [start, *waypoints, end]
            for previous, corner, following in zip(vertices, vertices[1:], vertices[2:]):
                incoming, outgoing = previous - corner, following - corner
                reach = min(self.radius, np.linalg.norm(incoming) * 0.45, np.linalg.norm(outgoing) * 0.45)
                if reach == 0:
                    continue
                before = corner + incoming * reach / np.linalg.norm(incoming)
                after = corner + outgoing * reach / np.linalg.norm(outgoing)
                path.add_line_to(before)
                path.add_line_to(after)
            path.add_line_to(end)
        else:
            dx, dy, _ = end - start
            if abs(dx) < 1e-7 or abs(dy) < 1e-7:
                path.add_line_to(end)
            else:
                bend = min(abs(dx), abs(dy) * 0.62) / 2
                x_step, y_step = np.sign(dx) * bend, np.sign(dy) * bend
                y_mid = (start[1] + end[1]) / 2
                vertices = [
                    start, (start[0], y_mid - y_step, start[2]),
                    (start[0] + x_step, y_mid, start[2]),
                ]
                if abs(dx) > 2 * bend:
                    vertices.append((end[0] - x_step, y_mid, end[2]))
                vertices.extend(((end[0], y_mid + y_step, end[2]), end))
                path.set_points_as_corners(vertices)
        self.edge.set_points(path.points.copy())
        self.glow.set_points(path.points.copy())
        self.shadow.set_points(path.points.copy()).shift(DOWN * 0.016 + RIGHT * 0.011)
        self.highlight.set_points(path.points.copy()).shift(UP * 0.006 + LEFT * 0.005)
        if self.start_terminal is not None:
            self.start_terminal.move_to(start)
        if self.end_terminal is not None:
            self.end_terminal.move_to(end)
        return self

    def get_start(self):
        return self.conductor.get_start()

    def get_end(self):
        return self.conductor.get_end()

    def point_from_proportion(self, alpha):
        return self.conductor.point_from_proportion(alpha)

    def point_at_height(self, y):
        """Locate a label on a route whose height changes monotonically."""
        start, end = self.get_start(), self.get_end()
        if y == start[1]:
            return start
        if y == end[1]:
            return end
        if not min(start[1], end[1]) <= y <= max(start[1], end[1]):
            raise ValueError("Height is outside the wire's endpoint range.")
        lower, upper = 0.0, 1.0
        descending = start[1] > end[1]
        for _ in range(18):
            middle = (lower + upper) / 2
            if (self.point_from_proportion(middle)[1] > y) == descending:
                lower = middle
            else:
                upper = middle
        return self.point_from_proportion((lower + upper) / 2)
