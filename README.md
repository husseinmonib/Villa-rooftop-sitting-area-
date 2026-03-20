# Villa Rooftop Sitting Area — Gemini PRO Prompt Generator

A Python-based prompt generator that produces a structured, three-part workflow for **Google Gemini PRO**. The workflow takes an original 360-degree reference video of a villa's rooftop sitting area and generates five hyper-realistic image prompts from different camera angles.

## Workflow Overview

| Part | Purpose |
|------|---------|
| **1 — Session Initialisation** | Activates Python Script & Coding mode in Gemini PRO and requests the original 360-degree video attachment. |
| **2 — Structural & Architectural Analysis** | Instructs Gemini PRO to study every material, texture, reflection, colour, tone, light and shadow using real-life physics, and to memorise all dimensions with an engineering methodology. |
| **3 — Image-Generation Prompts (×5)** | Five self-contained Python-coded prompts that Gemini PRO can execute directly to produce hyper-realistic images from five distinct angles. |

### The Five Image Angles

1. **Front Elevation — Eye-Level View**
2. **Rear Three-Quarter View**
3. **Left Lateral (Side-On) View**
4. **Corner Detail — Close-Up Three-Quarter View**
5. **High-Angle Aerial Three-Quarter View (Oblique Top-Down)**

## Usage

```bash
python gemini_pro_prompts.py
```

The script prints each prompt section to stdout. Copy-paste them into a Gemini PRO session one part at a time.

👉 **For a full walkthrough** — from opening Gemini PRO to downloading the final images — see the **[Step-by-Step Guide](STEP_BY_STEP_GUIDE.md)**.

## Key Constraints

- All images are extracted solely from the **original reference video**.
- Construction dust, debris, tape, or temporary coverings are cleaned from surfaces.
- **No** elements are added, removed, replaced, or altered beyond surface cleaning.
- Physically accurate rendering of reflections, shadows, and material textures.
- No AI hallucinations or robotic uniformity artefacts.