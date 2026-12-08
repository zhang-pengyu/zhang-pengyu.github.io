# Local review workflow

The owner explicitly approved publication on 2026-12-07. Publish the reviewed version to https://zhang-pengyu.github.io/ . Future edits still require local review and publication authorization.

The owner requires local preview and explicit approval of both design and content before publication. Keep online content offline until that approval. Do not push to main, deploy or change DNS as part of routine content updates.

Edit data/*.json for content. Run python3 scripts/build.py to generate static HTML, or python3 scripts/preview.py for local-only preview with rebuilding after refresh. These commands never publish.

Each News entry must cover one paper, one activity, or one other individual milestone. Split different papers and activities into separate entries with their own month and year.

Preserve the section order: photo left / biography right, News, Publications, Awards, Academic Activity, Resources. Publication filters follow research topics with results grouped by year. Resources contain VTUAV, EvSign and the tracking survey.

News shows all entries from the current month plus the previous 11 months. If fewer than five qualify, supplement with the next newest entries to show five (or all available if fewer exist). Earlier news contains only the remaining entries, with no overlap; hide it when empty. Preserve automatic date-based filtering on each visit.

Do not add Selected work labels or personal-selection styling to publications.

Publication venue lines display only journal/conference names, abbreviations and years; do not render volume, issue or page numbers.

Center publication figures vertically against the text block. Figures open an accessible enlargement dialog. For more than three authors, display the first three plus et al.; preserve the complete list in data and the author-line tooltip.

Place research focus and collaboration invitation in a full-width row below photo/biography, aligned with the photo’s left edge. Center the profile links across the page. On desktop, center the portrait vertically beside the biography.
