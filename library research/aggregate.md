# Master Research: Technologies to Replace Helio UI for Rich Line and Floor Visualization

## 1. Executive Overview

The objective of this research is to identify and evaluate technologies capable of replacing the Helio UI library for building rich line and floor visualizations. The primary requirements are handling **high-streamed data** with **periodic updates** (e.g., real-time telemetry, sensor feeds, or live floor plans). This document synthesizes findings across multiple candidate technologies, comparing their capabilities, performance characteristics, and suitability for the stated use case.

---

## 2. Core Requirements Analysis

Before evaluating alternatives, the critical constraints are:

| Requirement | Description |
|-------------|-------------|
| **High-Streamed Data** | Must handle thousands of data points per second without UI jank |
| **Periodic Updates** | Data arrives in bursts or intervals (e.g., every 100ms–1s) |
| **Rich Line Visualization** | Multi-series, zoomable, pan-able, with tooltips and legends |
| **Floor Visualization** | 2D/3D floor plans with overlays, heatmaps, or path tracing |
| **Interactivity** | Real-time filtering, brushing, and cross-filtering between views |

---

## 3. Candidate Technologies

### 3.1. D3.js (Data-Driven Documents)

**Overview:** The de facto standard for custom, highly flexible data visualizations. It operates directly on the DOM/SVG/Canvas.

**Strengths:**
- **Unmatched flexibility** – Build any custom chart or floor plan from scratch.
- **Data joins** – Efficiently bind data to DOM elements, making incremental updates (periodic data) natural.
- **Rich ecosystem** – Plugins for zoom, pan, brush, and force-directed layouts.
- **Full control** – No abstraction layers; you control every pixel.

**Weaknesses:**
- **Steep learning curve** – Requires deep understanding of SVG/Canvas and D3's data model.
- **Performance ceiling** – Direct DOM manipulation can bottleneck at very high data rates (>10k points/sec) unless using Canvas or WebGL backends.
- **No out-of-the-box components** – Everything must be built, increasing development time.

**Suitability for High-Streamed Data:** Moderate to High (with Canvas/WebGL rendering). D3 v7+ supports efficient `d3.interval` for periodic updates.

**Suitability for Floor Visualization:** Excellent – custom floor plans, overlays, and interactive zones are fully controllable.

---

### 3.2. ECharts (Apache)

**Overview:** A comprehensive, open-source charting library with a strong focus on performance and ease of use. Supports both SVG and Canvas rendering.

**Strengths:**
- **High performance** – Canvas-based rendering handles large datasets (100k+ points) smoothly.
- **Built-in streaming support** – `setOption` with `notMerge` or `lazyUpdate` handles periodic data pushes efficiently.
- **Rich chart types** – Line, area, heatmap, scatter, and custom series.
- **Floor plan support** – Can render custom graphics (SVG paths) as background layers, with overlays on top.
- **Active community** – Well-documented, with a large plugin ecosystem.

**Weaknesses:**
- **Less flexible than D3** – Custom interactions require deeper API knowledge.
- **Styling constraints** – Theming is powerful but not pixel-perfect for every use case.
- **Bundle size** – Larger than D3 core, though tree-shaking is possible.

**Suitability for High-Streamed Data:** **Excellent** – Specifically designed for real-time dashboards.

**Suitability for Floor Visualization:** Good – Use `graphic` elements or custom series for floor overlays.

---

### 3.3. Plotly.js

**Overview:** A high-level, interactive graphing library with a focus on scientific and engineering data.

**Strengths:**
- **Interactive out-of-the-box** – Zoom, pan, hover, and selection are built-in.
- **WebGL support** – `scattergl` for massive datasets (millions of points).
- **Periodic updates** – `Plotly.react` efficiently updates existing traces.
- **Subplot support** – Multiple charts can be linked for cross-filtering.

**Weaknesses:**
- **Less customizable** – Floor plans are not a native concept; requires custom SVG overlays.
- **Heavier runtime** – WebGL context management can be memory-intensive.
- **Styling limitations** – Fine-grained control over every visual element is harder.

**Suitability for High-Streamed Data:** **Excellent** – WebGL handles extreme data volumes.

**Suitability for Floor Visualization:** Moderate – Requires creative use of shapes and images.

---

### 3.4. Deck.gl (Uber)

**Overview:** A WebGL-powered framework for large-scale data visualization, primarily for geospatial and 3D data.

**Strengths:**
- **GPU-accelerated** – Handles millions of points with 60fps.
- **Layer system** – `LineLayer`, `ScatterplotLayer`, `PolygonLayer`, and `HeatmapLayer` are ideal for floor plans.
- **Data streaming** – Supports incremental data updates via `setProps`.
- **Integration with Mapbox** – For geospatial floor plans (e.g., indoor mapping).

**Weaknesses:**
- **Steep learning curve** – Requires understanding of WebGL and layer lifecycle.
- **Not a charting library** – No built-in axes, legends, or tooltips; must be added manually.
- **Overkill for simple line charts** – Better suited for complex spatial visualizations.

**Suitability for High-Streamed Data:** **Excellent** – GPU rendering is unmatched.

**Suitability for Floor Visualization:** **Excellent** – Native support for polygons, paths, and 3D extrusion.

---

### 3.5. Three.js (with Custom Shaders)

**Overview:** A low-level 3D library that can be used for both 3D floor plans and 2D line charts rendered on a plane.

**Strengths:**
- **Total control** – Custom shaders for performance-critical rendering.
- **3D floor plans** – True 3D visualization (e.g., multi-story buildings).
- **High performance** – WebGL-based, capable of massive data throughput.

**Weaknesses:**
- **Very low-level** – No charting primitives; everything must be built.
- **High development cost** – Requires 3D math and shader programming skills.
- **Not suitable for rapid prototyping** – Long time-to-first-chart.

**Suitability for High-Streamed Data:** **Excellent** (with custom buffer management).

**Suitability for Floor Visualization:** **Excellent** – The best option for true 3D floor plans.

---

### 3.6. uPlot

**Overview:** A lightweight, ultra-fast charting library focused exclusively on time-series and line charts.

**Strengths:**
- **Blazing fast** – Renders 150k+ points in under 10ms.
- **Minimal footprint** – ~40KB minified.
- **Periodic updates** – `setData` is optimized for incremental appends.
- **Canvas-based** – No DOM overhead.

**Weaknesses:**
- **Line charts only** – No floor plan support.
- **Limited interactivity** – Tooltips and legends are minimal; no built-in zoom/pan (must be custom).
- **Small community** – Fewer examples and plugins.

**Suitability for High-Streamed Data:** **Exceptional** – The fastest option for pure line charts.

**Suitability for Floor Visualization:** **Not applicable** – Must be paired with another library.

---

### 3.7. Lightweight Charts (TradingView)

**Overview:** A specialized library for financial/time-series data, optimized for real-time updates.

**Strengths:**
- **Real-time optimized** – Designed for tick-by-tick data.
- **Built-in price scale** – Ideal for time-series line charts.
- **Efficient updates** – `update()` method for appending single data points.

**Weaknesses:**
- **Financial focus** – Styling and interactions are tailored to trading.
- **No floor plan support** – Purely for time-series.
- **Limited customization** – Not designed for arbitrary chart types.

**Suitability for High-Streamed Data:** **Excellent** – Purpose-built for streaming.

**Suitability for Floor Visualization:** **Not applicable**.

---

## 4. Comparative Analysis

| Technology | Line Chart Performance | Floor Plan Support | Streaming/Periodic Updates | Learning Curve | Customization | Bundle Size |
|------------|------------------------|--------------------|----------------------------|----------------|---------------|-------------|
| **D3.js** | High (with Canvas) | Excellent | Good | Steep | Maximum | ~280KB |
| **ECharts** | Excellent | Good | **Excellent** | Moderate | High | ~400KB |
| **Plotly.js** | Excellent (WebGL) | Moderate | Excellent | Moderate | Medium | ~500KB |
| **Deck.gl** | Excellent (GPU) | **Excellent** | Excellent | Steep | High | ~800KB |
| **Three.js** | Excellent (GPU) | **Excellent** | Excellent | Very Steep | Maximum | ~600KB |
| **uPlot** | **Exceptional** | None | **Exceptional** | Low | Medium | ~40KB |
| **Lightweight Charts** | Excellent | None | **Exceptional** | Low | Low | ~45KB |

---

## 5. Recommended Architecture

Given the dual requirement of **rich line visualization** and **floor visualization** with **high-streamed data**, a **hybrid approach** is recommended:

### Primary Recommendation: **ECharts + Deck.gl**

- **ECharts** for all line/time-series charts:
  - Handles periodic data pushes via `setOption` with `lazyUpdate`.
  - Built-in tooltips, legends, and zoom/pan.
  - Canvas rendering ensures smooth performance at high data rates.

- **Deck.gl** for floor visualization:
  - GPU-accelerated polygons, paths, and heatmaps.
  - Supports real-time data updates via `setProps`.
  - Can overlay on a 2D floor plan image or render a true 3D model.

**Integration Pattern:**
- Use a shared data store (e.g., Redux, Zustand, or a simple event emitter) to feed both libraries.
- Synchronize time ranges and selections between ECharts and Deck.gl for cross-filtering.
- Use `requestAnimationFrame` or `setInterval` to batch incoming data and push updates at a controlled rate (e.g., 10–30 fps).

### Alternative: **D3.js + Three.js**

- For teams with strong D3 and WebGL expertise, this offers maximum flexibility.
- D3 handles line charts and DOM-based interactions; Three.js handles 3D floor plans.
- Higher development cost but complete control over every visual aspect.

### Lightweight Alternative: **uPlot + ECharts (for floor only)**

- If floor visualization is simple (e.g., static image with overlays), use uPlot for lines and ECharts for the floor.
- Minimal bundle size and maximum line-chart performance.

---

## 6. Performance Optimization Strategies

Regardless of the chosen technology, the following strategies are critical for high-streamed data:

1. **Data Batching** – Accumulate incoming data points and flush at a fixed interval (e.g., every 100ms) to avoid excessive re-renders.
2. **Downsampling** – Use algorithms like LTTB (Largest-Triangle-Three-Buckets) to reduce point count while preserving visual shape.
3. **Canvas/WebGL Rendering** – Avoid SVG for large datasets; use Canvas (ECharts, uPlot) or WebGL (Deck.gl, Three.js).
4. **Incremental Updates** – Prefer libraries that support appending data (e.g., `appendData` in ECharts, `update` in Lightweight Charts) over full re-renders.
5. **Worker Threads** – Offload data processing (e.g., downsampling, aggregation) to Web Workers to keep the UI thread responsive.
6. **Memory Management** – Implement ring buffers or sliding windows to discard old data points and prevent memory growth.

---

## 7. Conclusion

The ideal replacement for Helio UI depends on the specific balance between **line chart performance**, **floor visualization complexity**, and **development resources**:

- **For most production scenarios:** **ECharts + Deck.gl** offers the best combination of performance, ease of use, and feature completeness.
- **For maximum performance with minimal dependencies:** **uPlot** (lines) + **ECharts** (floor overlays) is a lean, fast solution.
- **For teams with deep WebGL expertise:** **D3.js + Three.js** provides ultimate flexibility and control.

All recommended stacks support periodic data updates and can handle high-streamed data with proper optimization techniques. The final choice should be validated with a proof-of-concept using representative data volumes and update frequencies.