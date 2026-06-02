"""
Claude vision API integration for photo analysis.
Detects subject position, exposure, and color temperature to fine-tune
the base style preset and calculate subject-aware crop coordinates.
Falls back gracefully when the API is unavailable.
"""
import base64
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

try:
    import anthropic
    _ANTHROPIC_AVAILABLE = True
except ImportError:
    _ANTHROPIC_AVAILABLE = False

_MODEL = "claude-sonnet-4-6"

_MEDIA_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


@dataclass
class AnalysisResult:
    notes: str = ""
    subject_type: str = "unknown"
    subject_vertical: str = "center"
    subject_horizontal: str = "center"
    horizon_tilt: float = 0.0
    adjustments: dict = field(default_factory=dict)
    crop: dict = field(default_factory=dict)
    crop_notes: str = ""


def analyze_photo(image_path: str, style_name: str, style_data: dict) -> AnalysisResult:
    """
    Send the photo to Claude vision and return fine-tuned adjustments plus crop coordinates.
    Raises RuntimeError if anthropic package is missing or API call fails.
    """
    if not _ANTHROPIC_AVAILABLE:
        raise RuntimeError(
            "anthropic package not installed. Run: pip install anthropic"
        )

    ext = Path(image_path).suffix.lower()
    media_type = _MEDIA_TYPES.get(ext, "image/jpeg")

    with open(image_path, "rb") as f:
        image_data = base64.standard_b64encode(f.read()).decode("utf-8")

    crop_ratio = style_data.get("crop_ratio", "3:2")

    prompt = f"""You are a professional photographer and Lightroom expert.
Analyze this photo for the editing style: "{style_name}".
The target crop ratio is {crop_ratio} (assume a 3:2 source sensor in landscape orientation).

Respond ONLY with valid JSON — no markdown fences, no explanation:
{{
  "notes": "one sentence: describe the photo and the key editing consideration",
  "subject_type": "brief label for the main subject",
  "subject_vertical": "top|center|bottom",
  "subject_horizontal": "left|center|right",
  "horizon_tilt_degrees": 0.0,
  "adjustments": {{
    "Exposure2012": 0.0,
    "Temperature": 0
  }},
  "crop": {{
    "CropTop": 0.0,
    "CropLeft": 0.0,
    "CropBottom": 1.0,
    "CropRight": 1.0,
    "CropAngle": 0.0,
    "HasCrop": true
  }},
  "crop_notes": "one sentence explaining crop position and angle correction"
}}

Rules:
- "adjustments" should only contain keys whose values differ from the base style (delta values to ADD).
  Only include non-zero deltas. Omit keys that need no change.
- Crop coordinates are 0.0–1.0 fractions of the original image.
  Apply the {crop_ratio} ratio and use rule-of-thirds to position the detected subject.
  Set CropAngle to correct horizon tilt (negative = counterclockwise).
- If the photo is correctly exposed, omit Exposure2012 from adjustments."""

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=_MODEL,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
    )

    text = response.content[0].text.strip()
    # Strip markdown code fences if model wraps output
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    data = json.loads(text)

    return AnalysisResult(
        notes=data.get("notes", ""),
        subject_type=data.get("subject_type", ""),
        subject_vertical=data.get("subject_vertical", "center"),
        subject_horizontal=data.get("subject_horizontal", "center"),
        horizon_tilt=float(data.get("horizon_tilt_degrees", 0.0)),
        adjustments=data.get("adjustments", {}),
        crop=data.get("crop", {}),
        crop_notes=data.get("crop_notes", ""),
    )
