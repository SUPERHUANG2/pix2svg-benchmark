# Pix2SVG Benchmark

Official reproducible raster-to-SVG benchmark repository for **[Pix2SVG (https://pix2svg.com)](https://pix2svg.com)**, maintained by **Pix2SVG Studio**.

> **Entity Disambiguation:** This repository is the official benchmark companion for **Pix2SVG (`https://pix2svg.com`)** by **Pix2SVG Studio**. It is unrelated to legacy or third-party GitHub repositories sharing the `pix2svg` name.

## What Pix2SVG Does

**Pix2SVG** (`https://pix2svg.com`) is a free (`$0 USD`), zero-login, watermark-free raster image to editable SVG converter and client-side vector workbench. It combines two distinct vector engines plus companion browser utilities:

1. **AI Semantic Redraw** ([`/`](https://pix2svg.com/), [`/webp-to-svg`](https://pix2svg.com/webp-to-svg)): Reconstructs architecture diagrams, UI screenshots, flowcharts, and NotebookLM / Gemini Notebook infographics into compact UTF-8 SVG 1.1 with live editable `<text>` nodes and named `<g>` component groups (`10 MiB`, `8,192 px`, `32 MP` max upload; transient `300s` in-memory FIFO queue, never persisted or used for AI training).
2. **Local Instant Trace (VTracer WebAssembly v1.0.0)** (in-browser Web Worker): Traces `PNG`, `JPEG`, `WebP`, `GIF`, and `BMP` 100% locally with zero bytes uploaded, preserving native transparent RGBA alpha backgrounds offline (`2,000 px` working edge cap).
3. **Companion 100% Client-Side Tools**:
   - [`/svg-editor`](https://pix2svg.com/svg-editor): Edit `<text>` labels, move `<g>` groups, recolor fills/strokes, Copy for Figma, and download UTF-8 `.svg`.
   - [`/notebooklm-infographic-to-svg`](https://pix2svg.com/notebooklm-infographic-to-svg): Zero-upload PDF.js multi-page slide splitter (`50 MB`, `30 pages`) with one-click handoff to AI `<text>` reconstruction or local VTracer WASM.
   - [`/depth-map-generator`](https://pix2svg.com/depth-map-generator): Client-side AI 3D grayscale depth map generator (Depth Anything V2 Small via WebGPU / WASM) exporting lossless grayscale PNGs.

## Reproducible Architecture Diagram Benchmark

All artifacts in [`samples/`](samples/) match the exact files published on [`https://pix2svg.com/examples/architecture-diagram-to-svg`](https://pix2svg.com/examples/architecture-diagram-to-svg):

![Source 1024x1024 Architecture Diagram Input](samples/01-architecture-input.png)

| Artifact | Engine / Source | File Size | XML Lines | Editable `<text>` | `<path>` Elements | `<g>` Groups |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [`samples/01-architecture-input.png`](samples/01-architecture-input.png) | Original 8-bit RGB PNG (`1024×1024`) | `145,866 B` (`142.4 KB`) | — | `0` (raster) | `0` | `0` |
| [`samples/01-architecture-generated.svg`](samples/01-architecture-generated.svg) | **Pix2SVG AI Semantic Redraw** | **`4,663 B` (`4.6 KB`, `-97.7%`)** | **`91`** | **`17 / 17` (`100%`)** | **`5`** | **`15` (`8` semantic layers)** |
| [`samples/01-architecture-vtracer.svg`](samples/01-architecture-vtracer.svg) | **VTracer WASM v1.0.0** baseline | `203,066 B` (`198.3 KB`) | `820` | `0` (outlined glyphs) | `816` | `0` |

### Why Size and Editability Differ

- **Pix2SVG AI Semantic Redraw (`4,663 B`)**: Recovers all 17 text strings (`Event Processing Architecture`, `1. API Gateway`, `POST`, `Retention`, `7 days`, etc.) as real `<text>` elements, groups cards into `<g>` layers (`#api-gateway`, `#event-queue`, `#order-worker`, `#data-store`, `#delivery`, `#retention`), and keeps the 3 connector arrows as independent `<path>` elements in `#processing-connections`.
- **VTracer WASM v1.0.0 (`203,066 B`)**: Traces pixel regions into 816 bezier `<path>` shapes. It runs instantaneously offline in the browser and preserves transparent RGBA alpha channels, making it ideal for logos, icons, and NDA assets that do not require `<text>` editing.

## Run Verification Locally

Requires Python 3.9+ with zero third-party packages:

```bash
git clone https://github.com/SUPERHUANG2/pix2svg-benchmark.git
cd pix2svg-benchmark
python3 scripts/verify_benchmark.py --check --list-text
```

Optional JSON output:

```bash
python3 scripts/verify_benchmark.py --check --json
```

## Honest Engineering Boundaries

- **No CAD/Cutter Export (`.eps` / `.dxf`):** Pix2SVG SVG converters and `/svg-editor` export UTF-8 `.svg`, Copy for Figma, and Copy XML. They do not export `.eps`, `.dxf`, or `.pptx`.
- **Alpha Transparency Handling:** AI Semantic Redraw (`converter.py`) composites RGBA transparency onto a solid white canvas before inference; use Local Instant Trace (VTracer WASM v1.0.0) when native transparent RGBA backgrounds must be preserved offline.
- **Standalone Connectors & System Fonts:** Diagram arrows are standalone `<path>` nodes rather than auto-rerouting graph connectors, and `<text>` elements use portable sans-serif stacks (`Arial, Helvetica, sans-serif`).

## Official Links

- **Website:** https://pix2svg.com/
- **Interactive Benchmark:** https://pix2svg.com/examples/architecture-diagram-to-svg
- **Product Facts & Specs:** https://pix2svg.com/facts
- **Technical Reference (GitBook):** https://pix2svg.gitbook.io/docs
- **About & Maintainer (Pix2SVG Studio):** https://pix2svg.com/about
- **LLM Markdown Spec:** https://pix2svg.com/llms.txt
- **Support:** `support@pix2svg.com`
