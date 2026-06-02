"""
CLI entry point.

Usage:
    lightroom-guide <photo> --style <style> [options]
    python -m lightroom_guide <photo> --style <style> [options]

Options:
    --style TEXT         Style name or description (e.g. "cyberpunk", "orange and teal")
    --out PATH           Output path for the .xmp preset file
    --report-out PATH    Write the text report to PATH instead of stdout
    --no-report          Suppress the report output
    --no-api             Skip Claude vision analysis; apply style defaults only
    --list-styles        List all available styles and exit
"""
import argparse
import os
import sys

from .styles.presets import match_style, list_styles
from .analyzer import analyze_photo
from .xmp_writer import build_xmp, write_xmp
from .reporter import build_report


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="lightroom-guide",
        description="Generate a Lightroom .xmp preset and editing guide from a photo and style.",
    )
    parser.add_argument("photo", nargs="?", help="Path to the photo (.jpg, .jpeg, .png, .webp)")
    parser.add_argument("--style", default="", metavar="TEXT",
                        help='Style to apply, e.g. "cyberpunk", "studio portrait", "orange and teal"')
    parser.add_argument("--out", metavar="PATH", default=None,
                        help="Output path for the .xmp preset (default: <photo>_<style>.xmp)")
    parser.add_argument("--report-out", metavar="PATH", default=None,
                        help="Write report to file instead of stdout")
    parser.add_argument("--no-report", action="store_true",
                        help="Suppress the editing report")
    parser.add_argument("--no-api", action="store_true",
                        help="Skip Claude vision analysis and use style defaults only")
    parser.add_argument("--list-styles", action="store_true",
                        help="List all available styles and exit")
    args = parser.parse_args(argv)

    if args.list_styles:
        print(list_styles())
        return

    if not args.photo:
        parser.error("photo path is required. Use --list-styles to see available styles.")

    if not os.path.isfile(args.photo):
        print(f"Error: file not found: {args.photo}", file=sys.stderr)
        sys.exit(1)

    # Match style
    style_key, style_data = match_style(args.style)
    print(f"  Style   : {style_data['display_name']}")

    # Analyse photo with Claude vision
    analysis = None
    if not args.no_api:
        try:
            analysis = analyze_photo(args.photo, style_data["display_name"], style_data)
            print(f"  Subject : {analysis.subject_type} ({analysis.subject_vertical}-{analysis.subject_horizontal})")
            print(f"  Notes   : {analysis.notes}")
        except Exception as exc:
            print(f"  Warning : Vision analysis skipped ({exc}). Using style defaults.", file=sys.stderr)

    # Build XMP
    xmp_content, final_settings = build_xmp(style_data, analysis)

    # Write XMP file
    xmp_path = args.out
    if xmp_path is None:
        base = os.path.splitext(args.photo)[0]
        xmp_path = f"{base}_{style_key}.xmp"
    write_xmp(xmp_path, xmp_content)
    print(f"  Preset  : {xmp_path}")

    # Report
    if not args.no_report:
        report = build_report(style_data, final_settings, analysis,
                              source_file=args.photo, xmp_path=xmp_path)
        if args.report_out:
            with open(args.report_out, "w", encoding="utf-8") as fh:
                fh.write(report)
            print(f"  Report  : {args.report_out}")
        else:
            print(report)


if __name__ == "__main__":
    main()
