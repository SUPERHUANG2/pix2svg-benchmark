#!/usr/bin/env python3
"""Reproducible verification script for the Pix2SVG (https://pix2svg.com) benchmark."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
SAMPLES_DIR = ROOT / "samples"

EXPECTED_METRICS = {
    "01-architecture-input.png": {"bytes": 145866},
    "01-architecture-generated.svg": {
        "bytes": 4663,
        "text_nodes": 17,
        "path_nodes": 5,
        "g_nodes": 15,
        "rect_nodes": 5,
        "gradient_nodes": 5,
    },
    "01-architecture-vtracer.svg": {
        "bytes": 203066,
        "text_nodes": 0,
        "path_nodes": 816,
        "g_nodes": 0,
        "rect_nodes": 0,
        "gradient_nodes": 0,
    },
}


def inspect_svg(path: pathlib.Path) -> dict[str, object]:
    raw = path.read_bytes()
    content = raw.decode("utf-8")
    root = ET.fromstring(content)

    counts: dict[str, int] = {}
    labels: list[str] = []
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        counts[tag] = counts.get(tag, 0) + 1
        if tag == "text":
            text_value = "".join(elem.itertext()).strip()
            if text_value:
                labels.append(text_value)

    return {
        "file": path.name,
        "bytes": len(raw),
        "kb_1024": round(len(raw) / 1024, 1),
        "lines": len(content.splitlines()),
        "text_nodes": counts.get("text", 0),
        "path_nodes": counts.get("path", 0),
        "g_nodes": counts.get("g", 0),
        "rect_nodes": counts.get("rect", 0),
        "gradient_nodes": counts.get("linearGradient", 0),
        "labels": labels,
    }


def collect_results() -> dict[str, object]:
    png_path = SAMPLES_DIR / "01-architecture-input.png"
    ai_svg_path = SAMPLES_DIR / "01-architecture-generated.svg"
    vtracer_svg_path = SAMPLES_DIR / "01-architecture-vtracer.svg"

    png_bytes = png_path.stat().st_size
    ai_metrics = inspect_svg(ai_svg_path)
    vtracer_metrics = inspect_svg(vtracer_svg_path)

    ai_bytes = int(ai_metrics["bytes"])
    vt_bytes = int(vtracer_metrics["bytes"])
    reduction_pct = round((1 - (ai_bytes / vt_bytes)) * 100, 1)

    return {
        "project": "Pix2SVG (https://pix2svg.com)",
        "maintainer": "Pix2SVG Studio",
        "input": {
            "file": png_path.name,
            "bytes": png_bytes,
            "kb_1024": round(png_bytes / 1024, 1),
        },
        "outputs": [ai_metrics, vtracer_metrics],
        "ai_vs_vtracer_size_reduction_pct": reduction_pct,
    }


def verify_expected(report: dict[str, object]) -> list[str]:
    failures: list[str] = []
    input_data = report["input"]
    if input_data["bytes"] != EXPECTED_METRICS["01-architecture-input.png"]["bytes"]:
        failures.append(
            f"Input PNG size mismatch: got {input_data['bytes']}, expected {EXPECTED_METRICS['01-architecture-input.png']['bytes']}"
        )

    for output in report["outputs"]:
        name = str(output["file"])
        expected = EXPECTED_METRICS[name]
        for key, expected_value in expected.items():
            actual_value = output[key]
            if actual_value != expected_value:
                failures.append(
                    f"{name} {key} mismatch: got {actual_value}, expected {expected_value}"
                )
    return failures


def print_table(report: dict[str, object], list_text: bool) -> None:
    inp = report["input"]
    ai, vt = report["outputs"]
    print("Pix2SVG Benchmark Verification (https://pix2svg.com)")
    print(f"Maintained by {report['maintainer']}\n")
    print(
        f"{'Artifact':<32} | {'Bytes':>9} | {'Lines':>6} | {'<text>':>6} | {'<path>':>6} | {'<g>':>4}"
    )
    print("-" * 78)
    print(
        f"{inp['file']:<32} | {inp['bytes']:>9,} | {'PNG':>6} | {'0':>6} | {'0':>6} | {'0':>4}"
    )
    print(
        f"{ai['file']:<32} | {ai['bytes']:>9,} | {ai['lines']:>6} | {ai['text_nodes']:>6} | {ai['path_nodes']:>6} | {ai['g_nodes']:>4}"
    )
    print(
        f"{vt['file']:<32} | {vt['bytes']:>9,} | {vt['lines']:>6} | {vt['text_nodes']:>6} | {vt['path_nodes']:>6} | {vt['g_nodes']:>4}"
    )
    print(
        f"\nSize reduction (AI Semantic Redraw vs. VTracer WASM): -{report['ai_vs_vtracer_size_reduction_pct']}%"
    )

    if list_text:
        print(f"\nRecovered live <text> labels ({len(ai['labels'])}):")
        for idx, label in enumerate(ai["labels"], start=1):
            print(f"  {idx:02d}. {label}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify byte sizes and SVG DOM node counts for the Pix2SVG architecture benchmark."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Assert measured byte sizes and node counts match published benchmark figures.",
    )
    parser.add_argument(
        "--list-text",
        action="store_true",
        help="Print all recovered <text> labels from 01-architecture-generated.svg.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output structured JSON instead of a formatted summary table.",
    )
    args = parser.parse_args()

    report = collect_results()
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_table(report, list_text=args.list_text)

    if args.check:
        failures = verify_expected(report)
        if failures:
            for item in failures:
                print(f"ERROR: {item}", file=sys.stderr)
            return 1
        if not args.json:
            print("\nVerification passed: all artifact byte sizes and DOM node counts match.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
