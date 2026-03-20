# Step-by-Step Guide — Gemini PRO Rooftop Image Workflow

Follow the steps below to start a new Gemini PRO chat, upload your 360-degree reference video, and generate five hyper-realistic images of the villa's rooftop sitting area.

---

## Prerequisites

| Requirement | Details |
|-------------|---------|
| **Python 3** | Any recent version (3.8 +) to run the prompt-generator script. |
| **Gemini PRO access** | A Google account with access to [Gemini](https://gemini.google.com/). Make sure the **Gemini Advanced / PRO** tier is active so you can use code-execution and image-generation features. |
| **Original 360° video** | The unedited, original 360-degree video of the villa's rooftop sitting area, saved on your computer in a common format (MP4, MOV, etc.). |

---

## Step 1 — Generate the Prompts Locally

Open a terminal on your computer and run the prompt-generator script:

```bash
python gemini_pro_prompts.py
```

The script prints **seven sections** to the terminal (Parts 1–2, then Prompts 1–5), each separated by a line of `=` characters.

> **Tip:** You can also redirect the output to a text file for easier copy-pasting later:
>
> ```bash
> python gemini_pro_prompts.py > prompts_output.txt
> ```

---

## Step 2 — Open Gemini PRO and Start a New Chat

1. Go to **[gemini.google.com](https://gemini.google.com/)** in your browser and sign in with your Google account.
2. Click **"New chat"** (top-left corner of the sidebar) to begin a fresh session.
3. Verify that you are on the **Gemini Advanced / PRO** model. The model name is shown near the top of the chat — if it shows a different model, click it and switch to **Gemini 2.5 Pro** (or the latest PRO model available).

---

## Step 3 — Paste Part 1 (Session Initialisation) and Upload the Video

1. **Copy** the entire **Part 1 — Session Initialisation** text from the script output (everything between the first pair of `=` separator lines).
2. **Paste** it into the Gemini PRO chat input box.
3. **Attach the video:** Before sending the message, click the **attachment / upload icon** (📎 or `+` button) in the Gemini chat input area, then select your original 360-degree video file from your computer.
4. **Send** the message (press Enter or click the send button).
5. **Wait** for Gemini PRO to acknowledge that it has activated Python coding mode and received the video.

> **Note on video size:** If your video file is very large, Gemini may take a moment to upload it. If the upload fails, consider trimming the video to under 2 GB or using a compressed version while keeping the original quality as high as possible.

---

## Step 4 — Paste Part 2 (Structural & Architectural Analysis)

1. **Copy** the entire **Part 2 — Structural & Architectural Analysis** text from the script output.
2. **Paste** it into the Gemini PRO chat input box and **send**.
3. **Wait** for Gemini PRO to complete its analysis. This step may take a minute or more — Gemini will study every frame of the video and produce a structured breakdown of:
   - Materials and textures
   - Reflections
   - Colours and tones
   - Lights and shadows
   - Dimensions and geometry
   - Patterns and repetition
4. **Review** the analysis output. If any category seems incomplete or inaccurate, ask Gemini to revisit that specific category before moving on. For example:
   > "Please re-examine the **Dimensions & Geometry** section — the parapet height looks too low in your estimate."

---

## Step 5 — Paste Prompt 1 (Front Elevation, Eye-Level View)

1. **Copy** the entire **Prompt 1** section (including the Python code block).
2. **Paste** it into the Gemini PRO chat input box and **send**.
3. Gemini PRO will execute the Python code and generate a hyper-realistic image from a **front-facing, eye-level perspective**.
4. **Wait** for the image to render. Once complete, review it for accuracy.

---

## Step 6 — Paste Prompt 2 (Rear Three-Quarter View)

1. **Copy** the entire **Prompt 2** section.
2. **Paste** and **send**.
3. Gemini PRO generates an image from a **rear three-quarter perspective**, looking through the sitting area toward the front parapet.
4. **Review** the result.

---

## Step 7 — Paste Prompt 3 (Left Lateral View)

1. **Copy** the entire **Prompt 3** section.
2. **Paste** and **send**.
3. Gemini PRO generates an image from a **left lateral (side-on) perspective**.
4. **Review** the result.

---

## Step 8 — Paste Prompt 4 (Corner Detail, Close-Up Three-Quarter)

1. **Copy** the entire **Prompt 4** section.
2. **Paste** and **send**.
3. Gemini PRO generates a **corner close-up three-quarter** image, emphasising material texture and furniture detail.
4. **Review** the result.

---

## Step 9 — Paste Prompt 5 (High-Angle Aerial, Oblique Top-Down)

1. **Copy** the entire **Prompt 5** section.
2. **Paste** and **send**.
3. Gemini PRO generates an image from a **high-angle aerial three-quarter (oblique top-down) perspective**, showing the full plan layout.
4. **Review** the result.

---

## Step 10 — Download and Review All Images

1. For each generated image, **click** on it in the Gemini chat to open the full-resolution preview.
2. Click the **download button** (usually a down-arrow icon ⬇️) to save each image to your computer.
3. Compare all five images against the original video to verify:
   - Materials, colours, and textures match the video.
   - No elements were added, removed, or altered (aside from surface cleaning).
   - Shadows and reflections are physically consistent.
   - Construction debris has been cleaned from surfaces.

---

## Tips and Troubleshooting

| Issue | Solution |
|-------|----------|
| **Gemini does not generate an image** | Make sure you are using the **Gemini Advanced / PRO** model (not the free tier). Image generation requires the paid tier. |
| **Image quality is lower than expected** | Ask Gemini to regenerate at a higher resolution: _"Please regenerate the last image at the highest resolution available (minimum 2048 × 2048 px)."_ |
| **An element was added or altered** | Remind Gemini of the constraint: _"Do NOT add any element not present in the original video. Regenerate the image preserving only original elements."_ |
| **Video upload fails** | Try compressing the video or splitting it into shorter clips. Ensure the file is under 2 GB and in MP4 or MOV format. |
| **Analysis seems incomplete** | Ask Gemini to revisit the specific section: _"Please re-analyse the **Reflections** section in more detail."_ |
| **Session loses context** | If the chat becomes too long and Gemini loses track of earlier analysis, start a **new chat** and repeat from Step 3. The prompts are self-contained, so you can re-run the workflow from scratch. |
| **Want to adjust a camera angle** | Modify the camera parameters in the corresponding prompt variable (height, lens, pitch) before pasting it into Gemini. |

---

## Quick-Reference: Full Workflow Summary

```
1.  python gemini_pro_prompts.py          ← Generate all prompts locally
2.  Open Gemini PRO → New Chat            ← Start fresh session
3.  Paste Part 1 + attach video → Send    ← Initialise + upload
4.  Paste Part 2 → Send                   ← Architectural analysis
5.  Paste Prompt 1 → Send                 ← Front eye-level image
6.  Paste Prompt 2 → Send                 ← Rear three-quarter image
7.  Paste Prompt 3 → Send                 ← Left lateral image
8.  Paste Prompt 4 → Send                 ← Corner detail image
9.  Paste Prompt 5 → Send                 ← Aerial oblique image
10. Download all 5 images                 ← Save and review
```
