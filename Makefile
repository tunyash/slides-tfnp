QUALITY ?= l
EXPORT_FILE ?= exports/tfnp.pptx
SCENES := TFNPTitle TFNPRandomOracle TFNPPPADHardness TFNPUEoPLUpperBound TFNPConclusion

render_scenes = ./run.sh manim-slides --silent render --silent -q "$(1)" tfnp_talk.py $(SCENES)

.PHONY: render present export check

render:
	$(call render_scenes,$(QUALITY))

present:
	./run.sh manim-slides --silent present $(SCENES)

export:
	$(call render_scenes,h)
	@set -eu; \
	output_dir="$$(dirname "$(EXPORT_FILE)")"; \
	mkdir -p "$$output_dir"; \
	tmp_dir="$$(mktemp -d "$$output_dir/.pptx-export.XXXXXX")"; \
	trap 'rm -rf "$$tmp_dir"' EXIT; \
	./run.sh manim-slides --silent convert --to pptx $(SCENES) "$$tmp_dir/deck.pptx"; \
	./run.sh python keynote_compat.py "$$tmp_dir/deck.pptx" "$$tmp_dir/compatible.pptx" \
		--slide-configs $(addprefix slides/,$(addsuffix .json,$(SCENES))); \
	mv -f "$$tmp_dir/compatible.pptx" "$(EXPORT_FILE)"; \
	printf 'Exported %s\n' "$(EXPORT_FILE)"

check:
	./run.sh bash -c 'command -v ffmpeg && command -v latex && command -v dvisvgm'
	./run.sh manim-slides --silent checkhealth
