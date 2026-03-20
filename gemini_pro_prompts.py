"""
Villa Rooftop Sitting Area — Gemini PRO Prompt Generator
=========================================================

This script produces a three-part workflow designed for Google Gemini PRO:

  1. Session initialisation — activate Python coding mode and request the
     original 360-degree reference video.
  2. Architectural analysis — instruct Gemini PRO to study every material,
     texture, reflection, colour, tone, light and shadow using real-life
     physics, and to memorise all dimensions in an engineering methodology.
  3. Image-generation prompts — five self-contained, hyper-realistic image
     prompts (Python-formatted strings) that Gemini PRO can execute
     directly.  One of the five uses a high-angle aerial three-quarter
     (oblique top-down) perspective; the remaining four cover complementary
     ground-level and mid-level angles.

Usage
-----
    python gemini_pro_prompts.py

The script prints each prompt to stdout, separated by clear headers so
that the user can copy-paste them into a Gemini PRO session one at a time.
"""

# ---------------------------------------------------------------------------
# Part 1 — Session initialisation
# ---------------------------------------------------------------------------

PART_1_INIT = """
### Part 1 — Session Initialisation (Gemini PRO)

Activate **Python Script & Coding** capabilities for this entire chat
session.  All subsequent responses that involve code must be executable
Python unless stated otherwise.

**Action required from the user:**
Please attach the **original 360-degree video** of the villa's rooftop
sitting area.  This video is the sole reference source for every task that
follows.  No external assets, stock images, or AI-hallucinated elements
may be introduced at any stage.
""".strip()

# ---------------------------------------------------------------------------
# Part 2 — Structural & architectural analysis
# ---------------------------------------------------------------------------

PART_2_ANALYSIS = """
### Part 2 — Structural & Architectural Analysis (Gemini PRO)

Using the attached original 360-degree reference video as your only source
of truth, perform the following analysis.  Apply **real-life physics**
throughout.

1. **Materials & Textures** — Identify every visible building material
   (concrete, stone, tile, metal, glass, wood, fabric, paint, etc.).
   Record each material's surface finish (matte, satin, gloss, brushed,
   polished, rough-cast, etc.) and any weathering or patina.

2. **Reflections** — Map all reflective and semi-reflective surfaces.
   Note the environment they mirror, their reflectivity index, and any
   Fresnel-effect variations at shallow viewing angles.

3. **Colours & Tones** — Catalogue the colour palette in both natural
   daylight and any artificial lighting visible in the video.  Use
   approximate Hex / RGB values where possible.  Record tonal gradients
   caused by shadows, ambient occlusion, or material ageing.

4. **Lights & Shadows** — Determine the sun's position (azimuth and
   elevation) from shadow direction and length.  Identify all artificial
   light sources (recessed, pendant, strip, up-light, etc.), their colour
   temperature, and the shadow hardness they produce.

5. **Dimensions & Geometry** — Measure (or logically estimate) the height,
   width, and depth of every major facade, wall panel, parapet, column,
   beam, railing, seating element, planter, pergola, and floor pattern.
   Use an **engineering-logical methodology**: derive scale from known
   standard elements (door heights ≈ 2.1 m, step risers ≈ 15–18 cm,
   standard block sizes, railing heights ≈ 1.0–1.1 m, etc.) and
   cross-validate proportions across multiple frames.

6. **Pattern & Repetition** — Document every repeating pattern (tile
   layout, cladding module, railing balusters, lighting spacing) with its
   module size and joint / gap dimensions.

Store all of the above as structured data in memory so that the
image-generation prompts in Part 3 can reference it directly.

**Important constraints:**
- Do **not** edit, reconstruct, alter, or replace any element.
- Do **not** add any element not present in the original video.
- Only remove / clean residual construction debris, dust, or temporary
  protective coverings from material surfaces.
- Avoid hallucinations and robotic (over-uniform, over-symmetric)
  artefacts.
""".strip()

# ---------------------------------------------------------------------------
# Part 3 — Five hyper-realistic image-generation prompts
# ---------------------------------------------------------------------------

PROMPT_1_FRONT_EYE_LEVEL = """
### Prompt 1 — Front Elevation, Eye-Level View

```python
prompt_1 = (
    "Using the structured analysis from Part 2 and the original 360-degree "
    "reference video as the sole source, generate a hyper-realistic image "
    "of the villa's rooftop sitting area from a **front-facing, eye-level "
    "perspective** (camera height ≈ 1.6 m above finished floor level, "
    "lens ≈ 35 mm equivalent, minimal barrel distortion).\\n\\n"

    "Requirements:\\n"
    "- Reproduce every material, texture, colour, and tone exactly as "
    "captured in the reference video.\\n"
    "- Render reflections on glass, polished stone, and metal surfaces "
    "using physically accurate Fresnel equations.\\n"
    "- Maintain the original sunlight direction, shadow hardness, and "
    "ambient-occlusion contact shadows.\\n"
    "- Preserve all furniture, planters, railings, pergola structure, "
    "and lighting fixtures in their exact positions and proportions.\\n"
    "- Clean all material surfaces: remove any visible construction dust, "
    "debris, protective tape, or temporary coverings.\\n"
    "- Do NOT add, remove, replace, or alter any architectural element "
    "or furnishing beyond the surface cleaning described above.\\n"
    "- Output resolution: highest available (minimum 2048 × 2048 px).\\n"
    "- Avoid any AI hallucinations or robotic uniformity artefacts."
)
print(prompt_1)
```
""".strip()

PROMPT_2_REAR_THREE_QUARTER = """
### Prompt 2 — Rear Three-Quarter View

```python
prompt_2 = (
    "Using the structured analysis from Part 2 and the original 360-degree "
    "reference video as the sole source, generate a hyper-realistic image "
    "of the villa's rooftop sitting area from a **rear three-quarter "
    "perspective** (camera positioned behind and to the right of the "
    "seating zone, height ≈ 1.6 m, lens ≈ 28 mm equivalent, showing "
    "depth through the sitting area toward the front parapet and "
    "surrounding skyline).\\n\\n"

    "Requirements:\\n"
    "- Reproduce every material, texture, colour, and tone exactly as "
    "captured in the reference video.\\n"
    "- Render reflections on all glossy and metallic surfaces with "
    "physically accurate light behaviour.\\n"
    "- Maintain the original sunlight direction, shadow lengths, and "
    "ambient-occlusion contact shadows.\\n"
    "- Preserve all elements — furniture, planters, railings, pergola, "
    "lighting fixtures — in their exact positions and proportions.\\n"
    "- Clean all surfaces: remove construction dust, debris, tape, or "
    "temporary coverings only.\\n"
    "- Do NOT add, remove, replace, or alter any element beyond the "
    "surface cleaning described above.\\n"
    "- Output resolution: highest available (minimum 2048 × 2048 px).\\n"
    "- Avoid any AI hallucinations or robotic uniformity artefacts."
)
print(prompt_2)
```
""".strip()

PROMPT_3_LEFT_LATERAL = """
### Prompt 3 — Left Lateral View

```python
prompt_3 = (
    "Using the structured analysis from Part 2 and the original 360-degree "
    "reference video as the sole source, generate a hyper-realistic image "
    "of the villa's rooftop sitting area from a **left lateral (side-on) "
    "perspective** (camera aligned with the left-hand boundary wall, "
    "height ≈ 1.6 m, lens ≈ 35 mm equivalent, capturing the full length "
    "of the seating arrangement and any side-mounted cladding or "
    "planting).\\n\\n"

    "Requirements:\\n"
    "- Reproduce every material, texture, colour, and tone exactly as "
    "captured in the reference video.\\n"
    "- Render reflections and specular highlights using real-world "
    "physics (Fresnel, roughness-dependent spread).\\n"
    "- Maintain the original sun position, shadow direction, and contact "
    "shadows throughout.\\n"
    "- Preserve every element — furniture, planters, railings, pergola, "
    "lighting fixtures, floor patterns — in exact position and scale.\\n"
    "- Clean all surfaces: remove construction residue, dust, debris, "
    "tape, or temporary coverings only.\\n"
    "- Do NOT add, remove, replace, or alter any element beyond the "
    "surface cleaning described above.\\n"
    "- Output resolution: highest available (minimum 2048 × 2048 px).\\n"
    "- Avoid any AI hallucinations or robotic uniformity artefacts."
)
print(prompt_3)
```
""".strip()

PROMPT_4_CORNER_DETAIL = """
### Prompt 4 — Corner Detail View (Close-Up Three-Quarter)

```python
prompt_4 = (
    "Using the structured analysis from Part 2 and the original 360-degree "
    "reference video as the sole source, generate a hyper-realistic image "
    "of the villa's rooftop sitting area from a **corner close-up "
    "three-quarter perspective** (camera at one corner of the seating "
    "zone, slightly below eye level ≈ 1.3 m, lens ≈ 24 mm equivalent, "
    "emphasising material texture, furniture joinery, and the interplay "
    "of natural light on nearby surfaces).\\n\\n"

    "Requirements:\\n"
    "- Reproduce every material, texture, colour, and tone exactly as "
    "captured in the reference video — at close range the grain of "
    "stone, wood, and fabric weave must be clearly visible.\\n"
    "- Render micro-reflections and specular highlights on polished or "
    "metallic trim with physically based accuracy.\\n"
    "- Maintain the original lighting environment: sun direction, colour "
    "temperature, shadow softness, and ambient bounce light.\\n"
    "- Preserve every element in its exact position, proportion, and "
    "condition as seen in the video.\\n"
    "- Clean all surfaces: remove construction residue, dust, debris, "
    "tape, or temporary coverings only.\\n"
    "- Do NOT add, remove, replace, or alter any element beyond the "
    "surface cleaning described above.\\n"
    "- Output resolution: highest available (minimum 2048 × 2048 px).\\n"
    "- Avoid any AI hallucinations or robotic uniformity artefacts."
)
print(prompt_4)
```
""".strip()

PROMPT_5_HIGH_ANGLE_AERIAL = """
### Prompt 5 — High-Angle Aerial Three-Quarter View (Oblique Top-Down)

```python
prompt_5 = (
    "Using the structured analysis from Part 2 and the original 360-degree "
    "reference video as the sole source, generate a hyper-realistic image "
    "of the villa's rooftop sitting area from a **high-angle aerial "
    "three-quarter (oblique top-down) perspective** (camera elevated ≈ "
    "8–10 m above floor level at a 55–65° downward pitch, lens ≈ 35 mm "
    "equivalent, capturing the full plan layout of the sitting area — "
    "floor pattern, furniture arrangement, planters, pergola roof "
    "structure, and surrounding parapets — while still showing facade "
    "depth and material relief).\\n\\n"

    "Requirements:\\n"
    "- Reproduce every material, texture, colour, and tone exactly as "
    "captured in the reference video.\\n"
    "- From this elevated angle, floor-tile patterns, pergola-top "
    "finishes, and planter rims are prominently visible — render them "
    "with accurate geometry, grout lines, and surface wear.\\n"
    "- Render shadows cast by parapets, pergola beams, and furniture "
    "using the original sun position; ensure shadow lengths are "
    "consistent with the oblique viewing angle.\\n"
    "- Preserve every element — furniture, planters, railings, pergola, "
    "lighting fixtures, floor patterns — in exact position and scale.\\n"
    "- Clean all surfaces: remove construction residue, dust, debris, "
    "tape, or temporary coverings only.\\n"
    "- Do NOT add, remove, replace, or alter any element beyond the "
    "surface cleaning described above.\\n"
    "- Output resolution: highest available (minimum 2048 × 2048 px).\\n"
    "- Avoid any AI hallucinations or robotic uniformity artefacts."
)
print(prompt_5)
```
""".strip()

# ---------------------------------------------------------------------------
# Main — print the full workflow
# ---------------------------------------------------------------------------

SEPARATOR = "\n" + "=" * 72 + "\n"


def main() -> None:
    """Print all three parts of the Gemini PRO prompt workflow."""
    sections = [
        PART_1_INIT,
        PART_2_ANALYSIS,
        PROMPT_1_FRONT_EYE_LEVEL,
        PROMPT_2_REAR_THREE_QUARTER,
        PROMPT_3_LEFT_LATERAL,
        PROMPT_4_CORNER_DETAIL,
        PROMPT_5_HIGH_ANGLE_AERIAL,
    ]
    for section in sections:
        print(section)
        print(SEPARATOR)


if __name__ == "__main__":
    main()
