# Studio design

Use the fire-heart and LVTD wordmark, white space, dark ink, and thin rules.
Geist is served locally for interface text and collection headings. Keep the background white
regardless of system theme. Preserve visible keyboard focus and the skip link.

Keep Products, Services, and Blog visible in the navigation. Mark the current
collection. Each project row opens a studio profile with links to the work and
its source. Keep client credits visible.

The homepage pairs a short introduction with an orange geometric line drawing.
Use soft peach, lavender, and mint backgrounds for the three illustrated links.
Keep drawings decorative and lightweight. Use short hover transitions and
honor reduced motion. Below them, list a few examples of finished work as plain rows
with the type of work, a link, and one sentence. Layout and color tokens live in assets/css/app.css.
Keep collection links legible as compact rows on phones.

## Media kit

The master logo is `static/images/brand/lvtd.svg`. Keep the fire heart in
the group named `fire-heart` and the lettering in ink (`#191a1d`). Run
`uv run scripts/media_kit.py` to rebuild the alternate logo, icons, cards,
headers and ZIP after changing the master, geometric prints, or kit README.
The script uses the local Geist font and isolated build dependencies. Commit
the exports alongside their source. Preview them at `/media-kit/`.
