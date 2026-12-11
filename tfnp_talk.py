from hashlib import sha256
from pathlib import Path
from random import Random
from string import ascii_uppercase

import numpy as np
from manim import (
    BLACK,
    DR,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    ArcBetweenPoints,
    Arrow,
    Circle,
    Create as Draw,
    CubicBezier,
    DashedLine,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    Group,
    ImageMobject,
    LaggedStart,
    Line,
    MathTex,
    Matrix,
    PI,
    Polygon,
    ReplacementTransform,
    Rectangle,
    Restore,
    Rotate,
    RoundedRectangle,
    Succession,
    SurroundingRectangle,
    Tex,
    TexTemplate,
    Transform,
    TransformFromCopy,
    VGroup,
    VMobject,
    Wait,
    config,
    linear,
    normalize,
)
from manim_slides import Slide
from shapely.geometry import MultiLineString, MultiPoint

from physical_circuits import Chip, CircuitBoard, CircuitCamera, Terminal, Wire
from projected_coin import ProjectedCoin


PORTRAITS = Path(__file__).resolve().parent / "assets" / "authors"
WITNESS_COLOR = "#11665D"
EDGE_COLOR = "#68747E"
QUESTION_COLOR = "#B62222"
IO_COLOR = "#74459B"
PUBLIC_KEY_COLOR = "#1D6698"
FACTOR_REDUCTION_COLOR = "#956419"
ROMANTICA_COLOR = "#C32373"
ORACLE_COLOR = IO_COLOR
ORACLE_ADDRESS_WIDTH = 5
ORACLE_BITS = tuple(map(int, "11011011100101100010111001101001"))

AUTHORS = (
    ("Noah Fleming", "noah-fleming", "https://simons.berkeley.edu/people/noah-fleming"),
    ("Mika Göös", "mika-goos", "https://people.epfl.ch/318509?lang=en"),
    ("Ziyi Guan", "ziyi-guan", None),
    ("Oliver Korten", "oliver-korten", "https://www.ias.edu/scholars/oliver-korten"),
    (
        "Daniel Mitropolsky",
        "daniel-mitropolsky",
        "https://engineering.tufts.edu/news-events/news/daniel-mitropolsky-joins-department-computer-science",
    ),
    (
        "Toniann Pitassi",
        "toniann-pitassi",
        "https://datascience.columbia.edu/people/toniann-pitassi",
    ),
    ("Artur Riazanov", "artur-riazanov", "https://tunyash.github.io/"),
    ("Dmitry Sokolov", "dmitry-sokolov", "https://logic.pdmi.ras.ru/~sokolov/"),
    ("Tianqi Yang", "tianqi-yang", "https://simons.berkeley.edu/people/tianqi-yang"),
    ("Weiqiang Yuan", "weiqiang-yuan", "https://wwwaltzzz.github.io/"),
)


def sink_diagram():
    source = Dot((-0.76, 0, 0), radius=0.065, color=EDGE_COLOR)
    top = Dot((-0.04, 0.33, 0), radius=0.065, color=EDGE_COLOR)
    bottom = Dot((-0.04, -0.33, 0), radius=0.065, color=EDGE_COLOR)
    sink = Dot((0.76, 0, 0), radius=0.105, color=WITNESS_COLOR)
    edges = VGroup(*[
        Arrow(
            start.get_center(), end.get_center(), buff=0.11, tip_length=0.13,
            stroke_width=2.2, color=EDGE_COLOR,
        )
        for start, end in ((source, top), (source, bottom), (top, sink), (bottom, sink))
    ])
    return VGroup(edges, source, top, bottom, sink)


def odd_degree_diagram():
    nodes = VGroup(
        Dot((-0.74, -0.18, 0), radius=0.1, color=WITNESS_COLOR)
        .set_fill(opacity=0).set_stroke(width=2.3),
        Dot((-0.26, 0.24, 0), radius=0.065, color=EDGE_COLOR),
        Dot((0.26, -0.24, 0), radius=0.065, color=EDGE_COLOR),
        Dot((0.74, 0.18, 0), radius=0.1, color=WITNESS_COLOR),
    )
    edges = VGroup(*[
        Line(
            start.get_center(), end.get_center(), buff=0.095,
            stroke_width=2.2, color=EDGE_COLOR,
        )
        for start, end in zip(nodes, nodes[1:])
    ])
    return VGroup(edges, nodes)


def collision_diagram():
    inputs = VGroup(*[
        Dot((-0.65, y, 0), radius=0.067, color=color)
        for y, color in ((0.38, WITNESS_COLOR), (0, WITNESS_COLOR), (-0.38, EDGE_COLOR))
    ])
    outputs = VGroup(
        Dot((0.65, 0.23, 0), radius=0.09, color=WITNESS_COLOR),
        Dot((0.65, -0.23, 0), radius=0.067, color=EDGE_COLOR),
    )
    edges = VGroup(*[
        Arrow(
            start.get_center(), end.get_center(), buff=0.10, tip_length=0.13,
            stroke_width=2.2, color=start.get_color(),
        )
        for start, end in zip(inputs, (outputs[0], outputs[0], outputs[1]))
    ])
    return VGroup(edges, inputs, outputs)


def equilibrium_diagram():
    # Matching pennies has a uniform equilibrium for both players.
    payoffs = Matrix(
        [["(1,-1)", "(-1,1)"], ["(-1,1)", "(1,-1)"]],
        h_buff=0.69,
        v_buff=0.36,
        bracket_h_buff=0.06,
        bracket_v_buff=0.05,
        element_to_mobject_config={"font_size": 19},
    ).set_color(BLACK)
    half = MathTex(r"\tfrac12", font_size=20, color=WITNESS_COLOR)
    column_mix = VGroup(*[
        half.copy().next_to(column, UP, buff=0.13)
        for column in payoffs.get_columns()
    ])
    row_mix = VGroup(*[
        half.copy().next_to(payoffs, LEFT, buff=0.10).match_y(row)
        for row in payoffs.get_rows()
    ])
    return VGroup(payoffs, column_mix, row_mix)


def class_badge(name):
    background = RoundedRectangle(
        width=1.09, height=0.43, corner_radius=0.09,
        stroke_width=0, fill_color="#E6E6E6", fill_opacity=1,
    )
    label = Tex(name, font_size=22, color=BLACK).move_to(background)
    return VGroup(background, label)


def search_examples():
    examples = (
        ("PLS", r"\text{ nonempty DAG}", r"\text{ a sink}", sink_diagram()),
        (
            "PPA",
            r"\text{ graph with an odd-degree node}",
            r"\text{ another odd-degree node}",
            odd_degree_diagram(),
        ),
        ("PPP", r"\text{ mapping }[n]\to[n-1]", r"\text{ a collision}", collision_diagram()),
        (
            "PPAD",
            r"\text{ finite two-player game}",
            r"\text{ a mixed Nash equilibrium}",
            equilibrium_diagram(),
        ),
        (
            "FACTOR",
            r"\text{ composite number }n",
            r"p,q>1\text{ such that }p\cdot q=n",
            None,
        ),
    )
    for index, (class_name, instance, witness, diagram) in enumerate(examples):
        y = 1.78 - index * 1.19
        badge = class_badge(class_name).move_to((0.39, y, 0))
        premise = MathTex(r"\forall\," + instance, font_size=24, color=BLACK)
        conclusion = MathTex(r"\exists\," + witness, font_size=24, color=WITNESS_COLOR)
        labels = VGroup(premise, conclusion).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        labels.move_to((1.12, y, 0), aligned_edge=LEFT)
        if diagram is not None:
            diagram.move_to((5.91, y, 0))
        yield class_name, badge, labels, diagram


def ppp_circuit(row_spacing=0.53, *, top_spacing=None, column_spacing=1, left_padding=0):
    if top_spacing is None:
        top_spacing = row_spacing
    body = CircuitBoard(
        width=3.55 * column_spacing + left_padding,
        height=top_spacing + row_spacing + 1.19,
    ).shift((-left_padding / 2, (top_spacing - row_spacing) / 2 - 0.035, 0))
    gate_layout = (
        (r"\land", -1.23, top_spacing), (r"\lor", -0.41, top_spacing),
        (r"\oplus", 0.41, top_spacing), (r"\land", 1.23, top_spacing),
        (r"\lor", -0.95, 0), (r"\land", 0, 0), (r"\oplus", 0.95, 0),
        (r"\oplus", -0.95, -row_spacing), (r"\lor", 0, -row_spacing),
        ("NOT", 0.95, -row_spacing),
    )
    gates = VGroup(*[
        Chip(
            label, width=0.46, height=0.21, label_size=24,
            inputs=(0,) if label == "NOT" else (-0.14, 0.14), math_label=label != "NOT",
        )
        .shift((x * column_spacing, y, 0))
        for label, x, y in gate_layout
    ])

    input_wires = VGroup(*[
        Wire(port + UP * 0.25, port, width=3.6, start_terminal=True)
        for gate in gates[:4]
        for port in (gate.input_pin(0), gate.input_pin(1))
    ])
    top_connections = (
        (0, 4, 0), (1, 4, 1), (1, 5, 0),
        (2, 5, 1), (2, 6, 0), (3, 6, 1),
    )
    bottom_connections = (
        (4, 7, 0), (5, 7, 1), (5, 8, 0), (6, 8, 1), (6, 9, 0),
    )
    top_wires, bottom_wires = (
        VGroup(*[
            Wire(gates[source].output_pin(), gates[target].input_pin(pin), width=3.6)
            for source, target, pin in connections
        ])
        for connections in (top_connections, bottom_connections)
    )
    output_wires = VGroup(*[
        Wire(port, port + DOWN * 0.29, width=3.6, end_terminal=True)
        for port in (gate.output_pin() for gate in gates[7:])
    ])
    wires = VGroup(input_wires, top_wires, bottom_wires, output_wires)
    inputs = MathTex("[n]", font_size=27, color=BLACK).next_to(body.face, UP, buff=0.08)
    outputs = MathTex("[n-1]", font_size=27, color=BLACK).next_to(body, DOWN, buff=0.08)
    given = Tex("given", font_size=26, color=BLACK).next_to(body, LEFT, buff=0.22)
    name = MathTex("C", font_size=31, color=WITNESS_COLOR).next_to(body, RIGHT, buff=0.22)
    return VGroup(body, wires, gates, inputs, outputs, given, name)


def oracle_coin_row():
    pitch = 0.415
    midpoint = (len(ORACLE_BITS) - 1) / 2
    coins = Group(*[
        ProjectedCoin(1, ((i - midpoint) * pitch, 2.16, 0), 0.31)
        for i in range(len(ORACLE_BITS))
    ])
    addresses = VGroup(*[
        MathTex(f"{i:0{ORACLE_ADDRESS_WIDTH}b}", font_size=16, color=BLACK)
        .stretch_to_fit_width(0.32)
        .next_to(coin, UP, buff=0.09)
        for i, coin in enumerate(coins)
    ])
    return coins, addresses


def wire_bit(bit, position, color=WITNESS_COLOR):
    return (
        MathTex(str(bit), font_size=28, color=color)
        .move_to(position)
        .set_stroke(WHITE, width=6, background=True)
        .set_z_index(2)
    )


def rom_heading(title):
    return Tex(title, font_size=52, color=BLACK).to_edge(UP, buff=0.49)


def collision_circuit():
    board = CircuitBoard(12.43, 3.27).shift(UP * 0.06)
    rail_heights = (1.42, 1.14, 0.86)
    rail_colors = ("#EFCC79", "#D7AA58", "#C89553")
    rail_start = -5.87
    inputs = VGroup(*[
        Terminal((rail_start, y, 0), radius=0.061) for y in rail_heights
    ])
    gates, wires, constants, outputs, splices, jumpers = (VGroup() for _ in range(6))
    input_offsets = (-0.68, -0.36, -0.04, 0.32, 0.72)
    for x, suffix in zip((-3.65, 0, 3.65), ("00", "01", "10")):
        gate = Chip(
            "RO", width=1.84, height=0.45, inputs=input_offsets, color="#363849", label_size=23,
        ).shift((x, -0.42, 0))
        gates.add(gate)
        for pin, digit in enumerate(suffix, start=3):
            port = gate.input_pin(pin)
            constant = Chip(digit, width=0.31, height=0.24, inputs=(), label_size=20)
            constant.shift(port + UP * 0.46)
            constants.add(constant)
            wires.add(Wire(constant.output_pin(), port, width=4.5))
        port = gate.output_pin()
        output = Wire(port, port + DOWN * 0.31, end_terminal=True)
        value = MathTex(f"u(w{suffix})", font_size=31, color=BLACK).next_to(output, DOWN, buff=0.11)
        outputs.add(VGroup(output, value))

    for pin, (y, color) in enumerate(zip(rail_heights, rail_colors)):
        last_pin = gates[-1].input_pin(pin)
        wires.add(Wire((rail_start, y, 0), (last_pin[0], y, 0), color=color))
        for gate in gates:
            port = gate.input_pin(pin)
            x = port[0]
            tap = (x, y, 0)
            splices.add(Terminal(tap, radius=0.044))
            if pin == len(rail_heights) - 1:
                wires.add(Wire(tap, port, color=color))
                continue
            # A curved jumper lifts this branch over the lower rails.
            above = (x, rail_heights[pin + 1] + 0.11, 0)
            below = (x, rail_heights[-1] - 0.11, 0)
            span = above[1] - below[1]
            controls = (
                (x + 0.18, above[1] - span / 3, 0),
                (x + 0.18, below[1] + span / 3, 0),
            )
            wires.add(Wire(tap, above, color=color), Wire(below, port, color=color))
            jumpers.add(Wire(
                above, below, controls=controls, color="#B48A4D", width=6.0,
                start_terminal=True, end_terminal=True,
            ))

    return VGroup(board, wires, jumpers, inputs, splices, outputs, constants, gates)


# Put the three theorem targets on the left edge of the shared hierarchy.
CLASS_POSITIONS = {
    "TFNP": (3.63, 3.40, 0),
    "PLS": (6.12, -0.11, 0),
    "PPP": (3.63, 2.15, 0),
    "PWPP": (3.63, 0.72, 0),
    "PPA": (0.20, 2.15, 0),
    "PPAD": (0.20, 0.14, 0),
    "EoPL": (1.75, -1.80, 0),
    "UEoPL": (1.75, -2.68, 0),
    "FP": (1.75, -3.58, 0),
    "FACTOR": (3.63, -0.52, 0),
}

# The gray inclusion arrows from Figure 1, with separate FP and UEoPL nodes.
CLASS_INCLUSIONS = (
    ("FP", "UEoPL"), ("UEoPL", "EoPL"),
    ("EoPL", "PLS"), ("EoPL", "PWPP"), ("EoPL", "PPAD"),
    ("PWPP", "PPP"), ("PPAD", "PPP"), ("PPAD", "PPA"),
    ("PLS", "TFNP"), ("PPP", "TFNP"), ("PPA", "TFNP"),
)


def class_inclusion_arrows(badges, inclusions=CLASS_INCLUSIONS):
    arrows = VGroup()
    for subclass, superclass in inclusions:
        end = badges[superclass].get_bottom()
        # Leave room for the vertical FACTOR reduction into PWPP.
        if (subclass, superclass) == ("EoPL", "PWPP"):
            end += LEFT * 0.24
        arrows.add(Arrow(
            badges[subclass].get_top(), end,
            buff=0.05, tip_length=0.15, color=EDGE_COLOR, stroke_width=2.6,
        ))
    return arrows.set_z_index(-1)


def dashed_arrow(start, end, *, color, control_points=None):
    tip_start = start if control_points is None else control_points[-1]
    arrow = Arrow(
        tip_start, end, buff=0.06, tip_length=0.13, color=color, stroke_width=2.6,
    )
    tip = arrow.get_tip()
    if control_points is None:
        shaft = DashedLine(
            arrow.get_start(), tip.base, dash_length=0.075, color=color, stroke_width=2.6,
        )
    else:
        curve = CubicBezier(start, *control_points, tip.base, color=color, stroke_width=2.6)
        shaft = DashedVMobject(curve, num_dashes=round(curve.get_arc_length() / 0.15))
    return VGroup(shaft.set_stroke(WHITE, width=5, background=True), tip)


def factor_annotations(badges):
    factor, pwpp = badges["FACTOR"], badges["PWPP"]
    arrows = VGroup(
        dashed_arrow(
            factor.get_top(), pwpp.get_bottom(),
            color=FACTOR_REDUCTION_COLOR,
        ),
        dashed_arrow(
            factor.get_left() + UP * 0.09, badges["PPA"].get_bottom() + RIGHT * 0.30,
            color=FACTOR_REDUCTION_COLOR,
        ),
    )
    citation = Tex(
        "Randomized [J16]", font_size=18, color=FACTOR_REDUCTION_COLOR,
    ).next_to(arrows[0], RIGHT, buff=0.14).shift(DOWN * 0.12)
    return arrows, citation


def borsuk_ulam_diagram(y):
    center = np.array([-2.50, y, 0])
    radius = 0.50
    circle = Circle(radius=radius, color=EDGE_COLOR, stroke_width=2.1).move_to(center)
    left, right = circle.get_left(), circle.get_right()
    diameter = DashedLine(left, right, dash_length=0.075, color=EDGE_COLOR, stroke_width=1.6)

    # Use the angle of each arrow to encode the scalar value f(p) = p_y.
    field = VGroup()
    sample_count = 20
    for index, angle in enumerate(np.linspace(0, 2 * np.pi, sample_count, endpoint=False)):
        height = np.sin(angle)
        point = center + radius * np.array([np.cos(angle), height, 0])
        turn = 1.4 * height
        direction = np.array([np.cos(turn), np.sin(turn), 0])
        antipodal = index in (0, sample_count // 2)
        field.add(Arrow(
            point, point + 0.17 * direction, buff=0, tip_length=0.069,
            stroke_width=2.8 if antipodal else 2.1,
            color=WITNESS_COLOR if antipodal else PUBLIC_KEY_COLOR,
            max_tip_length_to_length_ratio=0.46,
        ))

    antipodes = VGroup()
    for point, name, side, gap in ((left, "-x", LEFT, 0.095), (right, "x", RIGHT, 0.21)):
        dot = Dot(point, radius=0.044, color=WITNESS_COLOR)
        label = MathTex(name, font_size=21, color=WITNESS_COLOR).next_to(dot, side, buff=gap)
        antipodes.add(dot, label)
    return VGroup(diameter, circle, field, antipodes)


def brouwer_diagram(y):
    origin = np.array([-3.58, y - 0.64, 0])

    def point(x, z):
        return origin + RIGHT * (1.94 * x) + UP * (1.29 * z)

    axes = VGroup(*[
        Arrow(origin, endpoint, buff=0, tip_length=0.10, stroke_width=1.9, color=EDGE_COLOR)
        for endpoint in (point(1.12, 0), point(0, 1.10))
    ])
    diagonal = DashedLine(origin, point(1, 1), color=EDGE_COLOR, stroke_width=1.7)
    curve = VMobject(color=PUBLIC_KEY_COLOR, stroke_width=3.1).set_points_as_corners([
        point(x, z) for x, z in ((0, 0.19), (0.31, 0.72), (0.61, 0.61), (1, 0.83))
    ])
    labels = VGroup(
        MathTex("y=x", font_size=21, color=EDGE_COLOR).next_to(diagonal.get_end(), UP, buff=0.06),
        MathTex("f(x)", font_size=21, color=PUBLIC_KEY_COLOR).next_to(curve.get_end(), RIGHT, buff=0.09),
    )
    fixed_point = Dot(point(0.61, 0.61), radius=0.073, color=WITNESS_COLOR)
    return VGroup(axes, diagonal, curve, labels, fixed_point).scale(0.84)


def banach_diagram(y):
    origin = np.array([-3.05, y - 0.505, 0])

    def point(x, z):
        return origin + 1.10 * np.array([x, z, 0])

    front = "#D6E8F2"
    outline = [point(0, 0), point(1, 0), point(1, 1), point(0, 1)]
    square = Polygon(*outline, color=PUBLIC_KEY_COLOR, stroke_width=2.4,
                     fill_color=front, fill_opacity=1).set_z_index(1)
    domain = DashedVMobject(Polygon(*outline, color=EDGE_COLOR, stroke_width=1.6), num_dashes=22)
    label = MathTex(r"[0,1]^2", font_size=21, color=EDGE_COLOR).next_to(domain, DOWN, buff=0.11)

    # This partition cuts three corners on uneven creases. Each folds into the central face.
    rim = [point(x, z) for x, z in ((0, 0), (0.56, 0), (1, 0.40), (1, 0.68),
                                   (0.72, 1), (0.47, 1), (0, 0.43))]
    fold_style = dict(color=PUBLIC_KEY_COLOR, stroke_width=1.45, fill_color=front, fill_opacity=1)
    paper = VGroup(Polygon(*rim, **fold_style))
    folds = []
    for first, corner, last, back, run_time in (
        (6, outline[3], 5, "#8DBFD8", 0.73),
        (1, outline[1], 2, "#A7CCDE", 0.63),
        (3, outline[2], 4, "#75A9C5", 0.56),
    ):
        crease = rim[first]
        axis = normalize(rim[last] - crease)
        flap = Polygon(crease, corner, rim[last], **fold_style)
        paper.add(flap)
        folds.append((flap, crease, axis, back, run_time))

    fixed_point = Dot(point(0.5, 0.5), radius=0.051, color=WITNESS_COLOR).set_stroke(WHITE, width=1.5)
    fixed_label = MathTex(r"x^*", font_size=21, color=WITNESS_COLOR).next_to(fixed_point, RIGHT, buff=0.09)
    fixed_label.set_stroke(WHITE, width=3.5, background=True)
    pin = VGroup(fixed_point, fixed_label).set_z_index(2)
    return VGroup(domain, label), square, paper, folds, pin


def theorem_caption(name, formula, y):
    return VGroup(
        Tex(name, font_size=30, color=BLACK),
        MathTex(formula, font_size=27, color=WITNESS_COLOR),
    ).arrange(DOWN, aligned_edge=LEFT, buff=0.17).move_to((-6.53, y, 0), aligned_edge=LEFT)


def hardness_marker(y, label_y, color, assumption, reference):
    left, right = -2.78, 6.55
    boundary = DashedLine(
        (left, y, 0), (right, y, 0),
        dash_length=0.16, color=color, stroke_width=2.5,
    )
    strip = Rectangle(
        width=right - left, height=0.13,
        stroke_width=0, fill_color=color, fill_opacity=0.17,
    ).next_to(boundary, UP, buff=0).set_z_index(-2)
    heading = Tex(assumption, font_size=30, color=color)
    source = Tex(reference, font_size=23, color=BLACK)
    label = VGroup(heading, source).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    label.move_to((-6.53, label_y, 0), aligned_edge=LEFT)
    return boundary, strip, label


def factor_hardness_boundary(badges):
    factor, ppa, ppad, pwpp, pls = (badges[name] for name in ("FACTOR", "PPA", "PPAD", "PWPP", "PLS"))
    high_y = (ppa.get_bottom()[1] + ppad.get_top()[1]) / 2
    low_y = factor.get_bottom()[1] - 0.21
    # Drop below FACTOR and PWPP while leaving PPAD and PLS below the shoulders.
    points = np.array([
        (-2.78, high_y, 0),
        (ppad.get_right()[0] + 0.13, high_y, 0),
        (pwpp.get_left()[0] - 0.12, low_y, 0),
        (pwpp.get_right()[0] + 0.12, low_y, 0),
        (pls.get_left()[0] - 0.17, high_y, 0),
        (6.55, high_y, 0),
    ])
    path = VMobject(color=FACTOR_REDUCTION_COLOR, stroke_width=2.5)
    path.set_points_as_corners(points)
    boundary = DashedVMobject(path, num_dashes=round(path.get_arc_length() / 0.32))
    strip = Polygon(
        *points, *(points[::-1] + 0.13 * UP),
        stroke_width=0, fill_color=FACTOR_REDUCTION_COLOR, fill_opacity=0.17,
    ).set_z_index(-2)
    return boundary, strip


def world_highlight(world, color):
    return SurroundingRectangle(
        world[0], buff=0.12, corner_radius=0.10, stroke_width=0,
        fill_color=color, fill_opacity=0.16,
    ).set_z_index(-1)


def hardness_check(color):
    return MathTex(r"\checkmark", font_size=45, color=color)


def conditional_hardness(badge, side, assumption, citation):
    check = hardness_check(IO_COLOR).next_to(badge, side, buff=0.19)
    label = VGroup(
        Tex(assumption, font_size=29, color=IO_COLOR),
        Tex(citation, font_size=22, color=BLACK),
    ).arrange(DOWN, aligned_edge=-side, buff=0.12).next_to(check, side, buff=0.14)
    return VGroup(check, label)


def result_highlight():
    coordinates = np.linspace(-1, 1, 96)
    radius = np.hypot(coordinates[:, None], coordinates[None, :])
    fade = np.clip((1 - radius) / 0.62, 0, 1)
    pixels = np.empty((*radius.shape, 4), dtype=np.uint8)
    pixels[:, :, :3] = (255, 224, 77)
    pixels[:, :, 3] = 255 * fade**2 * (3 - 2 * fade)
    return ImageMobject(pixels).scale_to_fit_height(0.64).set_z_index(-0.5)


class CircuitSlide(Slide):
    def __init__(self, *args, camera_class=CircuitCamera, **kwargs):
        super().__init__(*args, camera_class=camera_class, **kwargs)


class TFNPTitle(CircuitSlide):
    def construct(self):
        title = Tex("TFNP", " in the Random Oracle Model", font_size=64, color=BLACK)
        title.set_z_index(2)

        authors = Group()
        for name, slug, _ in AUTHORS:
            portrait_path = PORTRAITS / f"{slug}.jpg"
            portrait = ImageMobject(portrait_path).scale_to_fit_height(1.7)
            # Manim excludes pixel arrays from its animation cache keys.
            portrait.image_digest = sha256(portrait_path.read_bytes()).hexdigest()
            label = Tex(name, font_size=27, color=BLACK)
            authors.add(Group(portrait, label).arrange(DOWN, buff=0.13))

        authors.arrange_in_grid(
            cols=5, col_widths=[2.22] * 5, row_alignments="uu", buff=(0.38, 0.25)
        )
        slide = Group(title, authors).arrange(DOWN, buff=0.6)

        credits = ["Portrait sources", ""]
        credits.extend(
            f"- [{name}]({source})" if source else f"- {name} (photo supplied for this presentation)"
            for name, _, source in AUTHORS
        )
        self.next_slide(notes="\n".join(credits))
        self.play(FadeIn(slide), run_time=0.6)
        self.next_slide(notes=(
            "The witness length is bounded by a polynomial in the input length."
        ))

        self.play(*(
            FadeOut(author, shift=normalize(author.get_center()) * config.frame_width)
            for author in authors
        ), run_time=1.2)

        top_title = title.copy().to_edge(UP, buff=0.56)
        highlight = SurroundingRectangle(
            top_title[0], buff=0.12, stroke_width=0,
            fill_color="#F8E3A3", fill_opacity=1,
        )
        self.play(title.animate.move_to(top_title), run_time=0.45)
        self.play(FadeIn(highlight), run_time=0.35)

        formula = MathTex(r"\forall x\;\exists y\;", "P", "(x,y)", color=BLACK)
        formula.scale_to_fit_width(config.frame_width * 0.44)
        formula.move_to((-3.48, -0.58, 0))
        formula[1].set_color(WITNESS_COLOR)
        predicate = Tex("polynomial-time", font_size=25, color=WITNESS_COLOR)
        predicate.next_to(formula, DOWN, buff=0.14).match_x(formula[1])
        total_search = VGroup(formula, predicate)
        self.play(FadeIn(total_search), run_time=0.55)

        badges = {}
        descriptions = VGroup()
        highlighted_rows = VGroup()
        for class_name, badge, labels, diagram in search_examples():
            notes = ""
            if class_name == "PPAD":
                notes = "The diagram shows matching pennies with both players mixing uniformly."
            self.next_slide(notes=notes)
            badges[class_name] = badge
            descriptions.add(labels)
            animations = [FadeIn(badge), FadeIn(labels)]
            if diagram is not None:
                animations.append(Draw(diagram, lag_ratio=0.12))
                descriptions.add(diagram)
            self.play(*animations, run_time=0.85)
            self.wait(0.25)
            if class_name in ("PLS", "PPA", "PPP"):
                highlighted_rows.add(badge, labels, diagram)

        self.next_slide(notes=(
            "In the succinct Pigeon problem the input is the circuit description. "
            "A solver runs in time polynomial in the length of that description. "
            "PPP consists of the total search problems that reduce to Pigeon in polynomial time."
        ))
        outline = RoundedRectangle(
            width=highlighted_rows.width + 0.24,
            height=highlighted_rows.height + 0.42,
            corner_radius=0.16, color=QUESTION_COLOR, stroke_width=3,
        ).move_to(highlighted_rows).shift(UP * 0.08)
        question = Tex(r"\textbf{Poly-time solvable?}", color=QUESTION_COLOR)
        question.rotate(24 * DEGREES).scale_to_fit_width(outline.width - 0.44)
        question.move_to(outline).set_z_index(1)
        question.set_stroke(WHITE, width=5, background=True)
        self.play(
            Draw(outline), FadeIn(question), highlighted_rows.animate.set_opacity(0.43),
            total_search.animate.shift(UP * 2.25 + LEFT * 0.08),
            run_time=0.85,
        )

        heading = Tex(r"\textbf{PPP} via succinct representation", font_size=31, color=BLACK)
        heading.move_to((-3.56, 0.50, 0))
        circuit = ppp_circuit()
        circuit.shift((-3.56, -1.15, 0) - circuit[0].get_center())
        goal = MathTex(
            r"\text{find }x\ne y\in[n]\text{ such that }C(x)=C(y)",
            font_size=28, color=WITNESS_COLOR,
        ).move_to((-3.56, -3.02, 0))
        self.play(FadeIn(heading), Draw(circuit, lag_ratio=0.10), run_time=1.3)
        self.play(FadeIn(goal), run_time=0.45)
        self.wait(0.25)

        self.next_slide(auto_next=True, notes=(
            "Gray arrows point from a subclass to a containing class, following Figure 1. "
            "The gold arrows show randomized polynomial-time reductions from FACTOR to PPA "
            "and PWPP. Composing with the gray PWPP-to-PPP inclusion gives a reduction to PPP. "
            "Both gold reductions become deterministic under the generalized Riemann "
            "hypothesis for quadratic Dirichlet characters. "
            "[Jeřábek (2016), Theorems 3.7–3.8](https://arxiv.org/abs/1207.5220).\n\n"
            "The green arrows classify finite search formulations.\n\n"
            "- Borsuk–Ulam: find antipodal points with equal values. The arrows on the circle "
            "encode the scalar value f(p₁,p₂) = p₂ by their direction. The two green arrows "
            "have the same direction. The rational piecewise-linear formulation is PPA-complete. "
            "[Deligkas, Fearnley, Melissourgos, and Spirakis (2021), Sections 3.1 and 4.1]"
            "(https://arxiv.org/abs/1903.03101).\n"
            "- Brouwer: the graph of an interval self-map meets the diagonal at a fixed "
            "point. The exact rational piecewise-linear fixed-point problem in general "
            "dimension is PPAD-complete. [Etessami and Yannakakis (2010)]"
            "(https://doi.org/10.1137/080720826).\n"
            "- Banach: the square folds along three creases and then shrinks about its "
            "fixed point. MetricBanach takes a metric circuit as input "
            "and accepts an approximate fixed point or a violation of the claimed assumptions. "
            "It is CLS-complete and hence EoPL-complete. "
            "[Daskalakis, Tzamos, and Zampetakis (2018), Theorem 3]"
            "(https://arxiv.org/abs/1702.07339) and [Göös et al. (2022)]"
            "(https://arxiv.org/abs/2202.07761)."
        ))
        old_content = VGroup(
            title, highlight, total_search, descriptions, outline, question, heading, circuit, goal,
        )
        self.play(FadeOut(old_content), *[
            badge.animate.set_opacity(1).scale(1.2).move_to(CLASS_POSITIONS[name])
            for name, badge in badges.items()
        ], run_time=1.1)

        new_badges = VGroup()
        for name in ("TFNP", "PWPP", "EoPL", "UEoPL", "FP"):
            badge = class_badge(name).scale(1.2).move_to(CLASS_POSITIONS[name])
            badges[name] = badge
            new_badges.add(badge)
        inclusions = class_inclusion_arrows(badges)
        factor_arrows, factor_citation = factor_annotations(badges)
        self.play(FadeIn(new_badges), run_time=0.55)
        self.play(Draw(inclusions, lag_ratio=0.08), run_time=1.05)
        self.play(FadeIn(factor_citation), Draw(factor_arrows), run_time=0.70)

        borsuk_y = CLASS_POSITIONS["PPA"][1]
        brouwer_y = CLASS_POSITIONS["PPAD"][1]
        banach_y = CLASS_POSITIONS["EoPL"][1]
        banach, square, paper, folds, pin = banach_diagram(banach_y)
        examples = VGroup(
            VGroup(theorem_caption("Borsuk--Ulam", r"f(x)=f(-x)", borsuk_y),
                   borsuk_ulam_diagram(borsuk_y)),
            VGroup(theorem_caption("Brouwer fixed point", r"f(x)=x", brouwer_y),
                   brouwer_diagram(brouwer_y)),
            VGroup(theorem_caption("Banach fixed point", r"\text{\textsc{MetricBanach}}", banach_y),
                   banach),
        )
        theorem_arrows = VGroup()
        for target in ("PPA", "PPAD", "EoPL"):
            end = badges[target].get_left()
            start = np.array([-1.01, end[1], 0])
            theorem_arrows.add(Arrow(start, end, buff=0.07, color=WITNESS_COLOR,
                                     tip_length=0.15, stroke_width=2.8,
                                     max_tip_length_to_length_ratio=0.40,
                                     max_stroke_width_to_length_ratio=8))
        self.play(
            LaggedStart(FadeIn(examples[0]), FadeIn(examples[1]),
                        FadeIn(VGroup(examples[2], square)), lag_ratio=0.24),
            Draw(theorem_arrows, lag_ratio=0.20), run_time=1.05,
        )
        self.wait(0.10)

        self.next_slide(loop=True, notes=(
            "Each fold reflects the corner across its crease and keeps the rest of the "
            "sheet in place. These maps are nonexpansive. The final scaling about "
            "x* = (1/2, 1/2) makes the composition a contraction. The center lies on "
            "the stationary side of all three creases. Advance to the hardness discussion."
        ))
        self.wait(0.12)
        self.add(paper)
        self.play(FadeOut(square), run_time=0.19)
        for flap, crease, axis, back, run_time in folds:
            self.play(Rotate(flap, PI / 2, axis=axis, about_point=crease, rate_func=linear),
                      run_time=run_time / 2)
            flap.set_fill(back)
            self.play(Rotate(flap, PI / 2, axis=axis, about_point=crease, rate_func=linear),
                      run_time=run_time / 2)
        self.play(paper.animate.scale(0.79, about_point=pin[0].get_center()), run_time=0.54)
        self.play(FadeIn(pin, scale=0.8), run_time=0.24)
        self.wait(0.82)
        self.play(FadeOut(paper), FadeOut(pin), run_time=0.25)
        self.play(FadeIn(square), run_time=0.24)
        self.wait(0.08)

        self.next_slide(notes=(
            "[Impagliazzo's original five worlds](https://doi.org/10.1109/SCT.1995.514853) "
            "run from Algorithmica through Cryptomania. Obfustopia adds "
            "indistinguishability obfuscation to the picture."
        ))
        fp = badges["FP"]
        other_classes = VGroup(
            inclusions, factor_arrows, factor_citation,
            *(badge for name, badge in badges.items() if name != "FP"),
        )
        hierarchy = VGroup(other_classes, fp)
        self.play(
            FadeOut(examples), FadeOut(theorem_arrows), FadeOut(square),
            hierarchy.animate.scale(0.78).move_to((2.62, -0.55, 0)),
            run_time=0.65,
        )
        self.show_impagliazzo_worlds(other_classes, badges)

    def show_impagliazzo_worlds(self, other_classes, badges):
        names = ("Algorithmica", "Heuristica", "Pessiland", "Minicrypt", "Cryptomania", "Obfustopia")
        track_y = 3.21
        track_left, track_right = -5.80, 5.80
        track = Line(
            (track_left, track_y, 0), (track_right, track_y, 0),
            color=EDGE_COLOR, stroke_width=1.7,
        )
        worlds = {}
        for name, x in zip(names, np.linspace(track_left, track_right, len(names))):
            dot = Dot((x, track_y, 0), radius=0.041, color=EDGE_COLOR)
            label = Tex(name, font_size=30, color=BLACK).next_to(dot, UP, buff=0.18)
            worlds[name] = VGroup(label, dot)
        self.play(Draw(track), FadeIn(VGroup(*worlds.values())), run_time=0.7)

        self.next_slide(notes=(
            "If P = NP, a polynomial-time decision algorithm can recover a witness "
            "one bit at a time by testing whether each partial witness can be extended. "
            "Every TFNP problem is then in FP."
        ))
        focus = world_highlight(worlds["Algorithmica"], WITNESS_COLOR)
        p_equals_np = MathTex(r"\mathsf{P}=\mathsf{NP}", font_size=30, color=WITNESS_COLOR)
        p_equals_np.next_to(worlds["Algorithmica"], DOWN, buff=0.14)
        self.play(FadeIn(focus), FadeIn(p_equals_np), run_time=0.5)

        fp = badges["FP"]
        fp.save_state()
        other_classes.save_state()
        collapsed_center = np.array([0, -0.37, 0])
        self.play(
            other_classes.animate.scale(0.04).move_to(collapsed_center).set_opacity(0),
            fp.animate.scale(2.75).move_to(collapsed_center),
            run_time=1.0,
        )

        self.next_slide(notes=(
            "PKE stands for public-key encryption. Under the additional assumption that "
            "factoring is hard on average, the randomized reductions to PPA and PWPP give "
            "average-case hardness for those classes and their superclasses PPP and TFNP. "
            "[Jeřábek (2016), Theorems 3.7–3.8](https://arxiv.org/abs/1207.5220)."
        ))
        pke = Tex("PKE exists", font_size=28, color=PUBLIC_KEY_COLOR)
        pke.next_to(worlds["Cryptomania"], DOWN, buff=0.14)
        self.play(
            Transform(focus, world_highlight(worlds["Cryptomania"], PUBLIC_KEY_COLOR)),
            FadeOut(p_equals_np), FadeIn(pke), run_time=0.5,
        )
        self.play(Restore(other_classes), Restore(fp), run_time=0.95)

        factor = badges["FACTOR"]
        factor[0].save_state()
        factor_line, factor_strip = factor_hardness_boundary(badges)
        factor_label = VGroup(
            Tex("Assume FACTOR is hard on average", font_size=30, color=FACTOR_REDUCTION_COLOR),
            Tex("Problems above the line inherit hardness.", font_size=27, color=BLACK),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        factor_label.move_to((-6.53, 0.99, 0), aligned_edge=LEFT)
        self.play(
            FadeIn(factor_label), FadeIn(factor_strip), Draw(factor_line),
            factor[0].animate.set_fill("#F6E7C3").set_stroke(FACTOR_REDUCTION_COLOR, width=2.2),
            run_time=0.9,
        )
        self.wait(0.30)

        self.next_slide(notes=(
            "The displayed result uses both LWE and repeated squaring. Its proof requires "
            "these specific assumptions beyond generic PKE. "
            "[Bitansky et al., TCC 2022, Appendix B](https://eprint.iacr.org/2022/1272) "
            "gives average-case hardness for UEoPL."
        ))
        hard_side = VGroup(
            Tex("Classes above the lines", font_size=32, color=BLACK),
            Tex("are hard on average", font_size=32, color=BLACK),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.13)
        hard_side.move_to((-6.53, 0.99, 0), aligned_edge=LEFT)
        cutoff_y = (badges["UEoPL"].get_bottom()[1] + badges["FP"].get_top()[1]) / 2
        lwe_line, lwe_strip, lwe_label = hardness_marker(
            cutoff_y - 0.08, -0.14, PUBLIC_KEY_COLOR,
            r"LWE + repeated squaring$^{*}$", "[BCHKLPR22]",
        )
        pke_note = Tex(r"$^{*}$ Requires assumptions beyond generic PKE", font_size=21, color=BLACK)
        pke_note.next_to(lwe_label, DOWN, buff=0.17, aligned_edge=LEFT)
        self.play(
            FadeOut(VGroup(factor_label, factor_strip, factor_line)), Restore(factor[0]),
            FadeIn(hard_side), FadeIn(lwe_label), FadeIn(lwe_strip), Draw(lwe_line),
            run_time=0.9,
        )
        self.play(FadeIn(pke_note), run_time=0.35)

        self.next_slide(notes=(
            "[Bitansky, Paneth, and Rosen, FOCS 2015](https://eprint.iacr.org/2014/1029) "
            "use indistinguishability obfuscation and subexponentially hard injective "
            "one-way functions. Both lines mark the same cutoff below UEoPL."
        ))
        io_line, io_strip, io_label = hardness_marker(
            cutoff_y + 0.08, -1.48, IO_COLOR, "iO + injective OWFs", "[BPR15]",
        )
        self.play(
            Transform(focus, world_highlight(worlds["Obfustopia"], IO_COLOR)),
            FadeOut(pke), FadeIn(io_label), FadeIn(io_strip), Draw(io_line),
            run_time=0.95,
        )

        self.next_slide(notes=(
            "Minicrypt has one-way functions. Whether OWFs alone imply hardness for any of "
            "the standard TFNP subclasses is open. "
            "[TFNP in the Random Oracle Model, Introduction](https://arxiv.org/abs/2611.05308)."
        ))
        owf = Tex("OWF exists", font_size=28, color=WITNESS_COLOR)
        owf.next_to(worlds["Minicrypt"], DOWN, buff=0.14)
        hardness = VGroup(hard_side, lwe_line, lwe_strip, lwe_label, pke_note, io_line, io_strip, io_label)
        owf_question = Tex("What hardness follows from OWFs alone?", font_size=25, color=QUESTION_COLOR)
        owf_question.move_to((-6.53, 0.99, 0), aligned_edge=LEFT)
        self.play(
            Transform(focus, world_highlight(worlds["Minicrypt"], WITNESS_COLOR)),
            FadeOut(hardness), FadeIn(owf), FadeIn(owf_question),
            run_time=0.85,
        )
        self.wait(0.30)

        self.next_slide(notes=(
            "Given a collision-resistant compressing hash family, a hash key specifies "
            "an instance of weak pigeonhole. A solver for that instance finds a collision, "
            "so the additional assumption gives PWPP average-case hardness. "
            "[TFNP in the Random Oracle Model, Section 1.2.1](https://arxiv.org/html/2611.05308v1)."
        ))
        hash_label = Tex("(collision-resistant hash functions)", font_size=28, color=WITNESS_COLOR)
        hash_label.move_to((-6.53, -0.30, 0), aligned_edge=LEFT)
        hash_arrow = Arrow(
            hash_label.get_right(), badges["PWPP"].get_left() + DOWN * 0.07,
            buff=0.10, tip_length=0.17, color=WITNESS_COLOR, stroke_width=3,
        ).set_stroke(WHITE, width=6, background=True).set_z_index(1)
        self.play(
            FadeOut(owf_question), FadeIn(hash_label), Draw(hash_arrow), run_time=0.8,
        )

        self.next_slide(notes=(
            "Romantica is the random oracle model. A random function is one-way, "
            "and public-key encryption cannot be constructed from it in a black-box way. "
            "The placement is approximate. "
            "[TFNP in the Random Oracle Model, Introduction](https://arxiv.org/html/2611.05308v1)."
        ))
        final_names = (*names[:4], "Romantica", *names[4:])
        final_x = dict(zip(final_names, np.linspace(track_left, track_right, len(final_names))))
        dot = Dot((final_x["Romantica"], track_y, 0), radius=0.051, color=ROMANTICA_COLOR)
        label = Tex(r"\textbf{Romantica}", font_size=30, color=ROMANTICA_COLOR)
        romantica = VGroup(label.next_to(dot, UP, buff=0.17), dot)
        self.play(
            FadeOut(focus), FadeOut(owf),
            *(world.animate.set_x(final_x[name]) for name, world in worlds.items()),
            run_time=0.55,
        )
        self.play(FadeIn(romantica, shift=UP * 0.12), run_time=0.5)
        self.wait(0.25)


class TFNPRandomOracle(CircuitSlide):
    def construct(self):
        self.next_slide(notes=(
            "Section 2 of [TFNP in the Random Oracle Model](https://arxiv.org/abs/2611.05308) "
            "represents the oracle as an infinite random bit string. This example shows one "
            "fixed realization on the 32 five-bit addresses. The sampler, solver and verifier "
            "can query individual positions. "
            "Penny photos by the U.S. Mint via Wikimedia Commons "
            "([heads](https://commons.wikimedia.org/wiki/File:2005-Penny-Uncirculated-Obverse.png), "
            "[tails](https://commons.wikimedia.org/wiki/File:2005_Penny_Rev_Unc_D.png))."
        ))
        heading = rom_heading("The Random Oracle Model")
        coins, addresses = oracle_coin_row()
        legend = Tex(r"Heads $=1$\qquad Tails $=0$", font_size=26, color=EDGE_COLOR)
        legend.move_to((0, 1.19, 0))
        definition = VGroup(
            Tex(r"Toss one independent fair coin per address in advance.", font_size=34, color=BLACK),
            Tex(r"A query at address $a\in\{0,1\}^5$ returns the fixed bit $u(a)$.",
                font_size=34, color=BLACK),
        ).arrange(DOWN, buff=0.32).move_to((0, -0.33, 0))
        sharing = Tex(
            r"The sampler, solver, and verifier query the same oracle.",
            font_size=33, color=WITNESS_COLOR,
        ).move_to((0, -2.18, 0))
        self.play(FadeIn(heading), FadeIn(coins), FadeIn(legend),
                  FadeIn(definition[0]), run_time=0.65)
        self.next_slide(notes="Toss the coins once and keep their outcomes fixed.")
        # Vary the toss animation while preserving the oracle table used by the example.
        toss_rng = Random(142)
        self.play(*[
            Succession(
                Wait(toss_rng.uniform(0.05, 0.30)),
                coin.toss_to(bit, full_turns=toss_rng.randint(1, 2)),
            )
            for coin, bit in zip(coins, ORACLE_BITS)
        ], run_time=1.4)
        self.play(FadeIn(addresses), FadeIn(definition[1]), run_time=0.55)
        self.next_slide(notes="Every party queries the same fixed realization.")
        self.play(FadeIn(sharing), run_time=0.45)

        self.next_slide(notes=(
            "This is the succinct Pigeon problem that defines PPP. The circuit description "
            "is the instance. The pigeonhole principle guarantees a collision for every such C."
        ))
        ppp_heading = rom_heading(r"\textbf{PPP} via succinct representation")
        circuit = ppp_circuit(row_spacing=0.89).scale(1.24)
        body, wires, gates, domain, codomain, given, name = circuit
        circuit.shift((1.62, -0.83, 0) - body.get_center())
        circuit.remove(given)
        ppp_definition = VGroup(
            Tex("Given a circuit description", font_size=32, color=BLACK),
            MathTex(r"C\colon[n]\to[n-1]", font_size=40, color=BLACK),
            Tex("Find a collision", font_size=32, color=WITNESS_COLOR),
            MathTex(r"x\ne y\in[n],\qquad C(x)=C(y)", font_size=35, color=WITNESS_COLOR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.30).move_to((-5.66, -0.44, 0), aligned_edge=LEFT)
        ppp_definition[2:].shift(DOWN * 0.38)
        self.play(
            FadeOut(VGroup(heading, legend, definition, sharing), shift=UP * 0.12),
            run_time=0.4,
        )
        self.play(
            FadeIn(ppp_heading, shift=UP * 0.12),
            FadeIn(ppp_definition[:2]),
            Draw(circuit, lag_ratio=0.10),
            run_time=1.25,
        )
        self.next_slide(notes="A witness is a pair of distinct inputs with equal outputs.")
        self.play(FadeIn(ppp_definition[2:]), run_time=0.55)

        self.next_slide(notes=(
            "The circuit has five input bits. The first four feed the oracle directly. "
            "The last two also feed the XOR gate, whose output is the fifth oracle input. "
            "For each fixed oracle the pigeonhole principle still applies."
        ))
        oracle_heading = rom_heading(r"\textbf{PPP} with a random oracle gate")
        expanded = ppp_circuit(
            row_spacing=0.86, top_spacing=1.62, column_spacing=1.23, left_padding=0.74,
        )
        expanded.shift(RIGHT * 2 - UP * 1.34)
        expanded_body, expanded_wires, expanded_gates, _, _, _, expanded_name = expanded
        oracle_name = MathTex("C^u", font_size=36, color=WITNESS_COLOR).move_to(expanded_name)
        self.play(
            FadeOut(VGroup(ppp_heading, ppp_definition, domain, codomain), shift=UP * 0.12),
            run_time=0.38,
        )
        self.play(
            FadeIn(oracle_heading, shift=UP * 0.12),
            Transform(body, expanded_body),
            Transform(wires, expanded_wires),
            Transform(gates, expanded_gates),
            Transform(name, oracle_name),
            run_time=0.9,
        )

        input_wires, top_wires, bottom_wires, output_wires = wires
        return_wire = bottom_wires[0]
        return_branch = top_wires[2]
        oracle_gate = Chip(
            "RO", width=2.12, height=0.46, inputs=(-0.80, -0.40, 0, 0.40, 0.80),
            color="#363849", label_size=24,
        ).shift((0.65, -0.62, 0)).set_z_index(1)
        gate_box = oracle_gate.face
        oracle_ports = [oracle_gate.input_pin(i) for i in range(5)]
        input_height = input_wires[0].get_start()[1]
        direct_starts = [(x, input_height, 0) for x in (-0.42, 0.42, 1.26, 2.10)]
        fifth_port = top_wires[5].get_end()
        fifth_start = (fifth_port[0], input_height, 0)
        fourth_feed = Wire(direct_starts[3], oracle_ports[3])
        fourth_tap = fourth_feed.point_at_height(input_height - 0.12)
        fifth_tap = (fifth_port[0], fourth_tap[1], 0)
        xor_inputs = VGroup(*[
            Wire(tap, gates[2].input_pin(pin), width=3.6)
            for pin, tap in enumerate((fourth_tap, fifth_tap))
        ])
        junctions = VGroup(*[Terminal(tap, radius=0.043) for tap in (fourth_tap, fifth_tap)])
        xor_query_wire = Wire(gates[2].output_pin(), oracle_ports[4], width=3.6)
        fifth_wire = input_wires[7]
        self.play(
            FadeOut(VGroup(gates[0], gates[1], gates[3], gates[4],
                           *input_wires[4:7], top_wires[0], top_wires[1], top_wires[5])),
            FadeIn(oracle_gate, scale=0.90),
            FadeIn(VGroup(xor_inputs, xor_query_wire, junctions)),
            *[
                wire.animate.set_route(start, port)
                for wire, start, port in zip(input_wires[:4], direct_starts, oracle_ports[:4])
            ],
            fifth_wire.animate.set_route(fifth_start, fifth_port),
            return_wire.animate.set_route(oracle_gate.output_pin(), return_wire.get_end()),
            return_branch.animate.set_route(oracle_gate.output_pin(), return_branch.get_end()),
            run_time=0.9,
        )

        bits = (0, 0, 1, 1, 0)
        xor_value = bits[3] ^ bits[4]
        query_bits = (*bits[:4], xor_value)
        address_text = "".join(map(str, query_bits))
        address = int(address_text, 2)
        reply = ORACLE_BITS[address]
        middle_and, middle_xor = reply & xor_value, xor_value ^ bits[4]
        result = (reply ^ middle_and, middle_and | middle_xor, 1 - middle_xor)
        input_value_height = body.face.get_top()[1] + 0.15
        input_values = VGroup(*[
            wire_bit(bit, (wire.get_start()[0], input_value_height, 0))
            for bit, wire in zip(bits, (*input_wires[:4], fifth_wire))
        ])
        input_label = VGroup(
            Tex("Input bits", font_size=31, color=BLACK),
            MathTex("x=" + "".join(map(str, bits)), font_size=39, color=WITNESS_COLOR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.20)
        input_label.move_to((-6.06, -1.62, 0), aligned_edge=LEFT)
        self.next_slide(notes="Apply the five-bit input and evaluate the XOR feeding the oracle.")
        self.play(FadeIn(input_label), FadeIn(input_values, lag_ratio=0.10), run_time=0.75)
        self.play(
            fifth_wire.animate.activate(), *[wire.animate.activate() for wire in xor_inputs],
            run_time=0.45,
        )
        xor_output = wire_bit(xor_value, gates[2].output_pin() + DOWN * 0.105)
        self.play(FadeIn(xor_output), run_time=0.55)

        selected = coins[address]
        coin_ring = Circle(radius=0.19, color=ORACLE_COLOR, stroke_width=2.5).move_to(selected)
        elbow = (selected.get_x(), gate_box.get_y(), 0)
        query_arrow = VGroup(
            Line(gate_box.get_left(), elbow, color=ORACLE_COLOR, stroke_width=3),
            Arrow(elbow, coin_ring.get_bottom() + DOWN * 0.06, buff=0,
                  color=ORACLE_COLOR, stroke_width=3, tip_length=0.18),
        )
        query_label_x = (selected.get_x() + body.get_left()[0]) / 2
        query_label = MathTex(
            r"\text{query }" + address_text, font_size=30, color=ORACLE_COLOR,
        ).next_to(query_arrow[0], UP, buff=0.15).set_x(query_label_x)
        query_bit_height = oracle_ports[0][1] + 0.13
        query_values = VGroup(*[
            wire_bit(bit, wire.point_at_height(query_bit_height), ORACLE_COLOR)
            for bit, wire in zip(query_bits, (*input_wires[:4], xor_query_wire))
        ])
        self.play(
            FadeIn(query_values),
            *[wire.animate.activate() for wire in input_wires[:4]],
            xor_query_wire.animate.activate(), run_time=0.55,
        )
        self.next_slide(notes=f"Query coin {address_text} and send its bit to the downstream gates.")
        self.play(Succession(Draw(query_arrow[0]), Draw(query_arrow[1])),
                   FadeIn(query_label), run_time=0.95)
        self.play(Draw(coin_ring), addresses[address].animate.set_color(ORACLE_COLOR),
                   run_time=0.35)
        reply_label = MathTex(f"u({address_text})={reply}", font_size=32, color=ORACLE_COLOR)
        reply_label.next_to(query_arrow[0], DOWN, buff=0.19).match_x(query_label)
        reply_bits = VGroup(*[
            wire_bit(reply, wire.point_from_proportion(0.66), ORACLE_COLOR)
            for wire in (return_wire, return_branch)
        ])
        self.play(
            FadeIn(reply_label), FadeIn(reply_bits),
            return_wire.animate.activate(), return_branch.animate.activate(),
            *[wire.animate.activate() for wire in top_wires[3:5]], run_time=0.65,
        )

        middle_values = VGroup(*[
            wire_bit(bit, gate.output_pin() + DOWN * 0.16)
            for bit, gate in zip((middle_and, middle_xor), gates[5:7])
        ])
        output_value_height = body.get_bottom()[1] - 0.14
        output_values = VGroup(*[
            wire_bit(bit, (wire.get_end()[0], output_value_height, 0))
            for bit, wire in zip(result, output_wires)
        ])
        output_label = VGroup(
            Tex("Circuit output", font_size=31, color=BLACK),
            MathTex("C^u(x)=" + "".join(map(str, result)), font_size=39, color=WITNESS_COLOR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.20)
        output_label.next_to(input_label, DOWN, aligned_edge=LEFT, buff=0.43)
        self.next_slide(notes="Evaluate the remaining gates in order and read the circuit output.")
        self.play(
            FadeIn(middle_values, lag_ratio=0.20),
            *[wire.animate.activate() for wire in bottom_wires[1:]],
            run_time=0.75,
        )
        self.play(
            FadeIn(output_values, lag_ratio=0.18), FadeIn(output_label),
            *[wire.animate.activate() for wire in output_wires], run_time=0.8,
        )
        self.wait(0.95)

        self.animate_collision(coins, addresses, address)

    def animate_collision(self, coins, addresses, previous_address):
        self.next_slide(notes=(
            "The three unlabeled inputs form the word w. Each oracle gate receives the "
            "same three input bits through direct wires. The constants above each oracle "
            "gate supply its suffix: 00, 01, or 10 from left to right. Each gate outputs one bit."
        ))
        remaining = self.get_restructured_mobject_list(
            self.mobjects, [*coins.get_family(), *addresses.get_family()],
        )
        heading = rom_heading("A circuit that reads a ROM word")
        circuit = collision_circuit()
        self.play(FadeOut(Group(*remaining)), addresses[previous_address].animate.set_color(BLACK),
                  run_time=0.45)
        self.play(FadeIn(heading), Draw(circuit, lag_ratio=0.05), run_time=1.2)
        self.wait(0.2)

        prefixes = (0b011, 0b110)
        triplets = [slice(4 * prefix, 4 * prefix + 3) for prefix in prefixes]
        values = ["".join(map(str, ORACLE_BITS[triplet])) for triplet in triplets]
        highlights = VGroup(*[
            SurroundingRectangle(
                Group(*coins[triplet], *addresses[triplet]), buff=0.055,
                corner_radius=0.09, color=WITNESS_COLOR, stroke_width=2.6,
            )
            for triplet in triplets
        ])
        equations = VGroup(*[
            MathTex(f"C^u({prefix:03b})={value}", font_size=40, color=WITNESS_COLOR)
            for prefix, value in zip(prefixes, values)
        ]).arrange(RIGHT, buff=1.15).move_to((0, -2.17, 0))
        collision = MathTex(
            r"x\ne y,\qquad C^u(x)=C^u(y)", font_size=35, color=BLACK,
        ).move_to((0, -2.86, 0))
        self.next_slide(notes=(
            "The first triplet starts at 01100 and the second starts at 11000. Both "
            "triplets read 011 in address order. Each word starts at suffix 00 and "
            "ends at suffix 10, leaving suffix 11 unused."
        ))
        for highlight, equation in zip(highlights, equations):
            self.play(Draw(highlight), FadeIn(equation), run_time=0.55)
        self.play(FadeIn(collision), run_time=0.5)

        lookup_goal = Tex(
            "Find two distinct ROM locations with the same three-bit word.",
            font_size=32, color=BLACK,
        ).move_to(collision)
        self.next_slide(notes="Here a ROM location means an aligned block of three bits.")
        self.play(FadeOut(collision, shift=UP * 0.13), run_time=0.3)
        self.play(FadeIn(lookup_goal), run_time=0.45)

        self.next_slide(notes=(
            "The three-bit circuit illustrates how to read a word. To obtain a total PPP "
            "family, take n = 2^k input locations with independent uniform k-bit words "
            "and map the all-ones word to the all-zeros word, leaving n−1 outputs. "
            "Two independent mapped words agree with probability (n+2)/n², at most 2/n. "
            "Even an adaptive algorithm that can read entire words sees independent "
            "fresh words at each new location. Reveal the two output locations too if "
            "needed to verify a guessed pair. The union bound over at most q+2 words "
            "gives success probability at most 2 times binomial(q+2, 2) divided by n. "
            "Thus constant success probability needs order sqrt(n) queries, exponential "
            "in k. See [TFNP in the Random Oracle Model, Section 1.2.1]"
            "(https://arxiv.org/html/2611.05308v1#S1.SS2.SSS1)."
        ))
        template = TexTemplate()
        template.add_to_preamble(
            r"\usepackage{amsthm}"
            r"\newtheorem*{claim}{Claim}"
            r"\newtheorem*{observation}{Observation}"
        )
        claim = Tex(
            r"\begin{minipage}{0.88\textwidth}\raggedright\hyphenpenalty=10000"
            r"\begin{claim}"
            r"$\mathsf{PPP}^{\mathrm{ROM}}\ne\mathsf{FP}^{\mathrm{ROM}}$. "
            r"A solver must query $\Omega(\sqrt{n})$ ROM locations to find a collision "
            r"with constant probability, where $n$ is the number of input locations."
            r"\end{claim}"
            r"\end{minipage}",
            tex_template=template, font_size=38, color=BLACK,
        ).scale_to_fit_width(10.6).move_to((0, -0.12, 0))
        claim_frame = SurroundingRectangle(
            claim, buff=0.37, corner_radius=0.12, color=WITNESS_COLOR, stroke_width=2,
        )
        claim_heading = rom_heading("Collision query lower bound")
        totality = Tex(
            r"For PPP, map the all-ones word to the all-zeros word, leaving $n-1$ outputs.",
            font_size=27, color=EDGE_COLOR,
        ).next_to(claim_frame, DOWN, buff=0.36)
        self.play(FadeOut(VGroup(heading, circuit, highlights, equations, lookup_goal)), run_time=0.45)
        self.play(FadeIn(claim_heading), FadeIn(claim), Draw(claim_frame), FadeIn(totality),
                  run_time=0.9)
        self.wait(0.8)

        self.next_slide(notes=(
            "Use the uniform random oracle itself as the input. A polynomial-time "
            "solver with oracle access can make only polynomially many queries, "
            "so a black-box query lower bound on uniform input rules it out. "
            "See [TFNP in the Random Oracle Model, Section 2.1]"
            "(https://arxiv.org/html/2611.05308v1#S2.SS1)."
        ))
        observation = Tex(
            r"\begin{minipage}{0.88\textwidth}\raggedright\hyphenpenalty=10000"
            r"\begin{observation}"
            r"To show ROM hardness, it suffices to show black-box hardness "
            r"on uniformly random input."
            r"\end{observation}"
            r"\end{minipage}",
            tex_template=template, font_size=38, color=BLACK,
        ).scale_to_fit_width(10.6).move_to(claim)
        observation_frame = SurroundingRectangle(
            observation, buff=0.37, corner_radius=0.12, color=WITNESS_COLOR, stroke_width=2,
        )
        observation_heading = rom_heading("Black-box hardness in the ROM")
        self.play(FadeOut(VGroup(claim_heading, claim, totality), shift=UP * 0.12), run_time=0.4)
        self.play(
            FadeIn(observation_heading, shift=UP * 0.12),
            FadeIn(observation),
            Transform(claim_frame, observation_frame),
            run_time=0.65,
        )
        self.wait(0.8)

        self.known_rom_hardness()

    def known_rom_hardness(self):
        heading = VGroup(
            Tex("Known TFNP hardness", font_size=43, color=BLACK),
            Tex("in the ROM", font_size=43, color=BLACK),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        heading.to_edge(UP, buff=0.53).set_x(-6.53, direction=LEFT)
        subtitle = Tex("Average-case hardness before this work", font_size=29, color=EDGE_COLOR)
        subtitle.next_to(heading, DOWN, aligned_edge=LEFT, buff=0.26)
        badges = {
            name: class_badge(name).scale(1.2).move_to(position)
            for name, position in CLASS_POSITIONS.items()
        }
        factor_arrows, factor_citation = factor_annotations(badges)
        diagram = VGroup(
            *badges.values(), class_inclusion_arrows(badges), factor_arrows, factor_citation,
        )

        ppp = hardness_check(QUESTION_COLOR).next_to(badges["PPP"], UP, buff=0.11).shift(LEFT * 0.48)
        pls = hardness_check(QUESTION_COLOR)
        pls_citation = Tex("[BG20]", font_size=24, color=BLACK)
        pls_mark = VGroup(pls, pls_citation).arrange(RIGHT, aligned_edge=DOWN, buff=0.12)
        pls_citation.shift(UP * 0.025)
        pls_mark.next_to(badges["PLS"], DOWN, buff=0.24).shift(RIGHT * 0.11)
        counting = conditional_hardness(
            badges["UEoPL"], LEFT, r"If \#SAT is hard on average",
            "[CHKPRR19, Thm.~2]",
        )

        self.next_slide(notes=(
            "Prior average-case hardness results in the ROM. Gray arrows show class inclusions. "
            "Red checks indicate hardness with the random oracle alone. Purple checks indicate "
            "hardness in the ROM under the stated additional assumptions. "
            "[TFNP in the Random Oracle Model, Introduction](https://arxiv.org/html/2611.05308v1#S1)."
        ))
        previous_slide = Group(*self.mobjects)
        self.play(FadeOut(previous_slide), FadeIn(heading), FadeIn(subtitle),
                  FadeIn(diagram), run_time=0.7)

        self.next_slide(notes=(
            "PPP is hard by the collision query lower bound just shown. PWPP also has "
            "a ROM collision lower bound. "
            "[TFNP in the Random Oracle Model, Section 1.2.1]"
            "(https://arxiv.org/html/2611.05308v1#S1.SS2.SSS1)."
        ))
        self.play(Draw(ppp), run_time=0.48)

        self.next_slide(notes=(
            "Bitansky and Gerichter prove average-case PLS hardness in the ROM using proofs "
            "of sequential work. [On the Cryptographic Hardness of Local Search, ITCS 2020]"
            "(https://doi.org/10.4230/LIPIcs.ITCS.2020.6)."
        ))
        self.play(Draw(pls), FadeIn(pls_citation), run_time=0.48)

        self.next_slide(notes=(
            "Assume #SAT is hard on average. Choudhuri et al., Theorem 2, apply Fiat–Shamir "
            "to sum-check in the ROM. The unique-line formulation follows the construction "
            "in Bitansky et al., Section 3.1 and Appendix B. "
            "[Choudhuri et al., STOC 2019](https://eprint.iacr.org/2019/549). "
            "[Bitansky et al., TCC 2022](https://eprint.iacr.org/2022/1272)."
        ))
        self.play(Draw(counting[0]), FadeIn(counting[1]), run_time=0.55)
        self.wait(0.35)

        self.our_results(VGroup(heading, subtitle), badges, ppp, pls)

    def our_results(self, previous_title, badges, ppp_check, pls_check):
        heading = Tex("Our results", font_size=43, color=BLACK)
        heading.align_to(previous_title, UP).align_to(previous_title, LEFT)
        highlight = result_highlight()
        checks = {
            name: Group(highlight.copy(), hardness_check(QUESTION_COLOR)).next_to(badges[name], side, buff=0.05)
            for name, side in (
                ("PPAD", LEFT), ("EoPL", LEFT), ("PWPP", UP), ("PPA", LEFT), ("TFNP", RIGHT),
            )
        }
        checks["PWPP"].shift(RIGHT * 0.45 + DOWN * 0.10)
        superclass_marks = Group(
            highlight.copy().move_to(ppp_check), highlight.copy().move_to(pls_check),
            checks["PWPP"], checks["PPA"], checks["TFNP"],
        )
        equality = Tex(
            r"$=\mathsf{PLS}\cap\mathsf{PPAD}$", r"\enspace [GHJMPRT22]",
            font_size=29, color=BLACK,
        )
        equality[1].scale(0.75, about_edge=LEFT).set_color(EDGE_COLOR)
        equality.next_to(badges["EoPL"], RIGHT, buff=0.16)

        green = "#24733D"
        cross = Group(highlight.copy(), MathTex(r"\times", font_size=49, color=green))
        query_label = Tex("UEoPL has an efficient query algorithm", font_size=29, color=green)
        query_background = SurroundingRectangle(
            query_label, buff=0.14, corner_radius=0.07,
            stroke_width=0, fill_color=green, fill_opacity=0.16,
        )
        query_callout = Group(cross, VGroup(query_background, query_label)).arrange(RIGHT, buff=0.13)
        query_callout.move_to((-6.53, -1.33, 0), aligned_edge=LEFT)

        self.next_slide(notes=(
            "The diagram summarizes the paper's average-case hardness results in the ROM. "
            "[TFNP in the Random Oracle Model, Section 1.1]"
            "(https://arxiv.org/html/2611.05308v1#S1.SS1)."
        ))
        self.play(FadeOut(previous_title), FadeIn(heading), run_time=0.65)

        self.next_slide(notes=(
            "Theorem 1 gives an efficiently samplable distribution of PPAD instances. "
            "Any solver making polynomially many queries succeeds with negligible probability. "
            "[TFNP in the Random Oracle Model, Section 3]"
            "(https://arxiv.org/html/2611.05308v1#S3)."
        ))
        self.play(FadeIn(checks["PPAD"]), run_time=0.45)

        self.next_slide(notes=(
            "Göös et al. identify EoPL with the intersection of PLS and PPAD. "
            "An or-composition of the hard PLS and PPAD problems gives hardness of the "
            "intersection, as stated in Corollary 14. "
            "[Further Collapses in TFNP, CCC 2022](https://doi.org/10.4230/LIPIcs.CCC.2022.33). "
            "[TFNP in the Random Oracle Model, Section 3.5]"
            "(https://arxiv.org/html/2611.05308v1#S3.SS5)."
        ))
        self.play(FadeIn(equality), run_time=0.35)
        self.play(FadeIn(checks["EoPL"]), run_time=0.4)

        self.next_slide(notes=(
            "Hardness of EoPL extends to every superclass shown. PPAD already has a check "
            "from Theorem 1. The yellow highlights also mark PLS, PWPP, PPP, PPA and TFNP."
        ))
        self.play(FadeIn(superclass_marks),
                  ppp_check.animate.set_z_index(1), pls_check.animate.set_z_index(1),
                  run_time=0.6)

        self.next_slide(notes=(
            "Theorem 15 gives a solver for every polynomial-time samplable distribution of "
            "UEoPL instances. It succeeds with probability at least 2/3 using polynomially many "
            "oracle queries and may use unbounded computation. "
            "[TFNP in the Random Oracle Model, Section 4]"
            "(https://arxiv.org/html/2611.05308v1#S4)."
        ))
        self.play(FadeIn(query_callout), run_time=0.55)
        self.wait(0.35)

        pwpp_separation = dashed_arrow(
            badges["PWPP"].get_right() + UP * 0.12, badges["PLS"].get_left() + UP * 0.16,
            color=QUESTION_COLOR,
        )
        ppa_separation = dashed_arrow(
            badges["PPA"].get_bottom() + RIGHT * 0.12,
            badges["PLS"].get_top() + LEFT * 0.35,
            color=QUESTION_COLOR, control_points=((1.30, 1.55, 0), (5.70, 2.15, 0)),
        )
        separation_label = Tex(
            "Red dashed arrows mark public-coin separations",
            font_size=26, color=QUESTION_COLOR,
        ).next_to(heading, DOWN, aligned_edge=LEFT, buff=0.24)
        self.next_slide(notes=(
            "Theorem 36 rules out efficient public reductions from PWPP to PLS in the ROM. "
            "Theorem 39 gives the corresponding separation from PPA to PLS. Under a public "
            "reduction, the random oracle supplies all the randomness. "
            "[TFNP in the Random Oracle Model, Sections 5.3–5.4]"
            "(https://arxiv.org/html/2611.05308v1#S5.SS3)."
        ))
        self.play(FadeIn(separation_label), Draw(pwpp_separation), run_time=0.55)
        self.play(Draw(ppa_separation), run_time=0.65)
        self.wait(0.35)


PPA_EDGES = (
    (0, 1), (1, 2), (1, 2), (1, 2),
    (2, 3), (3, 4), (4, 5), (5, 2),
    (6, 7), (7, 8), (8, 9), (9, 6),
    (2, 6), (3, 6), (3, 7), (4, 7),
    (4, 8), (5, 8), (5, 9), (2, 9),
)
PPA_POSITIONS = (
    (-6.24, 1.22, 0), (-5.08, 1.22, 0), (-2.34, 1.22, 0),
    (5.12, 1.72, 0), (5.12, -1.86, 0), (-2.34, -1.86, 0),
    (1.55, 1.04, 0), (3.18, -0.11, 0), (1.55, -1.20, 0),
    (-0.44, -0.11, 0),
)
PPA_LETTERS = ascii_uppercase[:len(PPA_EDGES)]
PPA_INCIDENCE = tuple(
    tuple(letter for letter, edge in zip(PPA_LETTERS, PPA_EDGES) if vertex in edge)
    for vertex in range(len(PPA_POSITIONS))
)
PPA_MONOMIAL = ("B", "C", "D")
PPA_BLOB_COLOR = "#819AB4"
PPA_PLANTED_COLOR = FACTOR_REDUCTION_COLOR
PPA_COIN_COUNT = 3
PPA_OVERVIEW = (
    "[TFNP in the Random Oracle Model, §2.2]"
    "(https://arxiv.org/html/2611.05308v1#S2.SS2)"
)


def ppa_vertex(label, *, color=EDGE_COLOR, radius=0.20, font_size=24):
    outline = Circle(
        radius=radius, stroke_color=color, stroke_width=2.1,
        fill_color=WHITE, fill_opacity=1,
    )
    glyph = MathTex(label, font_size=font_size, color=BLACK).move_to(outline)
    return VGroup(outline, glyph)


def ppa_graph():
    nodes = VGroup(*[
        ppa_vertex(str(index + 1), color=PPA_PLANTED_COLOR if index == 0 else EDGE_COLOR)
        .move_to(point)
        for index, point in enumerate(PPA_POSITIONS)
    ])
    # Three parallel edges give the dual two hyperedges with a shared triple.
    angles = (0, 0.96, 0, -0.96)
    edges = VGroup(*[
        ArcBetweenPoints(PPA_POSITIONS[start], PPA_POSITIONS[end],
                         angle=angles[index], color=EDGE_COLOR, stroke_width=2.7)
        if index in (1, 3)
        else Line(PPA_POSITIONS[start], PPA_POSITIONS[end], color=EDGE_COLOR, stroke_width=2.7)
        for index, (start, end) in enumerate(PPA_EDGES)
    ])
    labels = VGroup(*[
        MathTex(letter, font_size=29, color=PUBLIC_KEY_COLOR)
        .set_stroke(WHITE, width=6, background=True)
        .move_to(edge.point_from_proportion(0.50) + UP * (0.22 if index == 0 else 0))
        for index, (letter, edge) in enumerate(zip(PPA_LETTERS, edges))
    ])
    return VGroup(edges, nodes, labels)


def ppa_polygon(boundary, color, opacity):
    return Polygon(
        *((x, y, 0) for x, y in list(boundary.exterior.coords)[:-1]),
        stroke_color=color, stroke_width=1.4, stroke_opacity=0.67,
        fill_color=color, fill_opacity=opacity,
    )


def ppa_blob(points, color=PPA_BLOB_COLOR, *, margin=0.29, opacity=0.11):
    # Rounded convex-hull primitive from sampling-slides/lonely_tfnp_scene.py.
    hull = MultiPoint([(float(point[0]), float(point[1])) for point in points])
    return ppa_polygon(hull.convex_hull.buffer(margin, quad_segs=6), color, opacity)


def ppa_hypergraph():
    edges, _, _ = ppa_graph()
    paths = []
    for index, edge in enumerate(edges):
        points = np.array([edge.point_from_proportion(t) for t in np.linspace(0, 1, 17)])
        points[:, 0] = 1.04 * points[:, 0] + 0.45
        points[:, 1] = 0.45 * points[:, 1] + 0.48
        if index in (1, 3):
            points[:, 1] += (0.32 if index == 3 else -0.32) * np.sin(np.linspace(0, np.pi, 17))
        elif index in (4, 6):
            points[:, 1] += (0.25 if index == 4 else -0.23) * np.sin(np.linspace(0, np.pi, 17))
        paths.append(points)

    points = dict(zip(PPA_LETTERS, (path[8] for path in paths)))
    blobs = VGroup(ppa_blob([points["A"]], PPA_PLANTED_COLOR, margin=0.245, opacity=0.20))
    for vertex in range(1, len(PPA_POSITIONS)):
        arms = []
        for (start, end), path in zip(PPA_EDGES, paths):
            if start == vertex:
                arms.append(path[:9, :2])
            elif end == vertex:
                arms.append(path[8:, :2])
        boundary = MultiLineString(arms).buffer(0.219, quad_segs=6)
        blobs.add(ppa_polygon(boundary, PPA_BLOB_COLOR, 0.085))

    nodes = VGroup(*[
        ppa_vertex(letter, color=PPA_PLANTED_COLOR if letter == "A" else EDGE_COLOR, radius=0.17)
        .move_to(point)
        for letter, point in points.items()
    ]).set_z_index(2)
    return blobs, nodes, points


def ppa_edge_icon(color=WITNESS_COLOR):
    return ppa_blob((LEFT * 0.20, RIGHT * 0.20), color, margin=0.11, opacity=0.24)


def ppa_input_domain(vector=False):
    base = MathTex(
        rf"(\{{0,1\}}^{{{PPA_COIN_COUNT}}})" if vector else r"\{0,1\}",
        font_size=34, color=BLACK,
    )
    nodes = VGroup(
        ppa_vertex("A", radius=0.14, font_size=16),
        ppa_vertex("B", radius=0.14, font_size=16),
        MathTex(r"\cdots", font_size=22, color=EDGE_COLOR),
        ppa_vertex("T", radius=0.14, font_size=16),
    ).arrange(RIGHT, buff=0.07)
    nodes.next_to(base, RIGHT, buff=0.06).align_to(base, UP).shift(UP * 0.15)
    return VGroup(base, nodes)


def ppa_xor(index, *, font_size=34):
    operator = MathTex(r"\bigoplus", font_size=font_size, color=BLACK)
    index.next_to(operator, DOWN, buff=0.04)
    return Group(operator, index)


def ppa_problem(kind, y):
    given = Tex("Given", font_size=34, color=BLACK)
    domain = ppa_input_domain(vector=kind == "vectors")
    label = "find a non-first" if kind == "parity" else "find an edge"
    find = Tex(label, font_size=34, color=BLACK)
    edge = ppa_edge_icon()
    with_label = Tex("with", font_size=34, color=BLACK)
    index = VGroup(MathTex(r"v\in", font_size=25, color=BLACK), ppa_edge_icon())
    index.arrange(RIGHT, buff=0.08)

    if kind == "heads":
        condition = Group(
            Tex("all", font_size=34, color=BLACK),
            ProjectedCoin(1, (0, 0, 0), 0.32),
            Tex("on", font_size=34, color=BLACK),
            edge.copy(),
        ).arrange(RIGHT, buff=0.14)
    else:
        value = MathTex(rf"v=0^{{{PPA_COIN_COUNT}}}" if kind == "vectors" else r"v=1",
                        font_size=35, color=BLACK)
        xor = ppa_xor(index)
        condition = Group(xor, value).arrange(RIGHT, buff=0.15)
        value.match_y(xor[0])

    parts = [given, domain]
    if kind == "parity":
        parts.append(MathTex(r"(A=1)", font_size=29, color=PPA_PLANTED_COLOR))
    parts.extend((find, edge, with_label, condition))
    statement = Group(*parts).arrange(RIGHT, buff=0.17)
    condition_baseline = condition[0][0] if kind != "heads" else condition[0]
    for part, baseline in ((domain, domain[0]), (condition, condition_baseline)):
        part.shift((given.get_y() - baseline.get_y()) * UP)
    return statement.move_to((0, y, 0))


def ppa_probability():
    heads = ProjectedCoin(1, (0, 0, 0), 0.32)
    subscript = MathTex("v", font_size=23, color=BLACK).next_to(heads, DR, buff=0.015)
    xor = ppa_xor(MathTex(r"v\in e", font_size=25, color=BLACK), font_size=38)
    probability = Group(
        MathTex(r"\forall e\ne e^*\qquad\Pr\Bigl[", font_size=37, color=BLACK),
        xor, Group(heads, subscript),
        MathTex(r"=1\Bigr]=\tfrac12", font_size=37, color=BLACK),
    ).arrange(RIGHT, buff=0.13)
    xor.shift((probability[0].get_y() - xor[0].get_y()) * UP)
    heads_and_index = probability[2]
    heads_and_index.shift((probability[0].get_y() - heads.get_y()) * UP)
    return probability.move_to((0, -2.46, 0))


def ppad_star_bit(value, coordinate, *, font_size):
    colors = (PUBLIC_KEY_COLOR, IO_COLOR, FACTOR_REDUCTION_COLOR)
    glyph, color = {
        None: (r"\star", EDGE_COLOR),
        0: (r"\cdot", "#A7B2BB"),
        1: (r"\bigstar", colors[coordinate]),
    }[value]
    return MathTex(glyph, font_size=font_size, color=color)


class TFNPPPADHardness(Slide):
    def construct(self):
        self.wait_time_between_slides = 0.17
        self.next_slide(notes=(
            "Introduce the PPAD hardness result in the random oracle model."
        ))
        title = Tex("PPA", "D", " hardness in the ROM", font_size=52, color=BLACK)
        title.to_edge(UP, buff=0.49)
        letter_d = title[1]
        strike = Line(
            letter_d.get_corner(DOWN + LEFT) + LEFT * 0.04,
            letter_d.get_corner(UP + RIGHT) + RIGHT * 0.04,
            color=QUESTION_COLOR, stroke_width=4.8,
        )
        self.play(FadeIn(title), run_time=0.50)
        self.next_slide(notes='Start with PPA, where parity modulo two gives the simpler totality argument.')
        self.play(Draw(strike), run_time=0.45)
        self.wait(0.65)

        equation_blobs, equations, terms, contradiction, assumption, field = self.parity_proof()
        blobs, nodes, points = ppa_hypergraph()
        statement, first_label = self.to_hypergraph(
            equation_blobs, equations, terms, contradiction, assumption, field,
            blobs, nodes, points,
        )
        coins, captions, bits, probability = self.toss_oracle(blobs, nodes, points)
        yz_statement, goal = self.yamakawa_zhandry(
            blobs, coins, captions, bits, first_label, statement, probability,
        )
        chrome = VGroup(title, strike, goal)
        example_index = 1
        self.vector_xor(blobs, coins, captions, points, yz_statement, example_index)
        polynomial, field = self.polynomial_system(chrome, blobs, points, example_index)
        monomial, occurrences = self.expand_product(chrome, polynomial, field, example_index)
        self.count_containing_edges(chrome, monomial, occurrences)
        self.evenness_condition(title, strike)
        spread_diagram = self.well_spread(title, strike)
        self.query_labels(*spread_diagram)
        self.ppa_summary(title, strike)
        self.ppad_predicate(title, strike)

    def parity_proof(self):
        self.next_slide(notes=(
            "PPA asks for another odd-degree vertex given a known odd-degree vertex. "
            "Here vertex 1 is selected. The graph has ten vertices and twenty labeled edges. "
            "With every edge present, vertex 3 is the other odd-degree vertex. "
            f"{PPA_OVERVIEW}"
        ))
        recall = Tex("Given an odd-degree vertex, find another.", font_size=35, color=BLACK)
        recall.move_to((0, 2.22, 0))
        graph = ppa_graph()
        paths, nodes, edge_labels = graph
        nodes.set_z_index(2)
        edge_labels.set_z_index(2)
        graph_caption = Tex("10 vertices, 20 edges", font_size=26, color=EDGE_COLOR)
        graph_caption.move_to((0, -2.20, 0))
        given = Tex("given", font_size=25, color=PPA_PLANTED_COLOR)
        given.next_to(nodes[0], DOWN, buff=0.18)
        self.play(FadeIn(recall), Draw(paths), FadeIn(nodes), FadeIn(graph_caption),
                  FadeIn(given), run_time=0.75)
        self.play(FadeIn(edge_labels), run_time=0.55)
        self.wait(0.45)

        self.next_slide(notes=(
            "Assume that only the given vertex is odd. Edge variables indicate which edges "
            "are present. The sum of the variables on incident edges gives the degree modulo "
            "two. Its prescribed value at vertex 1 is one."
        ))
        assumption = Tex(r"Assume only vertex $1$ is odd.", font_size=35, color=BLACK)
        assumption.move_to(recall)
        field = MathTex(r"\mathbb F_2", font_size=29, color=EDGE_COLOR).move_to((5.98, 2.22, 0))
        self.remove(paths, nodes, edge_labels, given)
        self.add(graph.add(given))
        smaller_graph = graph.copy().scale_to_fit_width(6.40).move_to((3.38, 0.02, 0))
        self.play(
            Transform(graph, smaller_graph), ReplacementTransform(recall, assumption),
            FadeOut(graph_caption), FadeIn(field), run_time=0.80,
        )

        equations = VGroup()
        operators = VGroup()
        terms = {letter: [] for letter in PPA_LETTERS}
        edge_index = {letter: i for i, letter in enumerate(PPA_LETTERS)}
        highlight = VGroup()
        for index, incident in enumerate(PPA_INCIDENCE):
            color = PPA_PLANTED_COLOR if index == 0 else WITNESS_COLOR
            previous = highlight
            highlight = VGroup(*[
                paths[edge_index[letter]].copy().set_stroke(color, width=4.6).set_z_index(1)
                for letter in incident
            ])
            node = nodes[index]
            highlight.add(SurroundingRectangle(
                node, corner_radius=0.10, buff=0.048, color=color, stroke_width=2.5,
            ).set_z_index(3))
            highlight_change = [FadeOut(previous)] if len(previous) else []
            self.play(*highlight_change, FadeIn(highlight), run_time=0.32)

            lhs = VGroup(*[
                MathTex(letter, font_size=31, color=PUBLIC_KEY_COLOR) for letter in incident
            ])
            pluses = VGroup(*[
                MathTex("+", font_size=29, color=EDGE_COLOR) for _ in incident[1:]
            ])
            rhs = MathTex("=1" if index == 0 else "=0", font_size=30,
                          color=PPA_PLANTED_COLOR if index == 0 else BLACK)
            ordered = [lhs[0]]
            for plus, term in zip(pluses, lhs[1:]):
                ordered.extend((plus, term))
            ordinary = VGroup(*ordered, rhs).arrange(RIGHT, buff=0.105)
            ordinary.move_to((-6.13, 1.60 - 0.43 * index, 0), aligned_edge=LEFT)
            equations.add(VGroup(lhs, rhs))
            operators.add(*pluses)
            for letter, term in zip(incident, lhs):
                terms[letter].append(term)
            self.play(*[
                TransformFromCopy(edge_labels[edge_index[letter]], term)
                for letter, term in zip(incident, lhs)
            ], FadeIn(rhs), *(FadeIn(plus) for plus in pluses), run_time=0.57)

            if index < len(PPA_INCIDENCE) - 1:
                next_vertex = index + 2
                joined = ", ".join(PPA_INCIDENCE[index + 1])
                self.next_slide(notes=(
                    f"Vertex {next_vertex} is incident to {joined}. "
                    "Copy those labels into the next equation and set its parity to zero."
                ))

        self.next_slide(notes=(
            "Line up the terms in twenty columns, one per edge variable. Each row is "
            "one of the original equations. Empty cells contribute zero."
        ))
        column_x = {letter: -5.63 + 0.58 * i for i, letter in enumerate(PPA_LETTERS)}
        row_y = [1.38 - 0.34 * i for i in range(len(PPA_INCIDENCE))]
        left = column_x[PPA_LETTERS[0]] - 0.29
        right = column_x[PPA_LETTERS[-1]] + 0.29
        top = row_y[0] + 0.17
        bottom = row_y[-1] - 0.17
        grid = VGroup(*[
            Line((x, top, 0), (x, bottom, 0),
                 stroke_width=1, color="#DDE4EA")
            for x in (left, *(x + 0.29 for x in column_x.values()))
        ], *[
            Line((left, y, 0), (right, y, 0), stroke_width=1, color="#E8EDF1")
            for y in (top, *(y - 0.17 for y in row_y))
        ])
        locations = {
            term: np.array((column_x[letter], y, 0))
            for (lhs, _), incident, y in zip(equations, PPA_INCIDENCE, row_y)
            for letter, term in zip(incident, lhs)
        }
        self.play(
            FadeOut(graph), FadeOut(highlight), FadeOut(operators), FadeIn(grid),
            *(term.animate.scale(26 / 31).move_to(point) for term, point in locations.items()),
            *(rhs.animate.scale(25 / 30).move_to((6.06, y, 0))
              for (_, rhs), y in zip(equations, row_y)),
            run_time=1.17,
        )

        self.next_slide(notes=(
            "When summing the equations, collect the two occurrences of each variable "
            "at the top of its column. Every column has a pair because each edge has two endpoints."
        ))
        sum_label = Tex("Add the equations", font_size=30, color=BLACK)
        sum_label.move_to(assumption)
        self.play(ReplacementTransform(assumption, sum_label), *[
            term.animate.set_y(row_y[slot]).set_color(WITNESS_COLOR)
            for pair in terms.values() for slot, term in enumerate(pair)
        ], run_time=1.03)
        boxes = VGroup(*[
            SurroundingRectangle(
                VGroup(*pair), buff=0.069, corner_radius=0.065,
                color=WITNESS_COLOR, stroke_width=1.1, fill_color=WITNESS_COLOR, fill_opacity=0.075,
            ).set_z_index(-1)
            for pair in terms.values()
        ])
        self.play(FadeIn(boxes), run_time=0.35)

        self.next_slide(notes=(
            "Each pair cancels modulo two. The right-hand sides sum to one, "
            "so the assumption gives a contradiction."
        ))
        rule = Line((-6.00, -1.92, 0), (6.40, -1.92, 0), color=EDGE_COLOR, stroke_width=2)
        zeroes = VGroup(*[
            MathTex("0", font_size=27, color=WITNESS_COLOR).move_to((x, -2.20, 0))
            for x in column_x.values()
        ])
        rhs_one = MathTex("=1", font_size=27, color=PPA_PLANTED_COLOR).move_to((6.06, -2.20, 0))
        self.play(Draw(rule), FadeIn(zeroes), TransformFromCopy(equations[0][1], rhs_one),
                  run_time=0.65)
        contradiction = MathTex(r"0=1", font_size=48, color=QUESTION_COLOR)
        contradiction.move_to((0, -2.89, 0))
        self.play(FadeIn(contradiction), run_time=0.55)

        self.next_slide(notes=(
            "Put each variable back in its original row, then read the rows as hyperedges. "
            "Now the capital letters are vertices and the ten rows become the edges."
        ))
        self.play(
            FadeOut(VGroup(zeroes, rhs_one, rule, grid, boxes)),
            *(term.animate.set_color(PUBLIC_KEY_COLOR).move_to(point)
              for term, point in locations.items()),
            run_time=0.75,
        )
        equation_blobs = VGroup(*[
            ppa_blob([term.get_center() for term in lhs],
                     PPA_PLANTED_COLOR if index == 0 else PPA_BLOB_COLOR,
                     margin=0.14, opacity=0.17)
            for index, (lhs, _) in enumerate(equations)
        ])
        return equation_blobs, equations, terms, contradiction, sum_label, field

    def to_hypergraph(self, equation_blobs, equations, terms, contradiction,
                      assumption, field, blobs, nodes, points):
        self.play(FadeIn(equation_blobs), FadeOut(contradiction), run_time=0.5)
        equation_blobs.set_z_index(-1)
        self.play(
            FadeOut(assumption), FadeOut(field),
            *(FadeOut(rhs) for _, rhs in equations),
            run_time=0.45,
        )
        self.next_slide(notes='Merge both copies of each letter into one hypergraph vertex. The first edge is excluded from the answers.')
        self.play(
            *(Transform(old, new) for old, new in zip(equation_blobs, blobs)),
            *(term.animate.move_to(points[letter])
              for letter, pair in terms.items() for term in pair),
            run_time=1.5,
        )
        self.remove(equation_blobs)
        self.add(blobs)
        first_label = MathTex(r"e^*", font_size=29, color=PPA_PLANTED_COLOR)
        first_label.next_to(nodes[0], UP, buff=0.23)
        statement = ppa_problem("parity", -1.61)
        self.play(
            *(FadeOut(term) for pair in terms.values() for term in pair),
            FadeIn(nodes), FadeIn(first_label), FadeIn(statement), run_time=0.58,
        )
        self.wait(1.15)
        return statement, first_label

    def toss_oracle(self, blobs, nodes, points):
        self.next_slide(notes=(
            "Heads is 1 and tails is 0. Keep A fixed to heads and independently toss "
            "the other coins. The animated outcome is one illustrative sample. For "
            "every non-first hyperedge at least one unfixed fair bit remains, so its "
            "XOR is a fair bit. Teal highlights mark precisely the solution "
            "hyperedges for this toss. "
            f"{PPA_OVERVIEW}"
        ))
        rng = Random(22)
        bits = dict(zip(PPA_LETTERS, [1] + [rng.randrange(2) for _ in PPA_LETTERS[1:]]))
        coins = Group(*[
            ProjectedCoin(1, point, 0.38).set_z_index(4) for point in points.values()
        ])
        captions = VGroup(*[
            MathTex(letter, font_size=22,
                    color=PPA_PLANTED_COLOR if letter == "A" else EDGE_COLOR)
            .next_to(coin, DOWN, buff=0.08)
            for letter, coin in zip(PPA_LETTERS, coins)
        ]).set_z_index(4)
        self.play(FadeOut(nodes), FadeIn(coins), FadeIn(captions), run_time=0.56)
        self.next_slide(notes='Keep A fixed and toss the other 19 coins.')
        self.play(*[
            Succession(Wait(0.035 * (index % 5)), coin.toss_to(bits[letter]))
            for index, (letter, coin) in enumerate(zip(PPA_LETTERS[1:], coins[1:]))
        ], run_time=1.4)
        solutions = [
            blob for blob, incident in zip(blobs[1:], PPA_INCIDENCE[1:])
            if sum(bits[letter] for letter in incident) % 2
        ]
        self.next_slide(notes='Each eligible edge has an independent fair bit, so its parity is one with probability one half.')
        probability = ppa_probability()
        self.play(
            *(blob.animate.set_fill(WITNESS_COLOR, opacity=0.26)
              .set_stroke(WITNESS_COLOR, width=2.5, opacity=0.92) for blob in solutions),
            FadeIn(probability), run_time=0.70,
        )
        self.wait(1.4)
        return coins, captions, bits, probability

    def yamakawa_zhandry(self, blobs, coins, captions, bits, first_label, statement, probability):
        self.next_slide(notes=(
            "Change the predicate to the Yamakawa–Zhandry all-equal-to-a-fixed-bit test. "
            "Heads replaces the paper's all-zero convention by complementing the bits. "
            "Each coin is now free. Highlight the all-heads hyperedges, then show the "
            "all-tails labeling as a counterexample to totality. This small hypergraph "
            "illustrates the predicates. The paper's query lower bound uses a different, "
            "well-spread hypergraph. "
            f"{PPA_OVERVIEW}"
        ))
        yz_heading = Tex("Yamakawa--Zhandry", font_size=35, color=BLACK)
        yz_heading.move_to((0, 2.21, 0))
        yz_statement = ppa_problem("heads", -1.61)
        all_heads = [all(bits[letter] for letter in incident) for incident in PPA_INCIDENCE]
        self.play(
            FadeOut(statement), FadeIn(yz_statement), FadeOut(probability),
            FadeIn(yz_heading), FadeOut(first_label),
            *(blob.animate.set_fill(
                WITNESS_COLOR if passes else PPA_BLOB_COLOR,
                opacity=0.26 if passes else 0.11,
            ).set_stroke(
                WITNESS_COLOR if passes else PPA_BLOB_COLOR,
                width=2.5 if passes else 1.4, opacity=0.92 if passes else 0.67,
            ) for blob, passes in zip(blobs, all_heads)),
            captions[0].animate.set_color(EDGE_COLOR),
            run_time=0.75,
        )
        self.next_slide(notes="Set all coins to tails to give an instance without an all-heads edge.")
        self.play(
            *(coin.toss_to(0) for coin in coins if coin.bit),
            *(blob.animate.set_fill(PPA_BLOB_COLOR, opacity=0.11)
              .set_stroke(PPA_BLOB_COLOR, width=1.4, opacity=0.67)
              for blob, passes in zip(blobs, all_heads) if passes),
            run_time=1.15,
        )
        stamp_text = Tex(r"\textbf{Not total!}", font_size=65, color=QUESTION_COLOR)
        stamp_box = SurroundingRectangle(
            stamp_text, corner_radius=0.18, buff=0.30, stroke_width=5,
            color=QUESTION_COLOR, fill_color=WHITE, fill_opacity=1,
        )
        stamp = VGroup(stamp_box, stamp_text).rotate(13 * DEGREES)
        stamp.move_to((0.10, 0.43, 0)).set_z_index(8)
        self.play(FadeIn(stamp, scale=1.17), run_time=0.38)
        self.wait(1.25)

        self.next_slide(notes=(
            "The goal is to keep the successful-edge condition rare while making "
            "existence follow from parity. The next step replaces a single bit by "
            "a vector of independent bits."
        ))
        goal = Tex("Goal: Make the YZ problem total with a parity proof",
                   font_size=35, color=BLACK).move_to(yz_heading)
        self.play(FadeOut(stamp), ReplacementTransform(yz_heading, goal), run_time=0.63)
        self.wait(1.30)
        return yz_statement, goal

    def vector_xor(self, blobs, coins, captions, points, previous_statement, example_index):
        self.next_slide(notes=(
            "Use three coordinates in the picture, starting from the top coin and "
            "reading clockwise. In general there are "
            "ℓ coordinates. The highlighted four-vertex edge illustrates a "
            "bitwise XOR equal to zero. In the PPA construction, the number of "
            "coordinates grows with the security parameter. Plant an all-zero edge "
            "and choose a hypergraph with the appropriate evenness property. The "
            "number of zero-XOR edges is then even, so a second one exists. "
            f"{PPA_OVERVIEW}"
        ))
        example_edge = PPA_INCIDENCE[example_index]
        rng = Random(19)
        vectors = {
            letter: tuple(rng.randrange(2) for _ in range(PPA_COIN_COUNT))
            for letter in PPA_LETTERS
        }
        vectors[example_edge[-1]] = tuple(
            sum(vectors[letter][coordinate] for letter in example_edge[:-1]) % 2
            for coordinate in range(PPA_COIN_COUNT)
        )
        offsets = (
            UP * 0.124,
            RIGHT * 0.108 + DOWN * 0.062,
            LEFT * 0.108 + DOWN * 0.062,
        )
        lift = UP * 0.20
        clusters = {
            letter: Group(*[
                ProjectedCoin(bit, points[letter] + lift + offset, 0.20)
                for bit, offset in zip(vectors[letter], offsets)
            ]).set_z_index(4)
            for letter in PPA_LETTERS
        }
        statement = ppa_problem("vectors", -0.86)
        self.play(
            FadeOut(coins, shift=lift, scale=0.35), FadeOut(captions), FadeOut(previous_statement),
            blobs.animate.shift(lift),
            *(FadeIn(cluster, scale=0.30) for cluster in clusters.values()),
            FadeIn(statement), run_time=0.9,
        )
        self.play(
            blobs[example_index].animate.set_fill(WITNESS_COLOR, opacity=0.24)
            .set_stroke(WITNESS_COLOR, width=2.6, opacity=0.95),
            run_time=0.5,
        )

        self.next_slide(notes='Lay out the highlighted edge’s three coin coordinates in columns.')
        x_positions = [0.63 * (coordinate - 1) for coordinate in range(PPA_COIN_COUNT)]
        label_x = x_positions[0] - 0.63
        row_ys = [-1.48 - 0.37 * row for row in range(len(example_edge))]
        rows = [
            Group(*[
                ProjectedCoin(bit, (x, y, 0), 0.31)
                for bit, x in zip(vectors[letter], x_positions)
            ])
            for letter, y in zip(example_edge, row_ys)
        ]
        row_labels = [
            MathTex(letter, font_size=29, color=WITNESS_COLOR).move_to((label_x, y, 0))
            for letter, y in zip(example_edge, row_ys)
        ]
        self.play(*[
            FadeIn(row, target_position=clusters[letter].get_center(), scale=0.48)
            for row, letter in zip(rows, example_edge)
        ], *(FadeIn(label) for label in row_labels), run_time=0.95)
        output_y = -3.19
        result = Group(*[ProjectedCoin(0, (x, output_y, 0), 0.31) for x in x_positions])
        rule = Line((x_positions[0] - 0.26, -2.84, 0), (x_positions[-1] + 0.26, -2.84, 0),
                    color=EDGE_COLOR, stroke_width=2)
        xor = MathTex(r"\oplus", font_size=34, color=BLACK).move_to((label_x, -2.84, 0))
        zero = MathTex(rf"=0^{{{PPA_COIN_COUNT}}}", font_size=37, color=WITNESS_COLOR)
        zero.next_to(result, RIGHT, buff=0.24).match_y(result)
        marks = [
            RoundedRectangle(
                width=0.42, height=2.08, corner_radius=0.13,
                color=WITNESS_COLOR, stroke_width=1.8,
            ).move_to((x, (row_ys[0] + output_y) / 2, 0))
            for x in x_positions
        ]
        self.play(Draw(rule), FadeIn(xor), run_time=0.40)
        self.next_slide(notes='Take the XOR down each column. The two heads in each column cancel.')
        self.play(LaggedStart(*[
            Succession(FadeIn(mark, run_time=0.16), FadeIn(coin, run_time=0.21),
                       FadeOut(mark, run_time=0.16))
            for mark, coin in zip(marks, result)
        ], lag_ratio=0.78), run_time=1.4)
        self.play(FadeIn(zero), run_time=0.48)
        self.wait(2.3)

    def polynomial_system(self, chrome, blobs, points, example_index):
        self.next_slide(notes=(
            "There is one variable for each vertex and coin coordinate. Over the field "
            "with two elements, a factor is one exactly when the XOR of the bits for "
            "that coordinate is zero. The product is therefore one exactly when the "
            "edge passes. Assuming that no edge passes gives the displayed system. "
            "For the PPA construction we want the stronger polynomial identity that "
            "the sum of the products vanishes identically. After planting one passing "
            "edge, this identity forces another. The toy graph illustrates the test. "
            f"{PPA_OVERVIEW}"
        ))
        old_content = Group(*(mob for mob in self.mobjects if mob not in (*chrome, blobs)))
        nodes = VGroup(*[
            ppa_vertex(letter, radius=0.18, font_size=23)
            .move_to(np.array(point) + UP * 0.20)
            for letter, point in points.items()
        ]).set_z_index(3)
        self.play(FadeOut(old_content), FadeIn(nodes), run_time=0.6)
        variable_key = MathTex(
            r",\;".join(rf"x_{{A,{i}}}" for i in range(1, PPA_COIN_COUNT + 1)),
            font_size=38, color=PUBLIC_KEY_COLOR,
        ).move_to((-3.8, 0.04, 0))
        self.play(TransformFromCopy(nodes[0][1], variable_key), run_time=0.55)

        equations = VGroup()
        marks = VGroup()
        for index, incident in enumerate(PPA_INCIDENCE):
            column, row = divmod(index, 5)
            x, y = -6.44 + 6.66 * column, 1.45 - 0.63 * row
            label = MathTex(rf"e_{{{index + 1}}}", font_size=22, color=EDGE_COLOR)
            label.move_to((x + 0.20, y, 0))
            terms = " + ".join(rf"x_{{{letter},i}}" for letter in incident)
            polynomial = MathTex(
                rf"\textstyle\prod_{{i\in[{PPA_COIN_COUNT}]}}\bigl(1+{terms}\bigr)=0",
                font_size=25, color=BLACK,
            )
            if polynomial.width > 5.88:
                polynomial.scale_to_fit_width(5.88)
            polynomial.next_to(label, RIGHT, buff=0.19)
            polynomial.match_y(label)
            equations.add(VGroup(label, polynomial))
            marks.add(ppa_blob((label.get_center(),), margin=0.22, opacity=0.12))

        field = MathTex(r"\mathbb F_2", font_size=28, color=EDGE_COLOR).move_to((6.16, 2.20, 0))
        self.next_slide(notes='Write one product per edge, with one factor per coin coordinate.')
        self.play(
            FadeOut(nodes), FadeOut(variable_key), FadeIn(field),
            *(Transform(blob, mark) for blob, mark in zip(blobs, marks)),
            LaggedStart(*(FadeIn(eq) for eq in equations), lag_ratio=0.045),
            run_time=1.35,
        )
        total = MathTex(
            rf"\sum_{{e\in E}}\prod_{{i\in[{PPA_COIN_COUNT}]}}"
            r"\left(1+\sum_{v\in e}x_{v,i}\right)\stackrel{?}{\equiv}0",
            font_size=44, color=BLACK,
        ).move_to((0, -2.63, 0))
        self.next_slide(notes='The goal is to make this sum identically zero over the field with two elements.')
        self.play(FadeIn(total, shift=UP * 0.12), run_time=0.63)
        self.wait(1.8)
        return equations[example_index][1], field

    def expand_product(self, chrome, polynomial, field, example_index):
        self.next_slide(notes=(
            "Expand a single product by taking exactly one summand from each of the "
            "three factors. A choice of 1 contributes no variable. Here the choices "
            "give x(B,1) x(C,2) x(D,3). This monomial appears once in each individual "
            "product that contains it. We need its total coefficient to be zero in "
            "the field with two elements. The same argument applies to every monomial."
        ))
        old_content = Group(*(mob for mob in self.mobjects if mob not in (*chrome, field)))
        compact = polynomial.copy().scale(1.65).move_to((0, 1.49, 0))
        self.play(FadeOut(old_content), FadeIn(compact), run_time=0.7)
        factors = VGroup()
        choices = []
        pattern = PPA_MONOMIAL
        incident = PPA_INCIDENCE[example_index]
        for index, letter in enumerate(pattern, start=1):
            terms = [r"\bigl(", "1"]
            for vertex in incident:
                terms.extend(("+", rf"x_{{{vertex},{index}}}"))
            terms.append(r"\bigr)")
            factor = MathTex(*terms, font_size=39, color=BLACK)
            factors.add(factor)
            choice_index = 3 + 2 * incident.index(letter)
            choices.append(factor[choice_index])

        factors.arrange(RIGHT, buff=0.24)
        if factors.width > 13:
            factors.scale_to_fit_width(13)
        factors.move_to((0, 0.42, 0))
        self.play(
            FadeOut(compact, shift=UP * 0.1),
            LaggedStart(*(FadeIn(factor, shift=DOWN * 0.11) for factor in factors), lag_ratio=0.10),
            run_time=0.80,
        )
        self.remove(*factors)
        self.add(factors)
        self.next_slide(notes='Choose one variable from each factor to form a monomial.')
        selection = VGroup(*[
            SurroundingRectangle(
                choice, buff=0.065, corner_radius=0.055, stroke_width=1.3,
                color=WITNESS_COLOR, fill_color=WITNESS_COLOR, fill_opacity=0.13,
            )
            for choice in choices
        ])
        self.play(LaggedStart(*[
            Draw(box) for box in selection
        ], lag_ratio=0.18), run_time=0.87)
        self.remove(*selection)
        self.add(selection)

        monomial = MathTex(
            *(rf"x_{{{letter},{i}}}" for i, letter in enumerate(pattern, 1) if letter),
            font_size=53, color=WITNESS_COLOR,
        ).move_to((0, -1.43, 0))
        self.play(*[
            TransformFromCopy(choice, term)
            for choice, term in zip((m for m, letter in zip(choices, pattern) if letter), monomial)
        ], run_time=0.75)
        self.remove(*monomial)
        self.add(monomial)
        occurrences = Tex(
            "Need to show that the number of occurrences is 0",
            font_size=35, color=BLACK,
        )
        modulo = MathTex(r"\pmod 2", font_size=33, color=EDGE_COLOR)
        occurrences = VGroup(occurrences, modulo).arrange(RIGHT, buff=0.14)
        occurrences.move_to((0, -2.62, 0))
        self.play(FadeIn(occurrences), run_time=0.5)
        self.wait(1.65)
        return monomial, occurrences

    def count_containing_edges(self, chrome, monomial, occurrences):
        self.next_slide(notes=(
            "The three variables use different vertices and different coin coordinates. "
            "Their support is {B,C,D}. Each of e2 and e3 contributes the monomial exactly "
            "once, so its coefficient vanishes modulo two. The toy multigraph has three "
            "parallel edges between vertices 2 and 3. In its dual, those parallel edges "
            "supply the three vertices shared by the two hyperedges. This checks a "
            "particular support. The evenness condition is universal."
        ))
        old_content = Group(*(mob for mob in self.mobjects if mob not in (*chrome, monomial, occurrences)))
        blobs, nodes, points = ppa_hypergraph()
        support_set = set(PPA_MONOMIAL)
        support = MathTex(r"S=\{B,C,D\}", font_size=42, color=WITNESS_COLOR)
        support.move_to((-4.05, -1.52, 0))
        rings = VGroup(*[
            DashedVMobject(
                Circle(radius=0.205, color=WITNESS_COLOR, stroke_width=2.2)
                .move_to(points[letter]),
                num_dashes=14,
            )
            for letter in PPA_MONOMIAL
        ]).set_z_index(4)
        self.play(
            FadeOut(old_content), FadeOut(occurrences), FadeIn(blobs), FadeIn(nodes),
            monomial.animate.move_to((-4.05, -0.89, 0)), run_time=0.70,
        )
        arrow = Arrow(
            monomial.get_bottom(), support.get_top(), color=EDGE_COLOR,
            buff=0.075, stroke_width=1.6, tip_length=0.10,
        )
        self.play(FadeIn(support), Draw(arrow), FadeIn(rings), *[
            nodes[PPA_LETTERS.index(letter)][1].animate.set_color(WITNESS_COLOR)
            for letter in PPA_MONOMIAL
        ], run_time=0.55)

        self.next_slide(notes='Count the hyperedges that contain all three vertices of the support.')
        containing = [
            index for index, incident in enumerate(PPA_INCIDENCE)
            if support_set.issubset(incident)
        ]
        edge_labels = VGroup(*[
            MathTex(rf"e_{{{index + 1}}}", font_size=29, color=color).move_to(position)
            for index, color, position in zip(
                containing, (PUBLIC_KEY_COLOR, IO_COLOR), ((-4.65, 1.65, 0), (-1.98, 1.65, 0)),
            )
        ])
        count = MathTex(
            r"\#\{e:S\subseteq e\}", f"={len(containing)}",
            font_size=46, color=BLACK,
        ).move_to((2.78, -1.52, 0))
        count[1].set_color(WITNESS_COLOR)
        edge_markers = VGroup(*[
            Line(
                label.get_bottom(), target, buff=0.035, color=color, stroke_width=1.3,
            )
            for label, color, target in zip(
                edge_labels, (PUBLIC_KEY_COLOR, IO_COLOR), ((-4.48, 1.51, 0), (-2.07, 1.38, 0)),
            )
        ])
        self.play(*[
            blobs[index].animate.set_fill(color, opacity=0.20)
            .set_stroke(color, width=3, opacity=1)
            for index, color in zip(containing, (PUBLIC_KEY_COLOR, IO_COLOR))
        ], FadeIn(edge_labels), Draw(edge_markers), FadeIn(count), run_time=0.72)
        conclusion = Tex("Number of edges needs to be even", font_size=39, color=BLACK)
        conclusion.move_to((0, -2.67, 0))
        self.play(FadeIn(conclusion), run_time=0.45)
        self.wait(2.0)

    def evenness_condition(self, title, strike):
        self.next_slide(notes=(
            "The support of a monomial has at most one vertex per factor. The empty set "
            "also matters because every product contributes 1 to the constant term. "
            "In an ℓ-even hypergraph every coefficient is even, hence the sum vanishes "
            "over the field with two elements. With one planted zero-XOR edge, there "
            "must be at least one other. " + PPA_OVERVIEW
        ))
        old = self.fade_others(title, strike)
        heading = Tex(r"\textbf{Condition}", font_size=35, color=PUBLIC_KEY_COLOR)
        statement = VGroup(
            Tex(r"$G$ is $\ell$-even if every set of at most $\ell$ vertices",
                font_size=39, color=BLACK),
            Tex(r"is contained in an even number of edges.",
                font_size=39, color=WITNESS_COLOR),
        ).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        text = VGroup(heading, statement).arrange(DOWN, buff=0.23, aligned_edge=LEFT)
        if text.width > 11.7:
            text.scale_to_fit_width(11.7)
        text.move_to((0, 0.82, 0))
        box = SurroundingRectangle(
            text, color=PUBLIC_KEY_COLOR, corner_radius=0.14, buff=0.30,
            stroke_width=1.6, fill_color=PUBLIC_KEY_COLOR, fill_opacity=0.045,
        )
        equation = MathTex(
            r"\forall S\subseteq V,\quad |S|\le\ell\ :\qquad"
            r"\#\{e\in E:S\subseteq e\}\equiv0\pmod2",
            font_size=39, color=BLACK,
        ).move_to((0, -0.77, 0))
        self.play(*old, FadeIn(box), FadeIn(text), run_time=0.70)
        self.next_slide(notes='Write the evenness condition as a count modulo two.')
        self.play(FadeIn(equation), run_time=0.57)
        self.wait(1.55)

    def fade_others(self, *keep):
        return [
            FadeOut(mob) for mob in self.mobjects
            if mob not in keep and mob.family_members_with_points()
        ]

    def well_spread(self, title, strike):
        self.next_slide(notes=(
            "The Yamakawa–Zhandry query lower bound depends on the geometry of the "
            "hypergraph. This schematic uses four columns and one vertex per column "
            "per edge, in the style of Figure 2. A gold vertex marks membership in the "
            "query set Q. Two highlighted edges already meet Q in at least r=3 vertices. "
            "Well-spreadness bounds the number of such edges by b for every Q of size "
            "at most a. The actual construction uses a much larger hypergraph. "
            + PPA_OVERVIEW
        ))
        old = self.fade_others(title, strike)
        observation = Tex(
            r"\textbf{Observation.} YZ is hard only on special hypergraphs.",
            font_size=37, color=BLACK,
        ).move_to((0, 2.22, 0))
        diagram_title = Tex("Well-spreadness", font_size=36, color=BLACK).move_to(observation)
        points = {
            (column, row): np.array((-4.23 + column * 2.82, 1.36 - row * 0.62, 0))
            for column in range(4) for row in range(5)
        }
        edge_rows = (
            (0, 1, 2, 1), (3, 0, 2, 1), (4, 2, 4, 3), (2, 3, 0, 4),
            (1, 4, 3, 2), (2, 1, 0, 3), (3, 3, 3, 4), (4, 0, 4, 2),
            (1, 2, 1, 0), (0, 4, 1, 2), (4, 1, 3, 0), (2, 2, 4, 4),
        )
        edges = [tuple(enumerate(rows)) for rows in edge_rows]
        tracks = VGroup()
        for edge in edges:
            positions = [points[key] for key in edge]
            track = VMobject(stroke_color=PPA_BLOB_COLOR, stroke_width=8, stroke_opacity=0.20)
            track.start_new_path(positions[0])
            for start, end in zip(positions, positions[1:]):
                tangent = RIGHT * (end[0] - start[0]) * 0.44
                track.add_cubic_bezier_curve_to(start + tangent, end - tangent, end)
            tracks.add(track)
        vertices = VGroup(*[
            Circle(radius=0.181, stroke_color=EDGE_COLOR, stroke_width=1.5,
                   fill_color=WHITE, fill_opacity=1)
            .move_to(point)
            for point in points.values()
        ]).set_z_index(2)
        highlights = VGroup(*[
            Circle(radius=0.205, stroke_color=PPA_PLANTED_COLOR, stroke_width=2.2,
                   fill_color="#FFF0CC", fill_opacity=1).move_to(points[key])
            for key in ((0, 0), (1, 1), (0, 3), (1, 0), (2, 2))
        ]).set_z_index(3)
        query_label = MathTex(r"Q", font_size=37, color=PPA_PLANTED_COLOR)
        query_label.move_to((-5.09, 1.26, 0))
        rule = MathTex(
            r"\forall Q\subseteq V,\quad |Q|\le a:\qquad\#\{e:|e\cap Q|\ge r\}\le b",
            font_size=42, color=BLACK,
        ).move_to((0, -2.20, 0))
        formal_name = Tex(r"$(r,a,b)$-well-spread", font_size=38, color=WITNESS_COLOR)
        formal_name.move_to((0, -1.52, 0))
        definition = VGroup(formal_name, rule)
        self.play(*old, FadeIn(observation), run_time=0.66)
        self.next_slide(notes="A set of at most a queries meets at most b edges in r or more vertices.")
        self.play(
            ReplacementTransform(observation, diagram_title),
            FadeIn(tracks), FadeIn(vertices), FadeIn(definition), run_time=0.85,
        )
        self.play(FadeIn(highlights), FadeIn(query_label),
                  tracks[0].animate.set_stroke(PUBLIC_KEY_COLOR, width=10, opacity=0.50),
                  tracks[1].animate.set_stroke(IO_COLOR, width=10, opacity=0.50),
                  run_time=0.66)
        self.wait(1.60)
        selection = VGroup(highlights, query_label)
        return dict(zip(points, vertices)), tracks, edges, definition, diagram_title, selection

    def query_labels(self, vertices, tracks, edges, definition, diagram_title, selection):
        self.next_slide(notes=(
            "Each covered node hides a uniform three-bit label. The order of queries "
            "here is illustrative. Before revealing a label, the gold ring marks the "
            "next query and the blue tracks show the candidates whose last hidden "
            "label it will reveal. For the bound, charge every candidate when it "
            "first reaches r revealed vertices, with r=3 in this four-vertex picture. "
            "At least one independent three-bit label is still hidden at that moment. "
            "The remaining label must match one prescribed pattern for the candidate "
            "to pass the XOR test. There are at most b first exposures in a run with "
            "at most a queries. A union bound gives b times 2 to the minus three for "
            "finding a passing edge this way. The probability is for passing solutions "
            "among the exposed edges. Which edges are revealed by a query is deterministic "
            "given the queried vertices. " + PPA_OVERVIEW
        ))
        heading = Tex("Querying the labels", font_size=36, color=BLACK).move_to(diagram_title)
        offsets = (UP * 0.082, RIGHT * 0.071 + DOWN * 0.041, LEFT * 0.071 + DOWN * 0.041)
        covers = {
            key: VGroup(*[Dot(vertex.get_center() + offset, radius=0.051, color=BLACK)
                          for offset in offsets]).set_z_index(5)
            for key, vertex in vertices.items()
        }
        rng = Random(34)
        covered_bits = {key: tuple(rng.randrange(2) for _ in offsets) for key in vertices}
        probability_label = Tex(r"At most $b$ candidates", font_size=33, color=BLACK)
        probability_label.move_to((0, -1.52, 0))
        self.play(
            ReplacementTransform(diagram_title, heading), FadeOut(definition), FadeOut(selection),
            *(track.animate.set_stroke(PPA_BLOB_COLOR, width=8, opacity=0.20)
              for track in tracks[:2]),
            *(FadeIn(cover) for cover in covers.values()), run_time=0.68,
        )
        self.next_slide(notes='Start with all labels covered and select the first node to query.')
        visited = set()
        for key in ((3, 4), (0, 0), (1, 1), (0, 3), (1, 0), (2, 2), (3, 1)):
            cover = covers[key]
            ring = Circle(
                radius=0.22, color=PPA_PLANTED_COLOR, stroke_width=3.4,
            ).move_to(vertices[key]).set_z_index(6)
            after = visited | {key}
            completed = [index for index, edge in enumerate(edges)
                         if set(edge).issubset(after) and key in edge]
            self.play(FadeIn(ring), run_time=0.25)
            if completed:
                self.next_slide(notes='This node is the last covered vertex on two hyperedges. Highlight both candidates before revealing its label.')
                self.play(*[
                    tracks[index].animate.set_stroke(PUBLIC_KEY_COLOR if index == 0 else IO_COLOR,
                                                     width=10, opacity=0.55)
                    for index in completed
                ], run_time=0.56)
            self.next_slide(notes="Reveal the three coins at the marked vertex.")
            coins = Group(*[
                ProjectedCoin(bit, spot.get_center(), 0.112)
                for bit, spot in zip(covered_bits[key], cover)
            ]).set_z_index(5)
            self.play(FadeOut(cover), FadeIn(coins), FadeOut(ring), run_time=0.30)
            visited = after
        prefix = MathTex(r"\Pr[\text{expose a solution}]\le b\cdot 2", font_size=44, color=BLACK)
        coin_row = Group(*[
            ProjectedCoin(bit, (0, 0, 0), 0.202) for bit in (1, 0, 1)
        ]).arrange(RIGHT, buff=0.032)
        superscript = Group(
            MathTex(r"-\lvert", font_size=30, color=BLACK), coin_row,
            MathTex(r"\rvert", font_size=30, color=BLACK),
        ).arrange(RIGHT, buff=0.055)
        superscript.next_to(prefix, RIGHT, buff=0.038).shift(UP * 0.21)
        probability = Group(prefix, superscript).move_to((0, -2.27, 0))
        self.next_slide(notes='Apply the union bound to at most b candidates with one hidden three-bit label.')
        self.play(FadeIn(probability_label), FadeIn(probability), run_time=0.60)
        self.wait(1.60)

    def ppa_summary(self, title, strike):
        self.next_slide(notes=(
            "The planted solution and the parity identity prove totality. "
            "Well-spreadness gives query hardness under uniform random labels outside "
            "the planted edge. The parity identity yields a low-degree Nullstellensatz "
            "refutation over the field with two elements. The black-box PPA inclusion "
            "follows from [GKRS19, Theorem 4]"
            "(https://doi.org/10.4230/LIPIcs.ITCS.2019.38). "
            "[GHJ+, §6.1](https://arxiv.org/pdf/2205.02168#page=21) "
            "discusses this characterization when introducing its analogue for PPAD. "
            "The hypergraph must be both even and well-spread. A variant of the "
            "Yamakawa–Zhandry hypergraph built from list-recoverable folded "
            "Reed–Solomon codes satisfies both conditions. "
            "[TFNP in the Random Oracle Model, §3.3]"
            "(https://arxiv.org/html/2611.05308v1#S3.SS3)"
        ))
        heading = Tex(r"\textbf{Summary}", font_size=35, color=PUBLIC_KEY_COLOR)
        statement = Tex("We identified a problem with", font_size=39, color=BLACK)
        totality = Tex(
            r"(a)\quad Totality provable by a parity argument$^{\ast}$",
            font_size=36, color=BLACK,
        )
        hardness = Tex(r"(b)\quad Hardness over uniform input", font_size=36, color=BLACK)
        claims = VGroup(totality, hardness).arrange(DOWN, buff=0.21, aligned_edge=LEFT)
        requirements = Tex(
            r"We need a hypergraph that is both $\ell$-even and well-spread.",
            font_size=33, color=BLACK,
        )
        construction = Tex(
            r"A YZ variant from list-recoverable error-correcting codes works.",
            font_size=33, color=BLACK,
        )
        graph = VGroup(requirements, construction).arrange(DOWN, buff=0.17, aligned_edge=LEFT)
        text = VGroup(heading, statement, claims, graph).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        claims.shift(RIGHT * 0.19)
        text.move_to((0, 0.64, 0))
        box = SurroundingRectangle(
            text, color=PUBLIC_KEY_COLOR, corner_radius=0.14, buff=0.30,
            stroke_width=1.6, fill_color=PUBLIC_KEY_COLOR, fill_opacity=0.045,
        )
        footnote = Tex(
            r"$^{\ast}$ A low-degree $\mathbb F_2$-Nullstellensatz refutation "
            r"gives black-box PPA inclusion [GKRS19] (see [GHJ+]).",
            font_size=26, color=EDGE_COLOR,
        )
        footnote.next_to(box, DOWN, buff=0.36)
        self.play(*self.fade_others(title, strike), FadeIn(box), FadeIn(text), run_time=0.70)
        self.play(FadeIn(footnote), run_time=0.46)
        self.wait(1.4)

    def ppad_predicate(self, title, strike):
        self.next_slide(notes=(
            "Recall the PPA polynomial over the field with two elements. "
            "Each factor tests whether a single coin coordinate has even parity on "
            "the edge. The product is one when every coordinate passes. "
            + PPA_OVERVIEW
        ))
        ppa = VGroup(
            Tex("For PPA", font_size=39, color=PUBLIC_KEY_COLOR),
            MathTex(
                r"p_e:=\prod_{i\in[\ell]}\left(1+\sum_{v\in e}x_{v,i}\right)",
                font_size=50, color=BLACK,
            ),
            Tex(r"over $\mathbb F_2$", font_size=36, color=EDGE_COLOR),
        ).arrange(RIGHT, buff=0.33).move_to((0, 1.60, 0))
        self.play(*self.fade_others(title, strike), FadeIn(ppa), run_time=0.69)

        self.next_slide(notes=(
            "[GHJMPRT24, §6.1](https://arxiv.org/pdf/2205.02168#page=21) "
            "characterizes black-box PPAD by unary Nullstellensatz over the integers, "
            "with bounds on degree and unary size. This is why the PPAD proof uses "
            "signed integer cancellation. The manuscript labels the reference GHJ+24. "
            "The integer analogue uses a bit for the presence of each star. It accepts "
            "when the product is nonzero. A factor equals zero exactly when its "
            "coordinate has one star on the edge. "
            + PPA_OVERVIEW
        ))
        ppad = VGroup(
            Tex("For PPAD", font_size=39, color=PUBLIC_KEY_COLOR),
            MathTex(
                r"p_e:=\prod_{i\in[\ell]}\left(1-\sum_{v\in e}\star_{v,i}\right)",
                font_size=50, color=BLACK,
            ),
            Tex(r"over $\mathbb Z$", font_size=36, color=EDGE_COLOR),
        ).arrange(RIGHT, buff=0.33).move_to((0, -0.19, 0))
        ppad.shift(RIGHT * (ppa[1].get_left()[0] - ppad[1].get_left()[0]))
        criterion = VGroup(
            Tex(
                r"$p_e(\star)\ne0$ exactly when no coordinate has one star on $e$.",
                font_size=33, color=WITNESS_COLOR,
            ),
            Tex(
                r"Efficient unary Nullstellensatz over $\mathbb Z$ gives black-box PPAD "
                r"inclusion [GHJMPRT24].",
                font_size=28, color=EDGE_COLOR,
            ),
        ).arrange(DOWN, buff=0.30).move_to((0, -2.10, 0))
        self.play(FadeOut(strike), FadeIn(ppad), run_time=0.65)
        self.play(FadeIn(criterion), run_time=0.48)
        self.ppad_star_evaluations(ppa, ppad, criterion)

    def ppad_star_evaluations(self, ppa, ppad, criterion):
        self.next_slide(notes=(
            "First let every star bit be free. Each vertex has three slots in the "
            "picture, one for each coordinate. The grid lays out the slots of the "
            "blue hyperedge, with vertices in columns and coordinates in rows. "
            "Both edges in this schematic have six vertices."
        ))
        slot_count = PPA_COIN_COUNT
        points = {
            letter: np.array((x - 3.53, y + 0.03, 0))
            for letter, (x, y) in zip("ABCDEFGHIJ", (
                (-2.43, 0.40), (-1.34, 0.94), (-2.43, -0.57), (-1.28, -1.02),
                (0, 0.61), (0, -0.55),
                (2.43, 0.40), (1.35, 0.94), (2.43, -0.57), (1.28, -1.02),
            ))
        }
        edges = ("ABCDEF", "EFGHIJ")
        focus = edges[0]
        blobs = VGroup(*[
            ppa_blob([points[letter] for letter in edge], margin=0.33)
            for edge in edges
        ])
        blobs[0].set_stroke(PUBLIC_KEY_COLOR, width=2.5, opacity=0.80)
        edge_name = MathTex("e", font_size=33, color=PUBLIC_KEY_COLOR)
        edge_name.move_to((-5.57, 1.41, 0))
        vertices = VGroup()
        for letter, point in points.items():
            vertex = ppa_vertex(letter, radius=0.275, font_size=21).move_to(point)
            vertex[1].next_to(vertex[0], DOWN, buff=0.067).set_color(EDGE_COLOR)
            vertices.add(vertex)
        vertices.set_z_index(2)
        vertex_by_letter = dict(zip(points, vertices))

        def star_vector(values, point, font_size):
            return VGroup(*[
                ppad_star_bit(value, index, font_size=font_size)
                .move_to(point + RIGHT * 0.157 * (index - (slot_count - 1) / 2))
                for index, value in enumerate(values)
            ]).set_z_index(3)

        blank = (None,) * slot_count
        vertex_bits = {
            letter: star_vector(blank, point, 16) for letter, point in points.items()
        }
        column_x = {letter: 1.39 + 0.72 * i for i, letter in enumerate(focus)}
        row_y = [0.65 - 0.66 * i for i in range(slot_count)]
        grid = VGroup(*[
            RoundedRectangle(
                width=0.64, height=0.56, corner_radius=0.065,
                stroke_color="#DCE5EB", stroke_width=1.15,
                fill_color="#F8FAFC", fill_opacity=1,
            ).move_to((x, y, 0))
            for x in column_x.values() for y in row_y
        ])
        indices = VGroup(*[
            MathTex(str(i + 1), font_size=27, color=EDGE_COLOR).move_to((0.70, y, 0))
            for i, y in enumerate(row_y)
        ])
        column_labels = VGroup(*[
            MathTex(letter, font_size=25, color=PUBLIC_KEY_COLOR).move_to((x, 1.16, 0))
            for letter, x in column_x.items()
        ])
        grid_bits = {
            (letter, i): ppad_star_bit(None, i, font_size=31).move_to((x, y, 0)).set_z_index(3)
            for letter, x in column_x.items() for i, y in enumerate(row_y)
        }
        fair_bits = Tex("Independent fair bits", font_size=28, color=EDGE_COLOR)
        fair_bits.move_to((3.19, 1.64, 0))
        self.play(FadeOut(ppa), FadeOut(criterion), ppad.animate.scale(0.76).move_to((0, 2.20, 0)),
                  FadeIn(blobs), FadeIn(vertices), FadeIn(edge_name),
                  *(FadeIn(vector) for vector in vertex_bits.values()), run_time=0.73)
        self.play(
            FadeIn(grid), FadeIn(indices), FadeIn(fair_bits),
            *(TransformFromCopy(vertex_by_letter[letter][1], label)
              for letter, label in zip(focus, column_labels)),
            *(FadeIn(bit) for bit in grid_bits.values()),
            run_time=0.69,
        )

        def row_counts(values, edge):
            return [sum(column) for column in zip(*(values[letter] for letter in edge))]

        def row_marks(counts):
            marks = VGroup()
            for count, y in zip(counts, row_y):
                color = QUESTION_COLOR if count == 1 else WITNESS_COLOR
                number = MathTex(str(count), font_size=34, color=color).move_to((5.76, y, 0))
                symbol = r"\times" if count == 1 else r"\checkmark"
                status = MathTex(symbol, font_size=34, color=color).move_to((6.17, y, 0))
                marks.add(VGroup(number, status))
            return marks.set_z_index(3)

        self.next_slide(notes=(
            "Flip an independent fair bit for each vertex and coordinate. This "
            "illustrative draw gives the highlighted edge three, two, and four stars "
            "in its three rows. A filled star is one and a dot is zero."
        ))
        independent_rng = Random(2)
        independent = {
            letter: tuple(independent_rng.randrange(2) for _ in range(slot_count))
            for letter in points
        }
        self.play(
            LaggedStart(*[
                Transform(vector, star_vector(independent[letter], points[letter], 16))
                for letter, vector in vertex_bits.items()
            ], lag_ratio=0.075),
            *(Transform(bit, ppad_star_bit(independent[letter][i], i, font_size=31)
                        .move_to(bit).set_z_index(3))
              for (letter, i), bit in grid_bits.items()),
            run_time=0.88,
        )

        self.next_slide(notes=(
            "For a fixed edge with t independently labeled vertices, a row is a "
            "singleton with probability t times 2 to the minus t. The rows are "
            "independent, so the probability the edge passes is the product shown. "
            "When the number of coordinates is proportional to the edge size, the "
            "probability tends to one. Testing just one fixed edge takes t times ℓ "
            "bit queries."
        ))
        tally = row_marks(row_counts(independent, focus))
        probability = MathTex(
            r"\Pr[p_e(\star)\ne 0]=\bigl(1-t\,2^{-t}\bigr)^\ell",
            r"\qquad t=|e|",
            font_size=43, color=BLACK,
        ).move_to((0, -2.42, 0))
        probability[1].set_color(EDGE_COLOR)
        self.play(
            LaggedStart(*(FadeIn(mark, shift=RIGHT * 0.07) for mark in tally), lag_ratio=0.28),
            *(blob.animate.set_fill(WITNESS_COLOR, opacity=0.19)
              .set_stroke(WITNESS_COLOR, width=2.5, opacity=0.90)
              for blob, edge in zip(blobs, edges) if 1 not in row_counts(independent, edge)),
            edge_name.animate.set_color(WITNESS_COLOR), run_time=0.71,
        )
        self.play(FadeIn(probability), run_time=0.49)

        self.next_slide(notes=(
            "Here are the four possible labels in the restricted three-coordinate "
            "model. The all-dot vector is the void label. Each other vector has one "
            "star, in the coordinate named by its label. The construction samples "
            "one such label per vertex outside the planted edge. "
            + PPA_OVERVIEW
        ))
        alphabet = tuple(
            tuple(int(label == i + 1) for i in range(slot_count))
            for label in range(slot_count + 1)
        )
        cards = VGroup(*[
            VGroup(
                RoundedRectangle(
                    width=0.77, height=0.49, corner_radius=0.10,
                    stroke_color=PPA_BLOB_COLOR, stroke_width=1.35,
                    fill_color="#F4F7FA", fill_opacity=1,
                ),
                star_vector(values, np.zeros(3), 23),
            )
            for values in alphabet
        ]).arrange(RIGHT, buff=0.12).move_to((-3.53, -2.37, 0))
        label_arrow = Arrow(
            (-3.53, -2.01, 0), (-3.53, -1.38, 0), buff=0, tip_length=0.13,
            stroke_width=2.1, color=EDGE_COLOR,
        )
        self.play(
            FadeOut(probability), FadeOut(fair_bits), FadeOut(tally), FadeIn(cards), Draw(label_arrow),
            *(FadeOut(vector) for vector in vertex_bits.values()),
            *(Transform(bit, ppad_star_bit(None, i, font_size=31)
                        .move_to(bit).set_z_index(3))
              for (_, i), bit in grid_bits.items()),
            blobs[0].animate.set_fill(PPA_BLOB_COLOR, opacity=0.11)
            .set_stroke(PUBLIC_KEY_COLOR, width=2.5, opacity=0.80),
            blobs[1].animate.set_fill(PPA_BLOB_COLOR, opacity=0.11)
            .set_stroke(PPA_BLOB_COLOR, width=1.4, opacity=0.67),
            edge_name.animate.set_color(PUBLIC_KEY_COLOR), run_time=0.67,
        )

        self.next_slide(notes=(
            "Draw a fresh sample by giving each vertex one of the pictured vectors. "
            "The grid shows the same labels on the selected edge."
        ))
        label_rng = Random(14)
        labels = {letter: label_rng.randrange(len(alphabet)) for letter in points}
        restricted = {letter: alphabet[label] for letter, label in labels.items()}
        self.play(
            LaggedStart(*[
                TransformFromCopy(cards[labels[letter]][1], star_vector(values, points[letter], 16))
                for letter, values in restricted.items()
            ], lag_ratio=0.08),
            *(Transform(bit, ppad_star_bit(restricted[letter][i], i, font_size=31)
                        .move_to(bit).set_z_index(3))
              for (letter, i), bit in grid_bits.items()),
            run_time=0.95,
        )

        self.next_slide(notes=(
            "The first row now has a singleton at vertex B on the left edge. Its "
            "factor vanishes. The other edge is still a solution in this illustrative "
            "draw. In the paper, ruling out all singletons is unlikely for a lightly "
            "queried candidate with the construction's parameters. "
            "[TFNP in the Random Oracle Model, §3.1]"
            "(https://arxiv.org/html/2611.05308v1#S3.SS1)"
        ))
        counts = row_counts(restricted, focus)
        restricted_tally = row_marks(counts)
        singleton_vertices = [
            letter for letter in focus
            if any(count == 1 and bit for count, bit in zip(counts, restricted[letter]))
        ]
        singleton_rows = VGroup(*[
            SurroundingRectangle(
                VGroup(*(grid_bits[letter, i] for letter in focus), restricted_tally[i]),
                buff=0.13, corner_radius=0.08, color=QUESTION_COLOR, stroke_width=1.8,
            ).set_z_index(4)
            for i, count in enumerate(counts) if count == 1
        ])
        zero = MathTex(r"p_e(\star)=0", font_size=44, color=QUESTION_COLOR)
        zero.move_to((3.38, -2.37, 0))
        self.play(
            FadeIn(restricted_tally), FadeIn(singleton_rows),
            *(vertex_by_letter[letter][0].animate.set_stroke(QUESTION_COLOR, width=2.8)
              for letter in singleton_vertices),
            blobs[0].animate.set_fill(QUESTION_COLOR, opacity=0.10)
            .set_stroke(QUESTION_COLOR, width=2.5, opacity=0.90),
            *(blob.animate.set_fill(WITNESS_COLOR, opacity=0.16)
              .set_stroke(WITNESS_COLOR, width=2.4, opacity=0.83)
              for blob, edge in zip(blobs[1:], edges[1:]) if 1 not in row_counts(restricted, edge)),
            edge_name.animate.set_color(QUESTION_COLOR), FadeIn(zero), run_time=0.70,
        )
        self.wait(1.8)


UEOPL_GRID_REFERENCE = (
    "[Göös et al. (2024), Figure 3 and §3.2]"
    "(https://arxiv.org/pdf/2205.02168#page=11)"
)
UEOPL_NISAN_REFERENCE = (
    "[Nisan, CREW PRAMs and Decision Trees (1991)](https://doi.org/10.1137/0220062)"
)
UEOPL_ROM_REFERENCE = (
    "[TFNP in the Random Oracle Model, §4](https://arxiv.org/html/2611.05308v1#S4)"
)
UEOPL_DICHOTOMY_REFERENCE = (
    "[Bünz, Chen, and Guan (2026), Corollary 5.4](https://eprint.iacr.org/2026/2326)"
)


class TFNPUEoPLUpperBound(Slide):
    """The grid, the oracle-dependent instance, and the row-search argument."""

    size = 7
    target_row = 4
    first_bits = tuple(map(int, "1010011010"))
    second_bits = tuple(map(int, "0111100101"))
    # Each coin controls a cyclic shift of one row. The canonical row stays fixed.
    row_coins = (None, 1, 6, 3, 8, 0, 9)
    row_shifts = (0, 1, -1, 1, -1, 1, 1)
    canonical_path = ((0, 0), (1, 1), (2, 1), (3, 2), (4, 3), (5, 2))
    second_path = ((2, 4), (3, 4), (4, 5), (5, 5), (6, 4))

    def construct(self):
        self.wait_time_between_slides = 0.17
        heading = rom_heading("UEoPL upper bound")
        grid = self.make_grid()
        paths, arrows, nodes = self.make_paths(self.first_bits)
        self.next_slide(notes=(
            "The grid follows " + UEOPL_GRID_REFERENCE + ". Each row is a potential level. "
            "The gold square marks the designated source (1,1). An arrow goes to the next "
            "row and is drawn only when the successor and predecessor agree. A node is "
            "active when such an arrow leaves it. We also accept an inactive designated "
            "source or an active last-row node in the full definition."
        ))
        self.play(FadeIn(heading), FadeIn(grid), FadeIn(nodes), run_time=0.55)
        self.play(LaggedStart(*(
            Draw(arrow) for path in arrows for arrow in path
        ), lag_ratio=0.10), run_time=1.05)
        explanations = self.show_solutions(paths)
        paths, arrows, nodes, coins, oracle_labels = self.show_oracle(
            explanations, arrows, nodes
        )
        self.show_row_search(paths, arrows, nodes, coins, oracle_labels)

    def point(self, row, column):
        return np.array((-5.87 + 0.83 * column, 1.38 - 0.65 * row, 0))

    def make_grid(self):
        upper_left = self.point(0, 0) + 0.415 * LEFT + 0.325 * UP
        grid_width = 0.83 * self.size
        grid_height = 0.65 * self.size
        lines = VGroup()
        for index in range(self.size + 1):
            horizontal = upper_left + 0.65 * index * DOWN
            vertical = upper_left + 0.83 * index * RIGHT
            lines.add(
                Line(horizontal, horizontal + grid_width * RIGHT),
                Line(vertical, vertical + grid_height * DOWN),
            )
        lines.set_stroke("#DCE1E5", width=1.45)
        dots = VGroup(*[
            Dot(self.point(row, column), radius=0.025, color="#C7CED4")
            for row in range(self.size) for column in range(self.size)
        ])
        source = Rectangle(
            width=0.25, height=0.25, color=FACTOR_REDUCTION_COLOR,
            stroke_width=1.8, fill_color="#F4CB69", fill_opacity=1,
        ).move_to(self.point(0, 0)).set_z_index(4)
        return VGroup(lines, dots, source)

    def make_paths(self, bits):
        shifts = [0] + [
            self.row_shifts[row] * (bits[index] != self.first_bits[index])
            for row, index in enumerate(self.row_coins[1:], start=1)
        ]
        paths = [
            [(row, (column + shifts[row]) % self.size) for row, column in path]
            for path in (self.canonical_path, self.second_path)
        ]
        arrows = VGroup(*[
            VGroup(*[
                Arrow(
                    self.point(*start), self.point(*end), buff=0.12, tip_length=0.135,
                    stroke_width=2.7, color=EDGE_COLOR,
                ).set_z_index(2)
                for start, end in zip(path, path[1:])
            ])
            for path in paths
        ])
        nodes = VGroup(*[
            VGroup(*[
                Dot(self.point(*node), radius=0.062, color=EDGE_COLOR).set_z_index(3)
                for node in path
            ])
            for path in paths
        ])
        return paths, arrows, nodes

    def text_block(self, *rows, y, size=30, color=BLACK, gap=0.13):
        return VGroup(*[
            Tex(row, font_size=size, color=color) for row in rows
        ]).arrange(DOWN, aligned_edge=LEFT, buff=gap).move_to(
            (0.28, y, 0), aligned_edge=LEFT + UP
        )

    def ring(self, node, color):
        return Circle(radius=0.14, color=color, stroke_width=2.8).move_to(
            self.point(*node)
        ).set_z_index(5)

    def layer_band(self, first_row, last_row, color):
        center = (self.point(first_row, self.size // 2)
                  + self.point(last_row, self.size // 2)) / 2
        return Rectangle(
            width=0.83 * self.size, height=0.65 * (last_row - first_row + 1),
            stroke_width=0, fill_color=color, fill_opacity=0.85,
        ).move_to(center).set_z_index(-1)

    def show_solutions(self, paths):
        caption = self.text_block("UEoPL solutions", y=1.48, size=34)
        reference = Tex("Grid formulation [GHJMPRT24]", font_size=23, color=EDGE_COLOR)
        reference.move_to((-3.38, -3.13, 0))
        definition = self.text_block(
            "An active node has an outgoing arrow.",
            r"The gold square marks the canonical source.",
            y=0.87, size=27, color=EDGE_COLOR,
        )
        self.play(FadeIn(caption), FadeIn(reference), FadeIn(definition), run_time=0.45)
        explanations = VGroup(caption, reference, definition)
        parallel_nodes = [
            next(node for node in path if node[0] == self.target_row) for path in paths
        ]
        solutions = (
            (
                "Sink", "A path stops at this node.", QUESTION_COLOR, -0.10,
                (paths[0][-1],),
                "A proper sink has an incoming edge and no outgoing edge.",
            ),
            (
                "Two parallel nodes", "Two active nodes share one row.", PUBLIC_KEY_COLOR, -0.99,
                parallel_nodes,
                "The two nodes must both have outgoing edges. The pair is one UEoPL solution.",
            ),
            (
                "Non-canonical source", "A second path starts here.", WITNESS_COLOR, -1.88,
                (paths[1][0],),
                "A node with an outgoing edge and no incoming edge is a source. "
                "This source differs from the designated source at (1,1).",
            ),
        )
        for label, description, color, y, positions, notes in solutions:
            self.next_slide(notes=notes)
            label_text = self.text_block(label, y=y, size=33, color=color)
            detail = self.text_block(description, y=y - 0.40, size=27)
            marks = VGroup(*(self.ring(position, color) for position in positions))
            if len(positions) == 2:
                first, second = (self.point(*node) for node in positions)
                marks.add(DashedLine(
                    first + 0.16 * RIGHT, second + 0.16 * LEFT,
                    color=color, dash_length=0.085, stroke_width=2.1,
                ).set_z_index(1))
            self.play(Draw(marks), FadeIn(label_text), FadeIn(detail), run_time=0.5)
            explanations.add(marks, label_text, detail)
        return explanations

    def show_oracle(self, explanations, arrows, nodes):
        coin_width = 0.49
        coins = Group(*[
            ProjectedCoin(bit, (-3.83 + 0.80 * index, 2.34, 0), coin_width)
            for index, bit in enumerate(self.first_bits)
        ])
        oracle_label = Tex(r"Random oracle $u$", font_size=30, color=BLACK)
        oracle_label.next_to(coins, LEFT, buff=0.28)
        ellipsis = MathTex(r"\cdots", font_size=32, color=EDGE_COLOR).next_to(
            coins, RIGHT, buff=0.22
        )
        legend = Tex(r"heads $=1$, tails $=0$", font_size=25, color=EDGE_COLOR)
        legend.next_to(ellipsis, RIGHT, buff=0.27)
        oracle_labels = VGroup(oracle_label, ellipsis, legend)
        self.next_slide(notes=(
            "The coins represent independent fair oracle bits. We fix one realization "
            "and use it to evaluate both kinds of pointers. The row continues beyond "
            "the fragment shown."
        ))
        self.play(FadeOut(explanations), FadeIn(oracle_labels), FadeIn(coins), run_time=0.65)

        edge_row = 1
        queried = (self.row_coins[edge_row], self.row_coins[edge_row + 1])
        coin_rings = VGroup(*[
            Circle(radius=0.30, color=ORACLE_COLOR, stroke_width=3)
            .move_to(coins[index]).set_z_index(5)
            for index in queried
        ])
        selected_arrow = arrows[0][edge_row]
        pointer_heading = self.text_block("One successor pointer", y=1.17, size=36)
        pointer_detail = self.text_block(
            r"Read at most $t$ coins to determine it.",
            "Here, the pointer reads the two marked bits.",
            y=0.42, size=29,
        )
        self.next_slide(notes=(
            "Each successor or predecessor is a decision tree of depth at most t. "
            "In this example the two highlighted coins determine the column shifts of "
            "the arrow's two rows. In general the tree can choose its next query adaptively. "
            "An activity test reads a successor and its matching predecessor, costing "
            "at most 2t queries."
        ))
        self.play(
            selected_arrow.animate.set_color(ORACLE_COLOR).set_stroke(width=4.5, family=False),
            Draw(coin_rings), FadeIn(pointer_heading), FadeIn(pointer_detail),
            run_time=0.60,
        )

        new_paths, new_arrows, new_nodes = self.make_paths(self.second_bits)
        resample = self.text_block("A fresh oracle draw", y=1.17, size=36)
        self.next_slide(notes=(
            "Draw a second oracle for the illustration and re-evaluate the whole "
            "instance. The solver itself works against a single fixed oracle. This "
            "example uses row-wise cyclic shifts so that all displayed edges move."
        ))
        self.play(
            FadeOut(coin_rings), FadeOut(pointer_detail),
            ReplacementTransform(pointer_heading, resample),
            *(
                coin.toss_to(bit, full_turns=1 + index % 2)
                for index, (coin, bit) in enumerate(zip(coins, self.second_bits))
            ),
            run_time=1.10,
        )
        self.play(
            *(
                ReplacementTransform(old, new)
                for old_path, new_path in zip(arrows, new_arrows)
                for old, new in zip(old_path, new_path)
            ),
            *(
                ReplacementTransform(old, new)
                for old_path, new_path in zip(nodes, new_nodes)
                for old, new in zip(old_path, new_path)
            ),
            run_time=0.95,
        )
        self.wait(0.45)
        return new_paths, new_arrows, new_nodes, coins, (oracle_labels, resample)

    def show_row_search(self, paths, arrows, nodes, coins, oracle_labels):
        row = self.target_row
        row_band = self.layer_band(row, row, "#E7DBF0")
        row_label = MathTex("b", font_size=34, color=ORACLE_COLOR).next_to(
            row_band, LEFT, buff=0.15
        )
        first, second = [
            next(node for node in path if node[0] == row) for path in paths
        ]
        first_ring = self.ring(first, ORACLE_COLOR)
        second_ring = self.ring(second, ORACLE_COLOR)
        second_path = VGroup(*arrows[1], *nodes[1])
        ideal_heading = self.text_block(r"The ideal case in row $b$", y=1.40, size=36)
        pair = self.text_block(
            "Two active nodes form a solution.", y=0.58, size=31, color=ORACLE_COLOR,
        )
        unique = self.text_block(
            "If every oracle gives the row exactly one",
            r"active node, $O(t^2)$ queries find it.",
            y=-0.27, size=31,
        )
        classic_ref = self.text_block(
            r"Disjoint DNF $\qquad$ [N91]", y=-1.38, size=24, color=EDGE_COLOR,
        )
        self.next_slide(notes=(
            "Pick a target row b. If a walk from the canonical source ends before b, "
            "it already gives a sink. First consider the ideal setting where the row "
            "is reached for every oracle and parallel nodes never occur."
        ))
        self.play(
            FadeOut(coins), *(FadeOut(label) for label in oracle_labels),
            FadeIn(row_band), FadeIn(row_label), FadeIn(ideal_heading), run_time=0.60,
        )
        self.play(Draw(first_ring), Draw(second_ring), FadeIn(pair), run_time=0.55)
        self.next_slide(notes=(
            "Under global uniqueness, the accepting leaves of the activity trees "
            "partition the oracles into pairwise disjoint subcubes of codimension "
            "at most 2t. The classical decision-tree bound for disjoint width-O(t) "
            "DNF yields a depth-O(t²) search for the unique active node. "
            + UEOPL_NISAN_REFERENCE
        ))
        self.play(
            FadeOut(second_ring), FadeOut(second_path),
            FadeIn(unique), FadeIn(classic_ref),
            run_time=0.65,
        )
        self.wait(0.40)

        lemma, tree_symbol = self.dichotomy_statement()
        self.next_slide(notes=(
            "Suppose a tree finds one active node in the target layer in at most d queries "
            "with probability at least 1−η. Here t bounds the depth of a pointer tree and "
            "η is a constant times 1/t. The lemma gives a shallow tree that certifies an "
            "active node, or a tree that certifies two distinct active nodes in this layer. "
            "Each output tree may report failure. The probabilities are over the oracle "
            "conditional on the bits already fixed. " + UEOPL_DICHOTOMY_REFERENCE + " "
            + UEOPL_ROM_REFERENCE
        ))
        self.play(
            FadeOut(ideal_heading), FadeOut(pair), FadeOut(unique), FadeOut(classic_ref),
            FadeIn(lemma), FadeIn(tree_symbol), first_ring.animate.set_color(WITNESS_COLOR),
            run_time=0.65,
        )
        self.show_binary_search(
            paths, arrows, nodes, lemma, tree_symbol, VGroup(row_band, row_label, first_ring)
        )

    def dichotomy_statement(self):
        lemma_title = self.text_block("The dichotomy lemma", y=1.50, size=36)
        lemma_ref = self.text_block(
            r"[BCG26, Cor.~5.4]\quad [FGGKMPRSYY26, Lem.~16]",
            y=0.98, size=23, color=EDGE_COLOR,
        )
        before_tree = Tex("If a tree", font_size=28, color=BLACK).move_to(
            (0.28, 0.43, 0), aligned_edge=LEFT + UP
        )
        tree_slot = Rectangle(width=0.55, height=0.44).next_to(before_tree, RIGHT, buff=0.06)
        tree_symbol = MathTex("T", font_size=28, color=BLACK).move_to(tree_slot)
        after_tree = Tex("finds one active node in the layer", font_size=28, color=BLACK)
        after_tree.next_to(tree_slot, RIGHT, buff=0.07)
        premise_tail = self.text_block(
            r"in $d$ queries with probability $\geq 1-\eta$,",
            "then either", y=0.02, size=28,
        )
        one = self.text_block(
            r"One active node in $O(t^2)$ queries",
            r"with probability $\geq 1/2$",
            y=-0.85, size=29, color=WITNESS_COLOR,
        )
        two = self.text_block(
            r"or two parallel nodes in $O(d+t^2)$ queries",
            r"with probability $\geq \eta$.",
            y=-1.71, size=29, color=ORACLE_COLOR,
        )
        eta = self.text_block(r"$\eta=\Theta(1/t)$", y=-2.60, size=25, color=EDGE_COLOR)
        premise = VGroup(lemma_title, lemma_ref, before_tree, after_tree, premise_tail)
        return VGroup(premise, VGroup(one, two, eta)), tree_symbol

    def show_binary_search(self, paths, arrows, nodes, lemma, tree_symbol, lemma_marks):
        middle = self.size // 2
        last = self.size - 1
        middle_node = paths[0][middle]
        last_node = (last, 5)
        middle_band = self.layer_band(middle, middle, "#D9E9E5")
        last_band = self.layer_band(last, last, "#D9E9E5")
        middle_label = MathTex("m", font_size=30, color=WITNESS_COLOR).next_to(
            middle_band, LEFT, buff=0.12
        )
        last_label = MathTex("b", font_size=30, color=WITNESS_COLOR).next_to(
            last_band, LEFT, buff=0.14
        )
        upper_band = self.layer_band(0, middle - 1, "#EDE5F4")
        lower_band = self.layer_band(middle + 1, last, "#EDE5F4").set_z_index(-2)
        last_point = self.point(*last_node)
        terminal_edge = Arrow(
            self.point(*paths[0][-1]), last_point, buff=0.12, tip_length=0.135,
            stroke_width=2.7, color=EDGE_COLOR,
        ).set_z_index(2)
        terminal_dot = Dot(last_point, radius=0.062, color=EDGE_COLOR).set_z_index(3)
        # A non-null successor certifies activity at the bottom boundary.
        terminal_successor = Arrow(
            last_point + 0.10 * DOWN, last_point + 0.49 * DOWN,
            buff=0, tip_length=0.11, stroke_width=2.4, color=EDGE_COLOR,
        ).set_z_index(2)

        binary_title = self.text_block("Binary search", y=1.50, size=36)
        choose_middle = self.text_block(r"Select the middle layer $m$.", y=0.77, size=30)
        self.next_slide(notes=(
            "Select the middle layer. The following grid illustrates the recursive "
            "outcomes on different oracle branches. The short arrow out of the bottom "
            "node represents a non-null successor, so the node is active. " + UEOPL_ROM_REFERENCE
        ))
        self.play(
            FadeOut(lemma), FadeOut(tree_symbol), FadeOut(lemma_marks),
            FadeIn(binary_title), FadeIn(choose_middle), FadeIn(middle_band), FadeIn(middle_label),
            Draw(terminal_edge), FadeIn(terminal_dot), Draw(terminal_successor), run_time=0.70,
        )

        upper = self.text_block("Recurse on the upper half", y=0.77, size=30)
        self.next_slide(notes="Start from the canonical source and target the middle layer.")
        self.play(ReplacementTransform(choose_middle, upper), FadeIn(upper_band), run_time=0.55)
        upper_outcomes, middle_ring = self.show_recursive_outcomes(
            paths, arrows, nodes, middle - 1, middle_node, "middle layer"
        )

        lower = self.text_block("Recurse on the lower half", y=0.77, size=30)
        self.next_slide(notes=(
            "On the branch that returns an active middle-layer node, use that node "
            "as the starting point for the recursion targeting the last layer."
        ))
        self.play(
            FadeOut(upper_band), FadeIn(lower_band), FadeIn(last_band), FadeIn(last_label),
            ReplacementTransform(upper, lower), FadeOut(upper_outcomes), run_time=0.60,
        )
        lower_outcomes, _ = self.show_recursive_outcomes(
            paths, arrows, nodes, middle + 1, last_node, "last layer"
        )
        self.show_search_tree(
            lemma, tree_symbol, last_node, VGroup(binary_title, lower, lower_outcomes),
            VGroup(middle_band, middle_label, middle_ring, lower_band),
        )

    def show_recursive_outcomes(self, paths, arrows, nodes, row, target, layer):
        second_index = next(index for index, node in enumerate(paths[1]) if node[0] == row)
        first = paths[0][row]
        second = paths[1][second_index]
        second_edge = VGroup(arrows[1][second_index], *nodes[1][second_index:second_index + 2])
        pair_marks = VGroup(
            self.ring(first, ORACLE_COLOR), self.ring(second, ORACLE_COLOR),
            DashedLine(
                self.point(*first) + 0.16 * RIGHT, self.point(*second) + 0.16 * LEFT,
                color=ORACLE_COLOR, dash_length=0.085, stroke_width=2.1,
            ).set_z_index(1),
        )
        pair_text = self.text_block("Two parallel nodes", y=-0.10, size=33, color=ORACLE_COLOR)
        self.next_slide(notes=(
            "One possible outcome of the recursion is a solution. The two highlighted "
            "nodes are active in the same layer."
        ))
        self.play(
            FadeIn(second_edge), Draw(pair_marks), FadeIn(pair_text), run_time=0.60,
        )

        active_ring = self.ring(target, WITNESS_COLOR)
        active_text = self.text_block(
            f"or an active node in the {layer}", y=-0.81, size=33, color=WITNESS_COLOR,
        )
        self.next_slide(notes=(
            f"In the other illustrated outcome, the recursion certifies an active node in the {layer}."
        ))
        self.play(
            FadeOut(second_edge), FadeOut(pair_marks), Draw(active_ring), FadeIn(active_text),
            run_time=0.60,
        )
        return VGroup(pair_text, active_text), active_ring

    def decision_tree(self):
        # A fixed, irregular binary tree keeps the layout reproducible across renders.
        levels = (
            ((0, 1.08),),
            ((-0.62, 0.45), (0.52, 0.60)),
            ((-1.10, -0.18), (-0.39, -0.01), (0.21, -0.22), (1.18, -0.07)),
            ((-2.02, -1.27), (-1.54, -1.14), (-1.02, -0.97), (-0.45, -1.14),
             (0.23, -1.23), (0.85, -1.10), (1.40, -0.96), (2.05, -1.29)),
        )
        origin = np.array((3.64, 0, 0))
        points = [[origin + np.array((x, y, 0)) for x, y in level] for level in levels]
        outline = Polygon(
            origin + 1.23 * UP, origin + 2.47 * LEFT + 1.44 * DOWN,
            origin + 2.47 * RIGHT + 1.44 * DOWN,
            color="#B5C0C8", stroke_width=1.7, fill_color="#F3F6F8", fill_opacity=1,
        )
        branches = VGroup(*[
            Line(parent, child, color=EDGE_COLOR, stroke_width=2.0)
            for parents, children in zip(points, points[1:])
            for index, parent in enumerate(parents)
            for child in children[2 * index:2 * index + 2]
        ])
        queries = VGroup(*[
            Dot(point, radius=0.046, color=EDGE_COLOR)
            for level in points[:-1] for point in level
        ])
        leaves = VGroup(*(Dot(point, radius=0.059, color=EDGE_COLOR) for point in points[-1]))
        return VGroup(outline, branches, queries, leaves), leaves

    def show_search_tree(self, lemma, tree_symbol, last_node, search_text, search_marks):
        tree, leaves = self.decision_tree()
        tree_title = Tex(r"Decision tree $T$", font_size=36, color=BLACK).move_to((3.64, 1.72, 0))
        self.next_slide(notes=(
            "Collect the possible transcripts into a decision tree. Internal branches "
            "represent oracle answers. Leaves can already give a solution, or they can "
            "certify an active node in the last layer. The drawn leaves illustrate "
            "these outcomes. " + UEOPL_ROM_REFERENCE
        ))
        self.play(
            FadeOut(search_text), FadeOut(search_marks), FadeIn(tree_title), FadeIn(tree[0]),
            LaggedStart(Draw(tree[1]), FadeIn(tree[2]), FadeIn(leaves), lag_ratio=0.25), run_time=0.85,
        )

        pair_leaves = (leaves[4], leaves[7])
        pair_icons = VGroup(*[
            VGroup(*(Dot(radius=0.056, color=ORACLE_COLOR) for _ in range(2)))
            .arrange(RIGHT, buff=0.10).move_to((leaf.get_x(), -1.67, 0))
            for leaf in pair_leaves
        ])
        pair_leaders = VGroup(*[
            Line(leaf.get_bottom(), icon.get_top() + 0.05 * UP,
                 color=ORACLE_COLOR, stroke_width=1.4)
            for leaf, icon in zip(pair_leaves, pair_icons)
        ])
        pair_caption = Tex("Two parallel nodes", font_size=25, color=ORACLE_COLOR)
        pair_caption.next_to(pair_icons, DOWN, buff=0.13)
        leaf_labels = VGroup(pair_icons, pair_leaders, pair_caption)
        last_point = self.point(*last_node)
        active_leaves = (leaves[0], leaves[1])
        leaf_arrows = VGroup(*[
            ArcBetweenPoints(
                leaf.get_center() + 0.08 * LEFT, last_point + offset,
                angle=angle, color=WITNESS_COLOR, stroke_width=2.0,
            ).add_tip(tip_length=0.12).set_z_index(4)
            for leaf, offset, angle in zip(
                active_leaves, (0.16 * UP + 0.07 * RIGHT, 0.15 * RIGHT + 0.07 * DOWN),
                (0.25, -0.42),
            )
        ])
        self.next_slide(notes=(
            "The purple leaves return pairs of parallel nodes. The green leaves "
            "lead to a certified active node in the last layer."
        ))
        self.play(*(leaf.animate.set_color(ORACLE_COLOR) for leaf in pair_leaves),
                  FadeIn(leaf_labels), run_time=0.55)
        self.play(*(leaf.animate.set_color(WITNESS_COLOR) for leaf in active_leaves),
                  Draw(leaf_arrows), run_time=0.70)

        inset = tree.copy().scale_to_fit_width(0.50).move_to(tree_symbol)
        self.next_slide(notes=(
            "Use the transcript tree as the input T to the dichotomy lemma for the "
            "last layer. If the recursion often finds an early solution, the proof "
            "runs the tree directly. Otherwise it caps the number of queries at d "
            "and treats any output other than an active last-layer node as failure. "
            "The lemma can then supply a shallow search for an active node or a tree "
            "that finds parallel nodes. "
            + UEOPL_ROM_REFERENCE
        ))
        self.play(
            FadeOut(tree_title), FadeOut(leaf_arrows), FadeOut(leaf_labels),
            tree.animate.scale(0.34).move_to((5.24, -2.81, 0)), run_time=0.60,
        )
        premise, outcomes = lemma
        self.play(FadeIn(premise), FadeIn(tree_symbol), run_time=0.45)
        self.play(ReplacementTransform(tree, inset), FadeOut(tree_symbol), run_time=0.82)
        self.play(FadeIn(outcomes), run_time=0.40)
        self.wait(0.35)

        self.next_slide(notes=(
            "The one-node branch keeps the query cost of finding a node independent "
            "of its distance. The two-node branch gives a solution and can be deferred "
            "to the outer solver. Theorem 15 gives O(t⁵ log N) queries and success "
            "probability at least 2/3 for an N by N grid. " + UEOPL_ROM_REFERENCE
        ))
        bound = Tex(
            r"$O(t^5\log N)$ oracle queries to solve UEoPL with probability $\geq 2/3$",
            font_size=33, color=BLACK,
        ).move_to((0, -3.43, 0))
        self.play(FadeIn(bound), run_time=0.55)
        self.wait(1.20)


class TFNPConclusion(Slide):
    def construct(self):
        self.next_slide(notes=(
            "Summary of Figure 1 and Section 1.1 of [TFNP in the Random Oracle Model]"
            "(https://arxiv.org/html/2611.05308v1#S1.SS1). Shading marks classes that "
            "are hard on average with the random oracle alone. The solid red outlines mark "
            "PPAD (Theorem 1) and EoPL (Corollary 14). PPAD hardness uses a modification of "
            "the Yamakawa–Zhandry construction. EoPL hardness combines PPAD hardness "
            "with prior PLS hardness by or-composition. PPP, PWPP, and PLS were already "
            "known to be hard. PPA and TFNP inherit hardness from PPAD. "
            "Theorem 15 gives a polynomial-query solver for any polynomial-time samplable "
            "UEoPL distribution, with success probability at least 2/3 and unbounded "
            "computation. The approximate equivalence to FP is in query complexity on "
            "such distributions. Theorems 36 and 39 rule out efficient public-coin "
            "reductions to PLS from PWPP and PPA, respectively, via proof-complexity "
            "lower bounds. The reductions' only randomness is the shared oracle. "
            "The gold arrows show the randomized FACTOR reductions of "
            "[Jeřábek (2016)](https://arxiv.org/abs/1207.5220)."
        ))
        heading = rom_heading("Conclusion")
        positions = {
            "TFNP": (-2.64, 2.32, 0),
            "PPA": (-5.93, 1.27, 0),
            "PPP": (-2.64, 1.27, 0),
            "PPAD": (-5.93, -0.32, 0),
            "PWPP": (-2.64, 0.05, 0),
            "PLS": (0.65, -0.73, 0),
            "FACTOR": (-2.64, -1.04, 0),
            "EoPL": (-4.35, -2.06, 0),
            "FP": (-4.72, -3.13, 0),
            "UEoPL": (-2.58, -3.13, 0),
        }
        badges = {
            name: class_badge(name).scale(1.24).move_to(position)
            for name, position in positions.items()
        }
        for name, badge in badges.items():
            if name not in ("FP", "UEoPL", "FACTOR"):
                badge[0].set_fill("#F7E3E2")
        for name in ("PPAD", "EoPL"):
            badges[name][0].set_stroke(QUESTION_COLOR, width=2.3)

        # The bottom row shows the paper's query-complexity collapse.
        inclusions = tuple(edge for edge in CLASS_INCLUSIONS if edge[0] != "FP")
        inclusion_arrows = class_inclusion_arrows(badges, inclusions)
        factor_arrows, factor_citation = factor_annotations(badges)
        query_color = "#24733D"
        for name in ("FP", "UEoPL"):
            badges[name][0].set_fill("#E2F0E6")
        equivalence = MathTex(r"\simeq", font_size=32, color=query_color).move_to((-3.65, -3.13, 0))
        intersection = MathTex(
            r"=\mathsf{PPAD}\cap\mathsf{PLS}", font_size=29, color=BLACK,
        ).next_to(badges["EoPL"], RIGHT, buff=0.16)

        separations = VGroup(
            dashed_arrow(
                badges["PWPP"].get_right() + UP * 0.12, badges["PLS"].get_left() + UP * 0.16,
                color=QUESTION_COLOR,
            ),
            dashed_arrow(
                badges["PPA"].get_bottom() + RIGHT * 0.18,
                badges["PLS"].get_top() + LEFT * 0.34,
                color=QUESTION_COLOR, control_points=((-4.75, 0.59, 0), (-0.38, 1.38, 0)),
            ),
        )
        diagram = VGroup(
            inclusion_arrows, *badges.values(), separations, factor_arrows, factor_citation,
            intersection, equivalence,
        )
        query_scope = Tex("Average-case query complexity", font_size=23, color=query_color)
        query_scope.next_to(equivalence, DOWN, buff=0.44)

        summaries = VGroup()
        for title, color, lines in (
            ("Average-case hardness", QUESTION_COLOR, (
                "PPAD and EoPL",
                "Red shading marks all hard classes.",
            )),
            ("Polynomial-query algorithm", query_color, (
                r"UEoPL, success $\geq 2/3$",
                "Allows unbounded computation.",
            )),
            ("Public-coin separations", QUESTION_COLOR, (
                "PWPP to PLS",
                "PPA to PLS",
                "Red dashes rule out reductions.",
            )),
        ):
            summaries.add(VGroup(
                Tex(title, font_size=32, color=color),
                *(Tex(line, font_size=26, color=BLACK) for line in lines),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.13))
        summaries.arrange(DOWN, aligned_edge=LEFT, buff=0.58)
        summaries.move_to((2.28, -0.40, 0), aligned_edge=LEFT)

        inclusion_key = Tex("Solid arrows show class inclusions.", font_size=23, color=EDGE_COLOR)
        inclusion_key.next_to(summaries, DOWN, aligned_edge=LEFT, buff=0.51)
        self.add(heading, diagram, query_scope, summaries, inclusion_key)
        self.wait(1.20)
