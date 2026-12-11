"""Orthographic projection of a penny spinning about a horizontal diameter."""

from functools import cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from manim import Group, ImageMobject, UpdateFromAlphaFunc, VMobject, linear
from PIL import Image


@cache
def face_texture(side):
    assets = Path(__file__).parent / "assets" / "direct_product"
    with Image.open(assets / f"penny-{side}.png") as image:
        image = image.convert("RGBA")
        bounds = image.getchannel("A").point(lambda alpha: 255 if alpha >= 128 else 0).getbbox()
        pixels = np.array(image.crop(bounds).resize((256, 256), Image.Resampling.LANCZOS))
        rgb = pixels[:, :, :3]
        # Separate the faces by brightness even when the coin relief is too small to read.
        rgb[:] = np.rint(0.73 * rgb + 0.27 * 255 if side == "heads" else 0.54 * rgb)
        return pixels


class ProjectedCoin(Group):
    """The front face is selected by its normal after rotation."""

    def __init__(self, bit, center, diameter):
        self.diameter = diameter
        self.bit = bit
        self.rim = VMobject(fill_color="#A45F3D", fill_opacity=1, stroke_width=0)
        self.face = ImageMobject(face_texture("tails"))
        super().__init__(self.rim, self.face)
        self.project(np.asarray(center), bit * pi)

    def project(self, center, angle):
        radius = self.diameter / 2
        half_thickness = self.diameter * (1.52 / 19.05) / 2
        cosine, sine = cos(angle), sin(angle)
        heads_visible = cosine < 0
        y_radius = radius * abs(cosine)
        y_rim = half_thickness * abs(sine)

        # The projected cylinder is the projected disk swept along its axis.
        perimeter = np.linspace(0, 2 * pi, 65)
        x = radius * np.cos(perimeter)
        y = y_radius * np.sin(perimeter)
        y[:33] += y_rim
        y[33:] -= y_rim
        rim = np.column_stack((x, y, np.zeros_like(x))) + center
        self.rim.set_points_as_corners(np.vstack((rim, rim[0])))

        offset = half_thickness * sine * (1 if heads_visible else -1)
        # At grazing incidence the rim is visible and the face has zero area.
        pixels = face_texture("heads" if heads_visible else "tails")
        self.face.pixel_array = pixels.copy()
        self.face.orig_alpha_pixel_array = pixels[:, :, 3]
        self.face.set_opacity(float(abs(cosine) > 1e-4))
        self.face.points = np.array([
            [-radius, y_radius + offset, 0], [radius, y_radius + offset, 0],
            [-radius, -y_radius + offset, 0], [radius, -y_radius + offset, 0],
        ]) + center

    def toss_to(self, bit, *, full_turns=1):
        center = self.get_center()
        start = self.bit * pi
        turn = (2 * full_turns + (bit != self.bit)) * pi

        def toss(coin, alpha):
            lift = np.array([0, 2.1 * coin.diameter * alpha * (1 - alpha), 0])
            coin.project(center + lift, start + alpha * turn)
            if alpha == 1:
                coin.bit = bit

        return UpdateFromAlphaFunc(self, toss, rate_func=linear)
