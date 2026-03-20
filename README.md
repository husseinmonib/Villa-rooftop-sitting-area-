# Villa 360° Video Analyzer

A Python toolkit powered by **Google Gemini Pro** that analyses 360-degree
recorded video of a villa rooftop sitting area, memorises engineering
dimensions of facades and surface patterns, and exports professional-grade
perspective images from any angle — as if captured by an architectural
photographer.

---

## Features

| Capability | Description |
|---|---|
| **360° frame extraction** | Reads any equirectangular video and extracts frames at a configurable interval |
| **Perspective projection** | Converts panoramic frames into rectilinear images from any yaw / pitch angle using a vectorised NumPy algorithm |
| **Gemini Pro vision analysis** | Sends each perspective to `gemini-1.5-pro` for structured facade, dimension, and pattern analysis |
| **Knowledge base** | Accumulates confidence-weighted dimension estimates across all frames into a persistent JSON file |
| **Configurable viewpoints** | Ships with 7 professional photographer angles; fully customisable in `config.yaml` |

---

## Project Structure

```
Villa-rooftop-sitting-area-/
├── main.py                          # CLI entry point
├── config.yaml                      # Default configuration
├── requirements.txt                 # Python dependencies
└── villa_360_analyzer/              # Core package
    ├── __init__.py
    ├── utils.py                     # Config loading, logging, directory setup
    ├── video_processor.py           # 360° video frame extraction
    ├── perspective_generator.py     # Equirectangular → perspective projection
    ├── gemini_analyzer.py           # Gemini Pro API integration
    └── dimension_analyzer.py        # Dimension knowledge base aggregation
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your Gemini API key

Either export it as an environment variable:

```bash
export GEMINI_API_KEY="your-api-key-here"
```

Or create a local config override (not committed to git):

```bash
cp config.yaml config.local.yaml
# Edit config.local.yaml and set gemini.api_key
```

### 3. Place your video

Copy your 360° equirectangular video to `input/360_video.mp4` (or update
`video.input_path` in `config.yaml`).

### 4. Run the full pipeline

```bash
python main.py
```

### Additional options

```
# Extract frames and generate perspectives only (no Gemini API needed)
python main.py --frames-only

# Generate perspective images only (no Gemini API needed)
python main.py --perspectives-only

# Use a custom config file
python main.py --config my_config.yaml

# Override the video path
python main.py --video /path/to/my_360_video.mp4

# Limit processing to the first 5 frames
python main.py --max-frames 5

# Pass the API key directly
python main.py --api-key "your-api-key-here"
```

---

## Configuration Reference

Edit `config.yaml` (or `config.local.yaml` for local overrides):

```yaml
gemini:
  api_key: ""               # Your Gemini API key
  model: "gemini-1.5-pro"   # Model to use
  max_output_tokens: 2048
  temperature: 0.2

video:
  input_path: "input/360_video.mp4"
  frames_dir: "output/frames"
  frame_interval_seconds: 2.0   # Extract 1 frame every 2 s
  max_frames: 0                  # 0 = no limit

perspective:
  output_width: 1920
  output_height: 1080
  fov_degrees: 90
  viewpoints:
    - {name: "front_facade",       yaw: 0,   pitch: 0}
    - {name: "right_facade",       yaw: 90,  pitch: 0}
    - {name: "rear_facade",        yaw: 180, pitch: 0}
    - {name: "left_facade",        yaw: 270, pitch: 0}
    - {name: "overhead_detail",    yaw: 0,   pitch: -60}
    - {name: "low_angle_dramatic", yaw: 45,  pitch: 20}
    - {name: "three_quarter_view", yaw: 315, pitch: -15}

analysis:
  output_dir: "output/analysis"
  perspectives_dir: "output/perspectives"
  knowledge_base_path: "output/knowledge_base.json"
  dimension_confidence_threshold: 0.6
```

---

## Output

After a successful run the `output/` directory contains:

| Path | Contents |
|---|---|
| `output/frames/` | Raw equirectangular JPEG frames |
| `output/perspectives/` | Perspective JPEG images per frame × viewpoint |
| `output/analysis/` | Per-frame raw Gemini JSON responses |
| `output/knowledge_base.json` | Aggregated knowledge base with dimension estimates |
| `output/analysis.log` | Full pipeline log (if log file configured) |

### Knowledge base format (excerpt)

```json
{
  "frames_processed": 42,
  "dominant_style": "Mediterranean",
  "facade_elements": {
    "window": {
      "observations": 128,
      "average_confidence": 0.87,
      "estimated_dimensions": {
        "width_m": 1.2,
        "height_m": 1.8,
        "depth_m": null
      }
    }
  },
  "surface_patterns": {
    "stone": {
      "observations": 95,
      "textures": ["rough", "ashlar"],
      "colours": ["beige", "cream"],
      "average_coverage_percent": 62.3
    }
  }
}
```

---

## Requirements

- Python 3.10+
- A valid [Google Gemini API key](https://aistudio.google.com/app/apikey)
- An equirectangular (360°) video file

---

## License

MIT
