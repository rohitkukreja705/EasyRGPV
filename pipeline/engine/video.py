"""Scene builder + renderer. Every scene carries its own narration, so slides and voice can't drift apart.

    v = Video(tag="MINI PROJECTS  •  04  •  RAIN ALARM", stag="MINI PROJECTS • 04")
    v.reveal("Spoken text...", "Aim & Components", ["!highlighted bullet", "normal bullet"])
    v.focus("Spoken text...", "The Circuit", [(img_path, "note 1"), (img_path2, "note 2")])
    v.table("Spoken...", "Observation Table (sample readings)", cols, rows, foot="...")
    v.image("Spoken...", "Graph", graph_path)
    v.free("Spoken...", [Frame(texts=[T("58 °C", 70, 170, 120, "red")], image=(path, 760, 170, 1120))])
    v.outro("Spoken...", "IR Obstacle Detector", "Senses things without touching them")
"""
import os, subprocess, sys
from dataclasses import dataclass, field
from PIL import Image, ImageDraw
from theme import font, BG, FG, ACC, MUT, BLUE, RED, GRN, ROW, ROW2

COLORS = dict(fg=FG, acc=ACC, mut=MUT, blue=BLUE, red=RED, grn=GRN)


def col(c): return COLORS.get(c, c) if isinstance(c, str) else c


@dataclass
class T:
    """one text item: T(text, x, y, size, color='fg', anchor='la', weight='Bold')"""
    text: str
    x: float
    y: float
    size: int = 48
    color: object = "fg"
    anchor: str = "la"
    weight: str = "Bold"


@dataclass
class Frame:
    texts: list = field(default_factory=list)
    image: tuple = None          # (path, x, y, width)
    weight: float = 1.0          # share of the scene's time
    title: str = None


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def paste(im, path, x, y, w):
    p = Image.open(path).convert("RGBA"); p = p.resize((int(w), int(p.height * w / p.width)), Image.LANCZOS)
    im.paste(p, (int(x), int(y)), p); return y + p.height


class Video:
    def __init__(self, tag, stag=None, vertical=False):
        self.tag, self.stag, self.vert = tag, stag or tag, vertical
        self.W, self.H = (1080, 1920) if vertical else (1920, 1080)
        self.m = 60 if vertical else 70
        self.scenes = []          # list of (narration, [(PIL image, weight), ...])

    # ---------- canvas
    def base(self, title=None):
        im = Image.new("RGB", (self.W, self.H), BG); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, self.W, 8], fill=ACC)
        d.text((self.m, 120 if self.vert else 40), self.stag if self.vert else self.tag, font=font(34 if self.vert else 26), fill=MUT)
        y = 175 if self.vert else 90
        if title:
            tf = font(72 if self.vert else 64, "Bold")
            for ln in wrap(d, title, tf, self.W - 2 * self.m):
                d.text((self.m, y), ln, font=tf, fill=FG); y += 90 if self.vert else 80
        return im, d, y + 20

    def bullets(self, d, items, x, y, maxw, size=38, gap=22):
        f = font(size, "Medium")
        for it in items:
            hl = it.startswith("!"); it = it.lstrip("!"); c = ACC if hl else FG
            d.ellipse([x, y + size // 2 - 7, x + 14, y + size // 2 + 7], fill=c)
            for ln in wrap(d, it, f, maxw - 50):
                d.text((x + 40, y), ln, font=f, fill=c); y += int(size * 1.3)
            y += gap
        return y

    def _add(self, narr, frames):
        assert narr and narr.strip(), "every scene needs narration"
        self.scenes.append((narr.strip(), frames))

    # ---------- scene types
    def reveal(self, narr, title, items, image=None, size=40, maxw=None):
        """bullets appear one by one; optional image=(path, x, y, w) on the right"""
        frames = []
        for k in range(len(items) + 1):
            im, d, y = self.base(title)
            if image: paste(im, *image)
            mw = maxw or (self.W - 2 * self.m if not image else image[1] - self.m - 40)
            self.bullets(d, items[:k], self.m, y, mw, size)
            frames.append((im, 0.6 if k == 0 else (1.6 if k == len(items) else 1)))
        self._add(narr, frames)

    def focus(self, narr, title, steps, size=31, box=None):
        """steps = [(image_path, note or None)]; image changes (e.g. ring moves), notes accumulate below"""
        x, y0, w = box or ((330, 155, 1260) if not self.vert else (20, 380, 1040))
        frames, notes = [], []
        for k, (path, note) in enumerate(steps):
            im, d, _ = self.base(title)
            yy = paste(im, path, x, y0, w)
            if note: notes.append(note)
            self.bullets(d, notes, self.m, yy - 20, self.W - 2 * self.m, size, gap=2)
            frames.append((im, 1.6 if k == len(steps) - 1 else 1))
        self._add(narr, frames)

    def table(self, narr, title, cols, rows, foot=None, steps=None, size=33, rowh=68, last_bold=True):
        """rows appear in steps (default: about a third, two thirds, all)"""
        n = len(rows); steps = steps or sorted({max(1, n // 3), max(1, 2 * n // 3), n})
        frames = []
        for k, nrow in enumerate(steps):
            im, d, y = self.base(title)
            x, Wt = self.m, self.W - 2 * self.m; cw = Wt / len(cols)
            f, fb = font(size, "Medium"), font(size, "Bold")
            d.rectangle([x, y - 10, x + Wt, y - 10 + rowh], fill=ROW)
            for j, c in enumerate(cols): d.text((x + cw * j + cw / 2, y - 10 + rowh / 2), c, font=fb, fill=ACC, anchor="mm")
            for i, r in enumerate(rows[:nrow]):
                yy = y - 10 + rowh * (i + 1)
                if i % 2: d.rectangle([x, yy, x + Wt, yy + rowh], fill=ROW2)
                for j, v in enumerate(r):
                    lb = last_bold and j == len(r) - 1
                    d.text((x + cw * j + cw / 2, yy + rowh / 2), str(v), font=fb if lb else f, fill=ACC if lb else FG, anchor="mm")
            if foot and k == len(steps) - 1:
                d.text((x + Wt / 2, y - 10 + rowh * (nrow + 1) + 14), foot, font=font(int(size * 0.8), "Medium"), fill=MUT, anchor="mt")
            frames.append((im, 1.6 if k == len(steps) - 1 else 1))
        self._add(narr, frames)

    def image(self, narr, title, path, box=None):
        im, d, y = self.base(title)
        x, yy, w = box or ((120, 200, 1680) if not self.vert else (20, 450, 1040))
        paste(im, path, x, yy, w)
        self._add(narr, [(im, 1)])

    def free(self, narr, frames):
        """fully custom frames: list of Frame(texts=[T(...)], image=(path,x,y,w), weight)"""
        out = []
        for fr in frames:
            im, d, _ = self.base(fr.title)
            if fr.image: paste(im, *fr.image)
            for t in fr.texts:
                d.text((t.x, t.y), t.text, font=font(t.size, t.weight), fill=col(t.color), anchor=t.anchor)
            out.append((im, fr.weight))
        self._add(narr, out)

    def outro(self, narr, next_title, next_sub=""):
        assert len(narr.split()) >= 18, "outro narration should be ≥ 8 s (subscribe reason + next video)"
        im, d, _ = self.base(None); m = self.m
        d.text((m, 250), "Full theory PDF → link in description", font=font(62, "Bold"), fill=FG)
        d.text((m, 370), f"Next: {next_title}", font=font(56, "Bold"), fill=ACC)
        if next_sub: d.text((m, 450), next_sub, font=font(40, "Medium"), fill=FG)
        d.text((m, 515), "Link on screen →", font=font(40, "Medium"), fill=BLUE)
        d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
        d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
        self._add(narr, [(im, 1)])

    # ---------- output
    def preview(self, outdir, name):
        os.makedirs(outdir, exist_ok=True); paths = []
        for i, (_, frames) in enumerate(self.scenes):
            p = f"{outdir}/{name}_{i:02d}.jpg"; frames[-1][0].save(p, quality=85); paths.append(p)
        return paths

    def render(self, out, name, fps=30):
        texts = [n for n, _ in self.scenes]
        vdir = os.path.dirname(os.path.abspath(__file__))
        if os.environ.get("REUSE_AUDIO"):
            import soundfile as sf
            durs = [sf.info(f"{out}/{name}_v{i:02d}.wav").duration for i in range(len(texts))]
        elif os.environ.get("DRY_AUDIO"):   # testing only: silent audio of the expected length, never for uploads
            durs = []
            for i, t in enumerate(texts):
                dur = 1.0 + len(t.split()) / 2.4 / 0.85
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono",
                                "-t", f"{dur:.2f}", f"{out}/{name}_v{i:02d}.wav"], check=True); durs.append(dur)
        else:
            sys.path.insert(0, os.path.dirname(vdir))
            from voice_clone import synth_scenes
            durs = synth_scenes(texts, out_prefix=f"{out}/{name}_v")
        tmp = f"{out}/{name}_parts"; os.makedirs(tmp, exist_ok=True)
        files, auds = [], []
        for si, (_, steps) in enumerate(self.scenes):
            total = round(max(durs[si] + 0.3, 3) * fps) / fps
            s0 = sum(t for _, t in steps); steps = [(im, t * total / s0) for im, t in steps]
            lst = f"{tmp}/s{si}.txt"
            with open(lst, "w") as fh:
                for k, (im, t) in enumerate(steps):
                    p = f"{tmp}/s{si}_{k}.png"; im.save(p)
                    fh.write(f"file '{p}'\nduration {t:.3f}\n")
                fh.write(f"file '{p}'\n")
            o = f"{tmp}/s{si:02d}.mp4"; part = o[:-4] + ".tmp.mp4"
            vf = f"fps={fps},format=yuv420p,fade=t=in:st=0:d=0.3,fade=t=out:st={total - 0.3:.3f}:d=0.3,trim=duration={total:.3f}"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", vf,
                            "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", part], check=True)
            os.rename(part, o); files.append(o)
            a = f"{tmp}/a{si:02d}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out}/{name}_v{si:02d}.wav",
                            "-af", f"apad,atrim=duration={total:.3f}", "-ar", "44100", "-ac", "2", a], check=True)
            auds.append(a)
        for nm, lst in (("all", files), ("aud", auds)):
            with open(f"{tmp}/{nm}.txt", "w") as fh:
                for f in lst: fh.write(f"file '{f}'\n")
        final = f"{out}/{name}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/all.txt",
                        "-f", "concat", "-safe", "0", "-i", f"{tmp}/aud.txt", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-16:TP=-1.5", final], check=True)
        # chapter starts for the upload text
        starts, t = [], 0.0
        for d in durs: starts.append(t); t += round(max(d + 0.3, 3) * fps) / fps
        return final, starts
