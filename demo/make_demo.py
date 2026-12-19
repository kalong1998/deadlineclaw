"""Render demo.mp4 + cover.png locally (PIL frames -> ffmpeg). No AI video gen.
Scenes show real CLI output captured from the engine."""
import subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
W, H = 1280, 720
BG, FG, ACC, DIM, WARN = (13,17,23), (230,237,243), (255,122,89), (139,148,158), (255,196,0)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SCENES = [
 ("DeadlineClaw", "An OpenClaw deadline concierge.\nMessy deadlines in. One calm digest out.", 3.5),
 ("1. Tell your agent, messily", '$ deadlineclaw add \\\n  "Submit OpenClaw DEV post | 2026-12-23 23:59 PST | value 5" \\\n  "Pay electricity bill tomorrow | value 4"\n\nPST deadline converted for me: 24 Dec 14:59 WIB.\nDuplicates merged automatically.', 5),
 ("2. One ranked digest a day", "TODAY\n  Pay electricity bill - due 20 Dec 09:00 WIB\nTHIS WEEK\n  Publish weekly summary - due 21 Dec 09:00 WIB\nLATER\n  Submit OpenClaw DEV post - due 24 Dec 14:59 WIB", 5),
 ("3. Approval gates", "Needs your yes first:\n  Pay electricity bill: paid - confirm price\n  Publish weekly summary: irreversible - confirm\n\nThe agent prepares. It never pays or\npublishes on its own.", 5),
 ("4. Quiet by default", "Heartbeat: silent unless overdue,\ndue within 24h, or gated.\nReminders planned at T-72h / T-24h / T-3h.\n\nNo API keys. Stdlib only. 8/8 tests pass.", 5),
]

def frame(title, body):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=ACC)
    d.text((70, 60), title, font=ImageFont.truetype(SANS, 52), fill=FG)
    y = 170
    for line in body.split("\n"):
        color = WARN if "yes first" in line or "confirm" in line else FG
        d.text((70, y), line, font=ImageFont.truetype(MONO, 30), fill=color)
        y += 46
    d.text((70, H-60), "github.com/kalong1998/deadlineclaw  #openclawchallenge",
           font=ImageFont.truetype(MONO, 24), fill=DIM)
    return img

frames = []
for i, (t, b, dur) in enumerate(SCENES):
    p = HERE / f"scene{i}.png"; frame(t, b).save(p); frames.append((p, dur))
frame(SCENES[0][0], SCENES[0][1]).save(HERE / "cover.png")

concat = HERE / "concat.txt"
concat.write_text("".join(f"file '{p.name}'\nduration {d}\n" for p, d in frames)
                  + f"file '{frames[-1][0].name}'\n")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
                "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-r", "30",
                str(HERE / "demo.mp4")], check=True, capture_output=True)
print("demo.mp4 + cover.png rendered")
