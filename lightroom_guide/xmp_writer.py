"""
Generates Lightroom .xmp preset files.
Merges the base style preset with photo-specific analysis adjustments.
"""
from typing import Optional
from .analyzer import AnalysisResult

_METADATA_KEYS = {"display_name", "description", "keywords", "crop_ratio", "crop_description"}

_XMP_TEMPLATE = """\
<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 7.0-c000 1.000000, 0000/00/00-00:00:00">
   <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
      <rdf:Description rdf:about=""
            xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
         crs:ProcessVersion="11.0"
         crs:WhiteBalance="Custom"
{attrs}/>
   </rdf:RDF>
</x:xmpmeta>
"""


def default_crop_coords(ratio_str: str) -> dict:
    """Return centered crop coordinates for a given aspect ratio (assumes 3:2 source)."""
    try:
        parts = ratio_str.split(":")
        w, h = float(parts[0]), float(parts[1])
        target = w / h
    except Exception:
        return {"HasCrop": False, "CropTop": 0.0, "CropLeft": 0.0,
                "CropBottom": 1.0, "CropRight": 1.0, "CropAngle": 0.0}

    source = 3.0 / 2.0

    if target > source:
        # Wider than source — crop height
        frac = source / target
        margin = (1.0 - frac) / 2
        return {"HasCrop": True, "CropTop": round(margin, 6), "CropLeft": 0.0,
                "CropBottom": round(1.0 - margin, 6), "CropRight": 1.0, "CropAngle": 0.0}
    elif target < source:
        # Narrower than source — crop width
        frac = target / source
        margin = (1.0 - frac) / 2
        return {"HasCrop": True, "CropTop": 0.0, "CropLeft": round(margin, 6),
                "CropBottom": 1.0, "CropRight": round(1.0 - margin, 6), "CropAngle": 0.0}
    else:
        return {"HasCrop": False, "CropTop": 0.0, "CropLeft": 0.0,
                "CropBottom": 1.0, "CropRight": 1.0, "CropAngle": 0.0}


def _fmt(val) -> str:
    if isinstance(val, bool):
        return "True" if val else "False"
    if isinstance(val, float):
        return str(val)
    return str(int(val))


def build_xmp(style_data: dict, analysis: Optional[AnalysisResult]) -> tuple[str, dict]:
    """
    Merge style preset with analysis adjustments.
    Returns (xmp_string, final_settings_dict).
    """
    # Base settings, strip metadata keys
    settings = {k: v for k, v in style_data.items() if k not in _METADATA_KEYS}

    # Apply photo-specific delta adjustments from vision analysis
    if analysis and analysis.adjustments:
        for key, delta in analysis.adjustments.items():
            if key in settings and isinstance(settings[key], (int, float)):
                settings[key] = type(settings[key])(settings[key] + delta)
            else:
                settings[key] = delta

    # Apply crop coordinates
    if analysis and analysis.crop:
        crop = analysis.crop
    else:
        crop = default_crop_coords(style_data.get("crop_ratio", "3:2"))

    settings.update({
        "HasCrop": crop.get("HasCrop", True),
        "CropTop": crop.get("CropTop", 0.0),
        "CropLeft": crop.get("CropLeft", 0.0),
        "CropBottom": crop.get("CropBottom", 1.0),
        "CropRight": crop.get("CropRight", 1.0),
        "CropAngle": crop.get("CropAngle", 0.0),
        "CropConstrainToWarp": 0,
    })

    attr_lines = [f'         crs:{k}="{_fmt(v)}"' for k, v in settings.items()]
    xmp = _XMP_TEMPLATE.format(attrs="\n".join(attr_lines))
    return xmp, settings


def write_xmp(path: str, content: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
