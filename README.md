# TFNP in the Random Oracle Model

Manim Slides presentation for [*TFNP in the Random Oracle Model*](https://arxiv.org/abs/2611.05308).
The paper establishes average-case hardness for PPAD and EoPL, gives a
polynomial-query algorithm for UEoPL with unbounded computation, and studies
public-coin reductions between TFNP subclasses. The local manuscript is in
[`TFNPpaper`](../TFNPpaper/69ea36798c6f5c3889a6d558/main.tex).

The workflow follows the [sampling-slides project](../sampling-slides/README.md).
The opening scene starts with all ten authors in manuscript order. Advance to
introduce the total-search formula, then press **Right** once per example. Each
example stays visible as the next one appears. The first four have animated
diagrams. After the examples, advance to see how a circuit gives a succinct
representation of the PPP collision problem. The class badges then form an
inclusion diagram with reveals for average-case hardness under cryptographic
assumptions. The final section introduces the random oracle as a row of
pre-tossed coins, revisits the PPP circuit definition, and animates a
five-bit input through a circuit with an oracle gate. Press **Right** to
advance from the upstream gates to the oracle lookup and then to the remaining
gates. After the collision query lower bound, the TFNP inclusion diagram
returns. Advance to reveal PPP and PLS hardness, then the conditional
UEoPL result. On **Our results**, advance through PPAD hardness, EoPL hardness,
the checks for its superclasses, the UEoPL query algorithm, and the two
public-coin separations from PLS. Full references and coin photo credits are
in the presenter notes. The conclusion brings all of the paper's results
together in one class diagram.
Portraits are stored locally in `assets/authors/`, with source links in the title
slide’s presenter notes. [`manim.cfg`](manim.cfg) sets the white background for
every scene.

## Setup

Use Python 3.12 with Cairo, Pango, `pkg-config`, and FFmpeg. Install a TeX
distribution with `latex`, `dvisvgm`, and Manim’s default LaTeX packages. A full
MacTeX installation supplies the TeX tools on macOS.

For a fresh macOS setup with Homebrew and MacTeX, run the following from this
folder.

```bash
brew install python@3.12 cairo pango pkgconf ffmpeg
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make check
```

The dependency pins match the reference deck. PySide6 provides the interactive
player. The launcher prefers `.venv/bin` and looks for TeX in
`.tools/TinyTeX/bin/universal-darwin` or `/Library/TeX/texbin`. For other TeX
installations, put `latex` and `dvisvgm` on your `PATH`.

On the Mac with the existing `sampling-slides` setup, the local
`.tools/reference-venv` and `.tools/TinyTeX` links let you run `make check` and
`make render` with the reference installation.

## Render and present

```bash
make render             # Render a quick preview
make present            # Open the rendered deck
make render QUALITY=h   # Re-render at 1080p
```

Render or present the random oracle section on its own with
`make render SCENES=TFNPRandomOracle` or `make present SCENES=TFNPRandomOracle`.

In the player, use **Right** and **Left** to move between slides, **Space** to
play or pause, **F** to toggle full screen, and **Q** to quit. Re-run the render
after changing a scene. Manim writes videos and LaTeX output to `media/` and
Manim Slides writes the player’s metadata and clips to `slides/`.

## Export to PowerPoint

```bash
make export
```

This renders the full deck at 1920 × 1080 and 60 fps and writes
`exports/tfnp.pptx` with embedded animation clips and speaker notes. Pass
`SCENES` to export a subset and `EXPORT_FILE` to choose a different path.

```bash
make export SCENES=TFNPRandomOracle EXPORT_FILE="exports/random-oracle.pptx"
```

## Add scenes

Define a `Slide` subclass in [`tfnp_talk.py`](tfnp_talk.py), use `Tex` or
`MathTex` with `color=BLACK` for text and equations, and call `self.next_slide()`
between animations where the presenter should pause. Add the class name to
`SCENES` in the [`Makefile`](Makefile) in presentation order. To work on one
scene, pass its name to both commands.

```bash
make render SCENES=TFNPTitle
make present SCENES=TFNPTitle
```

[Manim installation guide](https://docs.manim.community/en/stable/installation.html) ·
[Manim Slides command reference](https://manim-slides.eertmans.be/latest/reference/cli.html)

## Physical circuits

[`physical_circuits.py`](physical_circuits.py) provides Manim objects for the
PPP and random-oracle circuit illustrations. `CircuitBoard` draws an amber
laminate substrate. `Chip` draws a notched package with one flat pad per
input or output. Set `math_label=True` to label a chip with a LaTeX symbol.
`input_pin()` and `output_pin()` locate the pads after layout.
`Wire` routes gold traces between pins or through waypoints. Pass two
cubic `controls` and enable `start_terminal` and `end_terminal` to draw a curved
jumper across another trace. Use `Terminal` to mark a junction and
`wire.animate.activate()` to brighten a trace.

Pass `camera_class=CircuitCamera` when creating a Cairo scene to apply the
photographic grain. The gold traces and pads use a crop of the U.S. Mint
penny reverse. The chip faces use a separate crop of the obverse, relit in
dark gray. See the [photo credits](assets/direct_product/credits.md).

Render the standalone test scene with

```bash
./run.sh manim -qh -o circuit_preview circuit_preview.py CircuitPreview
```
# slides-tfnp
# slides-tfnp
