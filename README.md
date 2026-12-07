# Pengyu Zhang · Academic homepage

A static academic website adapted from [Minimal Light](https://github.com/yaoyao-liu/minimal-light) (CC0 1.0). No build tools, external fonts, icon CDNs, tracking scripts, or runtime dependencies.

## Edit and preview

- `index.html`: biography, highlights, selected papers and service.
- `data/publications.json`: structured publication metadata (keep generated HTML in sync).
- `publications/index.html`: complete CV publication selection and topic filter.
- `research/index.html`: research themes, code and dataset resources.
- `cv/index.html`: public academic CV; Print / Save PDF produces a printable CV including papers.
- `assets/site.css`: custom responsive and print styles layered over Minimal Light.
- `assets/portrait.webp`: portrait carried over from the previous homepage.

Run `python3 -m http.server 8000` in this folder and open http://localhost:8000.

## Deploy

The repository is served by GitHub Pages from `main` at the repository root. `.nojekyll` keeps deployment buildless. No Sites or Vercel service is needed.

The default canonical URL is https://zhang-pengyu.github.io/. Before switching to a custom domain, configure its DNS, add a CNAME file, and update canonical/OG URLs, sitemap.xml and robots.txt. The former pengyuzhang.me site is hosted separately; replacing this repository alone does not migrate its DNS.

## Content sources and editorial decisions

Academic record: the user-provided CV, updated November 25, 2026; existing homepage at https://pengyuzhang.me/; linked official paper and code pages. Journal issue years follow the CV. The ADRNet author list includes Xiaoyun Yang, as listed in the latest CV. VTUAV page numbers use 8886–8895 from the CV rather than the old download page's stale citation. Historical recruiting announcements were omitted because current availability was not verified. Personal demographics and phone/WeChat details from the private CV are excluded from the public academic version. Scholar counts are omitted to avoid presenting a dated snapshot as live data.

All former repository files are replaced in the new tree; Git commit history is retained. The unrelated hosted thermal-image-super-resolution PDF is intentionally removed as requested.

## Attribution

The original `assets/minimal-light.css` is retained from the Minimal Light HTML template. The page shell follows its profile/sidebar and research content arrangement with custom navigation, typography and publication components. Original license in LICENSE.
