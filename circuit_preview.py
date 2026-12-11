"""Render with ./run.sh manim -qh circuit_preview.py CircuitPreview."""

from manim import BLACK, DOWN, UP, Create, FadeIn, Scene, Text, VGroup

from physical_circuits import Chip, CircuitBoard, CircuitCamera, Terminal, Wire


class CircuitPreview(Scene):
    def __init__(self, *args, camera_class=CircuitCamera, **kwargs):
        super().__init__(*args, camera_class=camera_class, **kwargs)

    def construct(self):
        heading = Text("Logic circuit with an oracle gate", color=BLACK, font_size=40)
        heading.to_edge(UP, buff=0.55)
        board = CircuitBoard(9.45, 5.52)
        board.shift(DOWN * 0.28)
        xor_chip = Chip(
            r"\oplus", width=1.25, height=0.55, inputs=(-0.34, 0.34),
            label_size=58, math_label=True,
        )
        xor_chip.shift((2.60, 0.81, 0))
        oracle_chip = Chip(
            "RO", width=3.90, height=0.88, inputs=(-1.59, -0.79, 0, 0.79, 1.59),
            color="#363849", label_size=34,
        )
        oracle_chip.shift((-0.61, -0.64, 0))

        sockets = VGroup(*[
            Terminal((x, 1.99, 0), radius=0.075)
            for x in (-3.63, -2.05, -0.48, 1.17, 3.54)
        ])
        values = VGroup(*[
            Text(bit, color=BLACK, font_size=25).next_to(socket, UP, buff=0.09)
            for bit, socket in zip("00110", sockets)
        ])
        direct = VGroup(*[
            Wire(socket.get_center(), oracle_chip.input_pin(index), width=7)
            for index, socket in enumerate(sockets[:4])
        ])
        tap = direct[3].point_at_height(1.65)
        branches = VGroup(
            Wire(tap, xor_chip.input_pin(0), width=7),
            Wire(sockets[4].get_center(), xor_chip.input_pin(1), width=7),
        )
        splice = Terminal(tap, radius=0.061)
        query = Wire(xor_chip.output_pin(), oracle_chip.input_pin(4), width=7)
        readout = Terminal((-0.61, -2.21, 0), radius=0.077)
        reply = Wire(oracle_chip.output_pin(), readout.get_center(), width=7)
        output = Text("u(00111)", color=BLACK, font_size=25).next_to(readout, DOWN, buff=0.18)

        self.play(FadeIn(heading), FadeIn(board), run_time=0.75)
        cables = (direct, branches, query, reply)
        self.play(
            *[Create(group, lag_ratio=0) for group in cables],
            FadeIn(VGroup(xor_chip, oracle_chip, sockets, splice, readout)),
            run_time=1.05,
        )
        self.play(FadeIn(values), run_time=0.45)
        self.wait(0.35)
        self.play(*[wire.animate.activate() for wire in branches], run_time=0.45)
        self.play(
            *[wire.animate.activate() for wire in (*direct, query)],
            run_time=0.65,
        )
        self.play(reply.animate.activate(), FadeIn(output), run_time=0.6)
        self.wait(1.15)
