# Demo plan (29s video already rendered: demo.mp4, cover.png)

Rendered locally with PIL + ffmpeg from real CLI output (make_demo.py).
Scenes: 1) title, 2) messy `add` with PST->WIB conversion + dedupe,
3) ranked digest buckets, 4) approval gates, 5) quiet heartbeat + tests.

Publish steps:
1. Upload demo.mp4 (DEV editor video embed / YouTube unlisted) and paste the
   embed into DEV-POST.md "## Demo" section, replacing the HTML comment.
2. dev.to/new -> title + body from DEV-POST.md, tags: openclawchallenge, ai,
   productivity, python. Cover image: demo/cover.png.
3. Preview: check tag #openclawchallenge present, repo link works, video plays.
4. Publish before 23 Dec 2026 23:59 PST (24 Dec ~14:59 WIB). One entry only.
5. Optional: share on X tagging @openclaw (user posts himself, <=100 chars).
