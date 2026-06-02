"""
Formats the editing guide as a human-readable report.
"""
from typing import Optional
from .analyzer import AnalysisResult


def build_report(
    style_data: dict,
    final_settings: dict,
    analysis: Optional[AnalysisResult],
    source_file: str = "",
    xmp_path: str = "",
) -> str:
    sep = "=" * 70
    lines = [
        "",
        sep,
        f"  Lightroom Edit Guide — {style_data['display_name']}",
    ]
    if source_file:
        lines.append(f"  Photo  : {source_file}")
    if xmp_path:
        lines.append(f"  Preset : {xmp_path}")
    lines.append(sep)

    # Photo analysis section
    if analysis:
        lines += [
            "",
            "  PHOTO ANALYSIS",
            f"  Subject    : {analysis.subject_type}",
            f"  Position   : {analysis.subject_vertical.capitalize()}-{analysis.subject_horizontal.capitalize()}",
            f"  Notes      : {analysis.notes}",
        ]
        if analysis.adjustments:
            lines.append("  Fine-tune  : " + ", ".join(
                f"{k}({'+' if v > 0 else ''}{v})" for k, v in analysis.adjustments.items()
            ))
    else:
        lines += [
            "",
            "  PHOTO ANALYSIS",
            "  (Skipped — style defaults applied. Use without --no-api for photo-specific tuning.)",
        ]

    # Crop
    crop_ratio = style_data.get("crop_ratio", "3:2")
    crop_desc = style_data.get("crop_description", "")
    crop_notes = analysis.crop_notes if analysis else "Centered crop applied based on style ratio."
    lines += [
        "",
        sep,
        "  CROP",
        sep,
        f"  Ratio        : {crop_ratio}  ({crop_desc})",
        f"  Straighten   : {final_settings.get('CropAngle', 0.0):+.1f}°",
        f"  Notes        : {crop_notes}",
        f"  Coordinates  : Top {final_settings.get('CropTop', 0.0):.4f}  "
        f"Left {final_settings.get('CropLeft', 0.0):.4f}  "
        f"Bottom {final_settings.get('CropBottom', 1.0):.4f}  "
        f"Right {final_settings.get('CropRight', 1.0):.4f}",
    ]

    # Basic / Light
    lines += [
        "",
        sep,
        "  LIGHT  (Basic Panel)",
        sep,
        f"  Temperature  : {int(final_settings.get('Temperature', 5500))}K",
        f"  Tint         : {_s(final_settings.get('Tint', 0))}",
        f"  Exposure     : {_f(final_settings.get('Exposure2012', 0.0))}",
        f"  Contrast     : {_s(final_settings.get('Contrast2012', 0))}",
        f"  Highlights   : {_s(final_settings.get('Highlights2012', 0))}",
        f"  Shadows      : {_s(final_settings.get('Shadows2012', 0))}",
        f"  Whites       : {_s(final_settings.get('Whites2012', 0))}",
        f"  Blacks       : {_s(final_settings.get('Blacks2012', 0))}",
        f"  Vibrance     : {_s(final_settings.get('Vibrance', 0))}",
        f"  Saturation   : {_s(final_settings.get('Saturation', 0))}",
    ]

    # HSL
    colors = ["Red", "Orange", "Yellow", "Green", "Aqua", "Blue", "Purple", "Magenta"]
    abbr = [c[:3] for c in colors]

    def hsl_row(prefix):
        return "  ".join(
            f"{a}:{_s(final_settings.get(f'{prefix}{c}', 0))}"
            for a, c in zip(abbr, colors)
        )

    lines += [
        "",
        sep,
        "  HSL / COLOR",
        sep,
        f"  Hue  : {hsl_row('HueAdjustment')}",
        f"  Sat  : {hsl_row('SaturationAdjustment')}",
        f"  Lum  : {hsl_row('LuminanceAdjustment')}",
    ]

    # Color Grading
    lines += [
        "",
        sep,
        "  COLOR GRADING",
        sep,
        f"  Shadows    : Hue {int(final_settings.get('ColorGradeShadowHue', 0))}  "
        f"Sat {int(final_settings.get('ColorGradeShadowSat', 0))}",
        f"  Midtones   : Hue {int(final_settings.get('ColorGradeMidtoneHue', 0))}  "
        f"Sat {int(final_settings.get('ColorGradeMidtoneSat', 0))}",
        f"  Highlights : Hue {int(final_settings.get('ColorGradeHighlightHue', 0))}  "
        f"Sat {int(final_settings.get('ColorGradeHighlightSat', 0))}",
        f"  Blending   : {int(final_settings.get('ColorGradeBlending', 50))}",
    ]

    # Detail
    lines += [
        "",
        sep,
        "  DETAIL",
        sep,
        f"  Sharpening : Amount {int(final_settings.get('Sharpness', 40))}  "
        f"Radius {final_settings.get('SharpenRadius', 1.0):.1f}  "
        f"Detail {int(final_settings.get('SharpenDetail', 25))}  "
        f"Masking {int(final_settings.get('SharpenEdgeMasking', 0))}",
        f"  Noise Red. : Luminance {int(final_settings.get('LuminanceSmoothing', 0))}  "
        f"Color {int(final_settings.get('ColorNoiseReduction', 0))}",
    ]

    # Effects
    lines += [
        "",
        sep,
        "  EFFECTS",
        sep,
        f"  Vignette   : Amount {int(final_settings.get('PostCropVignetteAmount', 0))}  "
        f"Midpoint {int(final_settings.get('PostCropVignetteMidpoint', 50))}  "
        f"Feather {int(final_settings.get('PostCropVignetteFeather', 50))}  "
        f"Roundness {int(final_settings.get('PostCropVignetteRoundness', 0))}",
        f"  Grain      : Amount {int(final_settings.get('GrainAmount', 0))}  "
        f"Size {int(final_settings.get('GrainSize', 25))}  "
        f"Roughness {int(final_settings.get('GrainFrequency', 50))}",
    ]

    # Import instructions
    lines += [
        "",
        sep,
        "  HOW TO IMPORT INTO LIGHTROOM",
        sep,
        "  1. Open Lightroom Classic",
        "  2. Switch to the Develop module (press D)",
        "  3. In the Presets panel on the left, click the + icon",
        "  4. Select 'Import Presets...'",
        f"  5. Navigate to and select: {xmp_path}",
        "  6. Click on the preset name to apply it to your photo",
        "  Note: crop coordinates and straighten angle are embedded in the preset.",
        sep,
        "",
    ]

    return "\n".join(lines)


def _s(val) -> str:
    """Format signed integer."""
    v = int(val)
    return f"{v:+d}" if v != 0 else "0"


def _f(val) -> str:
    """Format signed float."""
    return f"{float(val):+.2f}"
