<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg?v=f5730bac">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg?v=5b14bcb0">
    <img src="./assets/readme/hero-light.svg?v=5b14bcb0" width="100%" alt="TTT I M Platform: Dual-runtime portfolio monorepo with leased WebGL, KTX2 compression, and static guards">
  </picture>
</p>

<p><a href="#overview">§ 01 Overview</a> · <a href="#method">§ 02 Method</a> · <a href="#results">§ 03 Results</a> · <a href="#reproduce">§ 04 Reproduce</a> · <a href="#appendix">§ 05 Appendix</a></p>

<p><b>Abstract.</b> Interactive 3D web portfolios routinely couple WebGL scenes, scroll animations, and long-form publishing inside one runtime, inflating initial payloads and risking GPU context loss across chapters. Standard bundlers cannot stop animation libraries from leaking into content routes or prevent uncompressed PBR textures from exceeding browser memory budgets. This monorepo isolates a Vite 8 React Three Fiber landing runtime from a Next.js 16 App Router content surface over shared token and repository contracts, backed by atomic WebGL context leases, a BasisU KTX2 asset pipeline, and static architecture guards. Live local verification passes 248 of 248 unit tests and all 11 static guards, keeping the eager Hero entry at 46.2 KB gzip (7.0% of 658.7 KB total JS) while compressing 3D room VRAM from 218.7 MiB RGBA8 to 54.7 MiB (4.0x).</p>

<a id="overview"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-01-dark.svg?v=ba82a758">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-01-light.svg?v=d0f99f6a">
    <img src="./assets/readme/sec-01-light.svg?v=d0f99f6a" width="100%" alt="Section 01 Overview and Teaser academic divider plate">
  </picture>
</p>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/fig1-survey-dark.png?v=cc39d12b">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/fig1-survey-light.png?v=1eefd37a">
    <img src="./assets/readme/fig1-survey-light.png?v=1eefd37a" width="100%" alt="Two-panel scientific survey plotting log-log KTX2 texture compression across 226 PBR maps and live Landing asset and bundle budgets">
  </picture>
</p>
<p><sub>Fig. 1 &nbsp;<b>PBR compression &amp; live budgets</b>. Log-log KTX2 savings across 226 maps and dist ceilings. Source: plot_empirical_survey.py</sub></p>

The repository organizes Tim Cai's portfolio as an npm-workspace monorepo with two deployed surfaces. **Landing** (`apps/landing`, Vite 8 + React 19 + R3F + GSAP + Lenis) owns the 8-chapter visual runtime, while **Studio** (`apps/studio`, Next.js 16 App Router) serves blog, work, graph, dashboard, RSS, sitemap, and OG routes with zero WebGL or scroll-animation imports.

<a id="method"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-02-dark.svg?v=623c475d">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-02-light.svg?v=9b6b8370">
    <img src="./assets/readme/sec-02-light.svg?v=9b6b8370" width="100%" alt="Section 02 Method and Architecture academic divider plate">
  </picture>
</p>

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/arch-dark.svg?v=2848e8db">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/arch-light.svg?v=90ec570e">
    <img src="./assets/readme/arch-light.svg?v=90ec570e" width="100%" alt="Four-layer monorepo architecture plate from canonical Vercel edge through isolated Landing and Studio runtimes to shared contracts, offline 3D pipelines, and hatched external APIs">
  </picture>
</p>
<p><sub>Fig. 2 &nbsp;<b>Dual-runtime topology</b>. Solid paths mark sync contracts; hatched block marks external APIs. Source: arch.toml</sub></p>

- **Runtime isolation &amp; cross-zone rewrites**: Root `vercel.json` places `/_next/:path*` as the first rewrite to Studio and keeps blog and work routes on the canonical origin. Static platform guards verify zero GSAP, Lenis, Three, or R3F imports inside Studio and enforce a 500-line cap per Studio CSS module.
- **Leased WebGL &amp; deterministic fallback**: A single external store (`stage.ts`) governs booting, intro, live, and transition phases while named leases cap concurrent WebGL contexts at two across high, medium, and low device tiers. HTML-in-Canvas effects keep the semantic DOM visible until the first frame completes and restore DOM on timeout or context loss.
- **Typed content &amp; isolated KTX2 decoding**: All 127 guarded Landing components read data through `@timcai/content` rather than raw data files. The 39.19 MiB room GLB decodes BasisU textures inside a dedicated same-origin worker so the document CSP stays strict.

<a id="results"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-03-dark.svg?v=77dfa417">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-03-light.svg?v=49d8c898">
    <img src="./assets/readme/sec-03-light.svg?v=49d8c898" width="100%" alt="Section 03 Empirical Results academic divider plate">
  </picture>
</p>

Table 1 summarizes recorded Blender-to-KTX2 texture passes from `output/material-optimization/` and `output/web-refinement/`. In the 96-map material pass, KTX2 cuts disk payload by **58.4%** (IndirectRGB -85.7%, Normal -82.1%) and reduces GPU VRAM 4.0x (218.7 to 54.7 MiB); in the 130-map refined pass, high-frequency ORM maps expand by 8.7% under UASTC, leaving the shipped room GLB at 39.19 MiB inside the 90.0 MiB desktop preparation ceiling.

<!-- Generated via: python3 scripts/paper_plot.py table assets/readme/benchmarks_table.json -->
| Method | GLB (MiB) ↓ | Disk % ↑ | RGB % ↑ | ORM % ↑ |
| :--- | ---: | ---: | ---: | ---: |
| Mat-Opt Raw (n=96) | 63.94 | 0.0 | 0.0 | *0.0* |
| Web-Ref Raw (n=130) | 86.54 | 0.0 | 0.0 | *0.0* |
| Web-Ref KTX2 (n=130) | *59.04* | *31.8* | *79.7* | -8.7 |
| **Mat-Opt KTX2 (n=96)** | **26.61** | **58.4** | **85.7** | **34.6** |

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/ablation-chunks-dark.svg?v=943d7c22">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/ablation-chunks-light.svg?v=ce52ed82">
    <img src="./assets/readme/ablation-chunks-light.svg?v=ce52ed82" width="100%" alt="Cleveland dot-and-stem chart of top 10 Landing JS chunks in gzip kilobytes, highlighting the 46.2 KB eager Hero entry">
  </picture>
</p>
<p><sub>Fig. 3 &nbsp;<b>Landing JS bundle split</b>. Amber marks eager Hero entry (46.2 KB gz, 7.0% of 658.7 KB). Source: chunks_bars.json</sub></p>

Live local checks against the built dist confirm **248/248** unit tests (213 Landing, 30 content, 5 Studio) and **11/11** static architecture guards pass, with render-ready images at 14.1/15.0 MiB, desktop prepared assets at 65.9/90.0 MiB, CSS at 105.2/160 KB gzip, room bake light coverage at 94.7%, and 8 pinned Canvas UI files matching SHA-256 digests. Twenty Playwright E2E specs (including LCP, INP, FPS-p95, and degradation suites) are defined in CI and were not re-executed during this static audit.

<a id="reproduce"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-04-dark.svg?v=428103fd">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-04-light.svg?v=9dfca969">
    <img src="./assets/readme/sec-04-light.svg?v=9dfca969" width="100%" alt="Section 04 Reproduction and Quick Start academic divider plate">
  </picture>
</p>

The repository contract requires **Node >=24 <26** and **npm 11.11.0** (pinned for Vercel and CI). Run `npm ci` at the root, then start Landing on port 5173 and Studio on port 5174 or execute the verification suites:

```sh
npm ci
npm run test:unit
npm run test:build
npm run dev:landing
npm run dev:studio
```

Local defaults route Landing (5173) to Studio (5174/blog) via `VITE_STUDIO_URL` and return via `NEXT_PUBLIC_LANDING_URL`. Native HTML-in-Canvas capture requires Chromium's experimental CanvasDrawElement flag; run **npm run dev:canvas** to open an isolated Chrome window on port 5191 while normal dev keeps the full DOM fallback.

<details>
<summary>Extended build, lint, smoke, and Playwright E2E commands</summary>

```sh
npm run build:landing
npm run build:studio
npm run typecheck && npm run lint
npm run test:e2e
npm run test:e2e:gates
npm run test:e2e:canvas-experimental
npm run test:smoke
```

</details>

<a id="appendix"></a>
<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/sec-05-dark.svg?v=a8e93417">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/sec-05-light.svg?v=7e66a496">
    <img src="./assets/readme/sec-05-light.svg?v=7e66a496" width="100%" alt="Section 05 Codebase Map and Citation academic divider plate">
  </picture>
</p>

```text
apps/landing/    Vite 8 R3F SPA
apps/studio/     Next 16 RSC app
packages/content Typed repo + LRU
packages/tokens  Shared CSS tokens
tools/           Blender + Remotion
tests/build/     Static arch guards
docs/            System guides 01-05
```

Documentation: [Docs Index](./docs/README.md) · [01 Architecture](./docs/architecture/01-architecture.md) · [03 Performance & Assets](./docs/architecture/03-performance-and-assets.md) · [05 Tests & Guards](./docs/architecture/05-tests-and-guards.md) · [Personal Archive Tools](./tools/personal_space/README.md) · [Builder Graph Roadmap](./docs/roadmap/builder-graph/README.md).

<details>
<summary>BibTeX Citation</summary>

```bibtex
@software{cai2026tttim,
  author = {Cai, Tim},
  title  = {TTT I M Platform},
  year   = {2026},
  note   = {Timcai06/TTT-I-M}
}
```

</details>
