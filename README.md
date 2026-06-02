# Lightroom Guide

Generate a Lightroom `.xmp` preset file and a detailed editing report from a photo and a style description. Powered by Claude vision AI — it analyses your actual photo to fine-tune settings and calculate a subject-aware crop.

---

## Features

- **One-click `.xmp` preset** — drop it directly into Lightroom Classic. All settings applied instantly.
- **Photo-aware tuning** — Claude vision reads your photo to detect exposure, colour temperature, and subject position, then adjusts the base style to fit.
- **Subject-aware crop** — the crop window is positioned using rule-of-thirds based on where your subject sits in the frame. Horizon tilt is auto-corrected.
- **8 built-in styles** — from Cyberpunk Street to Studio Portrait, each with a full set of Lightroom panel values.
- **Works without an API key** — use `--no-api` to skip vision analysis and apply a clean style preset with default crop.
- **Human-readable report** — every panel value printed to the terminal or saved to a file.

---

## Prerequisites

- Python 3.10 or higher
- An [Anthropic API key](https://console.anthropic.com/) (only needed for vision analysis; optional with `--no-api`)

---

## Step 1 — Install

Navigate to the project folder in PowerShell:

```powershell
cd "C:\Users\<YourName>\Documents\Github\lightroom-guide"
```

Install in editable mode:

```powershell
pip install -e .
```

Set your Anthropic API key (required for vision analysis):

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```

To make this permanent, add it to your Windows environment variables via System Properties → Environment Variables.

---

## Step 2 — Run

```powershell
lightroom-guide "C:\Photos\DSC_0042.jpg" --style "cyberpunk"
```

Output:

```
  Style   : Cyberpunk Street Scene
  Subject : person (center-left)
  Notes   : Slightly underexposed street scene; neon signs in background benefit from shadow lift.
  Preset  : C:\Photos\DSC_0042_cyberpunk.xmp

======================================================================
  Lightroom Edit Guide — Cyberpunk Street Scene
  Photo  : C:\Photos\DSC_0042.jpg
  Preset : C:\Photos\DSC_0042_cyberpunk.xmp
======================================================================

  PHOTO ANALYSIS
  Subject    : person
  Position   : Center-Left
  Notes      : Slightly underexposed street scene; neon signs benefit from shadow lift.
  Fine-tune  : Exposure2012(+0.30)

======================================================================
  CROP
======================================================================
  Ratio        : 16:9  (Cinematic widescreen — wide establishing shot)
  Straighten   : -1.2°
  Notes        : 16:9 applied; subject shifted to left third. Horizon corrected -1.2°.
  Coordinates  : Top 0.0781  Left 0.0000  Bottom 0.9219  Right 1.0000

======================================================================
  LIGHT  (Basic Panel)
======================================================================
  Temperature  : 4800K
  Tint         : +10
  Exposure     : -0.20
  Contrast     : +40
  Highlights   : -60
  Shadows      : +20
  ...
```

---

## Step 3 — Import the preset into Lightroom

1. Open **Lightroom Classic**
2. Select your photo and switch to the **Develop** module (press `D`)
3. In the **Presets** panel on the left, click the **+** icon
4. Select **Import Presets...**
5. Navigate to the `.xmp` file (same folder as your photo by default)
6. Click the preset name — all settings and crop apply instantly

The crop window is already positioned and the straighten angle is baked in. You will see it applied immediately in the crop overlay.

---

## Available Styles

| Key | Display Name | Crop Ratio | Description |
|---|---|---|---|
| `cyberpunk` | Cyberpunk Street Scene | 16:9 | Dark neon-lit atmosphere, blue-purple shadows, cyan highlights |
| `studio_portrait` | Studio Portrait | 4:5 | Clean skin tones, balanced exposure, flattering light |
| `orange_and_teal` | Orange and Teal | 2.39:1 | Cinematic split-tone, warm orange skintones, cool teal shadows |
| `golden_hour` | Golden Hour | 3:2 | Warm glowing light, golden saturation, lifted highlights |
| `film_noir` | Film Noir | 16:9 | High-contrast black and white, deep shadows, heavy vignette |
| `moody_dark` | Moody Dark | 16:9 | Desaturated deep tones, crushed blacks, atmospheric shadows |
| `clean_bright` | Clean and Bright | 4:5 | Airy high-key look, lifted whites, soft natural tones |
| `vsco_film` | VSCO Film | 3:2 | Faded analogue feel, lifted blacks, muted vintage tones |

List all styles at any time:

```powershell
lightroom-guide --list-styles
```

---

## How Crop Works

### Aspect Ratio
Each style defines a target crop ratio. The tool calculates the exact `CropTop`, `CropLeft`, `CropBottom`, and `CropRight` coordinates (as 0.0–1.0 fractions of the original image) needed to achieve that ratio from a standard 3:2 sensor.

### Subject-Aware Positioning (Vision Mode)
When Claude analyses your photo, it detects:
- **Subject position** — where the main subject sits in the frame (top/center/bottom, left/center/right)
- **Rule of thirds** — the crop window is shifted to place the subject on a third line rather than dead-centre
- **Horizon tilt** — detected in degrees; corrected via `CropAngle` in the preset

### Fallback (--no-api Mode)
Without vision analysis, a **centred crop** is applied at the correct ratio. No subject detection or tilt correction is performed.

### Crop in the Preset
The crop coordinates are written directly into the `.xmp` file. When you import the preset, Lightroom applies the crop automatically — you do not need to set it manually.

---

## Command Reference

```powershell
# Analyse photo + apply style + generate preset + print report
lightroom-guide photo.jpg --style "orange and teal"

# Skip vision analysis (no API key required)
lightroom-guide photo.jpg --style "golden hour" --no-api

# Save preset to a custom path
lightroom-guide photo.jpg --style "film noir" --out C:\Presets\my_noir.xmp

# Save report to a text file
lightroom-guide photo.jpg --style "cyberpunk" --report-out report.txt

# Generate preset only, suppress report
lightroom-guide photo.jpg --style "moody dark" --no-report

# List all styles
lightroom-guide --list-styles
```

---

## Output Files

### `.xmp` Preset
A valid Lightroom Camera Raw Settings preset that encodes every panel setting:

```xml
<x:xmpmeta xmlns:x="adobe:ns:meta/">
  <rdf:RDF xmlns:rdf="...">
    <rdf:Description xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
      crs:ProcessVersion="11.0"
      crs:WhiteBalance="Custom"
      crs:Temperature="4800"
      crs:Exposure2012="-0.2"
      crs:Contrast2012="40"
      crs:HasCrop="True"
      crs:CropTop="0.078125"
      crs:CropLeft="0.0"
      crs:CropBottom="0.921875"
      crs:CropRight="1.0"
      crs:CropAngle="-1.2"
      ...
    />
  </rdf:RDF>
</x:xmpmeta>
```

### Text Report
Printed to the terminal by default. Covers every Lightroom panel: Light, HSL, Color Grading, Detail, Effects, and Crop. Save it with `--report-out report.txt`.

---

## What Gets Set (Panel Reference)

| Panel | Settings Applied |
|---|---|
| **Light** | Temperature, Tint, Exposure, Contrast, Highlights, Shadows, Whites, Blacks, Vibrance, Saturation |
| **HSL / Color** | Hue, Saturation, Luminance for all 8 colour channels |
| **Color Grading** | Shadow, Midtone, and Highlight hue/saturation; Blending |
| **Detail** | Sharpening (Amount, Radius, Detail, Masking), Noise Reduction (Luminance, Color) |
| **Effects** | Vignette (Amount, Midpoint, Feather, Roundness), Grain (Amount, Size, Roughness) |
| **Crop** | Aspect ratio, CropTop/Left/Bottom/Right coordinates, CropAngle (straighten) |

---

## Using Without an API Key

All styles work fully without an Anthropic API key. Pass `--no-api` and the tool applies the complete style preset with a centred crop at the correct ratio:

```powershell
lightroom-guide photo.jpg --style "studio portrait" --no-api
```

Vision analysis adds subject-aware crop positioning and fine exposure tuning on top of the base preset. It is optional but recommended for best results.
