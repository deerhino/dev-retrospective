"""Render development retrospective cards from Git, annotations and optional usage."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BG, FG, MUTED = "#14131B", "#F4F1E7", "#B5AFC4"
TRACK, PURPLE, PINK, LIME = "#302C3D", "#A886FF", "#FF69BD", "#D7FF3D"
CARDS = ("cover", "features", "tokens", "hours", "milestones")


class Card:
    def __init__(self, title, project, span, font_path):
        self.image = Image.new("RGB", (1080, 1440), BG)
        self.draw = ImageDraw.Draw(self.image)
        candidates = (
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        )
        self.font_path = font_path or next((f for f in candidates if Path(f).is_file()), None)
        self.text(52, 52, project, 36, LIME, 560)
        self.text(627, 60, span, 26, MUTED, 402)
        self.box(52, 111, 976, 2, TRACK)
        self.text(48, 158, title, 87, FG, 985)

    def text(self, x, y, value, size, color=FG, width=980):
        value = str(value)
        while True:
            font = (ImageFont.truetype(self.font_path, size) if self.font_path
                    else ImageFont.load_default(size=size))
            if self.draw.textlength(value, font=font) <= width:
                break
            if size <= 14:
                raise ValueError(f"Label too long for the card: {value!r}. Shorten the annotation.")
            size -= 1
        self.draw.text((x, y), value, fill=color, font=font, anchor="lt")

    def box(self, x, y, w, h, color):
        if w >= 1 and h >= 1:
            self.draw.rectangle((x, y, x+w-1, y+h-1), fill=color)

    def footer(self, text):
        self.box(52, 1318, 976, 2, TRACK)
        self.text(52, 1350, text, 26, MUTED)


def chunks(items, size):
    return [items[i:i+size] for i in range(0, len(items), size)] or [[]]


def render(args):
    git = json.loads(args.git.read_text())
    notes = json.loads(args.annotations.read_text())
    project = notes["project"]
    weeks = sorted(git["daily"])
    lookup = {c["hash"]: c for c in git["commits"]}
    stats = json.loads(args.stats.read_text()) if args.stats else {}
    if args.stats and (stats["project"] != project or stats["revision"] != git["revision"]
                       or stats["timezone"] != git["timezone"] or sorted(stats["weekly"]) != weeks):
        raise ValueError("session statistics must match the project, revision, timezone and weeks")
    rows = [stats.get("weekly", {}).get(w, {}) for w in weeks]
    span = f"{min(c['date'] for c in lookup.values())} — {max(c['date'] for c in lookup.values())}"
    args.out.mkdir(parents=True, exist_ok=True)

    def card(title):
        return Card(title, project, span, args.font)

    def save(c, name, n=0):
        path = args.out / (name + (f"-{n+1}" if n else "") + ".png")
        c.image.save(path)
        print(path)

    def values(field):
        return [r.get(field) for r in rows]

    def total(field):
        present = [v for v in values(field) if v is not None]
        return sum(present) if present else None

    def number(value, hours=False):
        if value is None:
            return "No records"
        return f"{value/3600:,.1f} h" if hours else f"{value:,}"

    if "cover" in args.cards:
        c = card("Development in numbers")
        c.text(43, 275, len(weeks), 237, LIME, 285)
        c.text(349, 455, "weeks" if len(weeks) != 1 else "week", 60, LIME, 195)
        c.text(53, 557, "Calendar weeks spanned", 38, FG, 487)
        c.text(53, 617, span, 27, MUTED, 495)

        # Bin only when there are more weeks than can be drawn legibly.
        weekly_counts = [sum(git["daily"][w]) for w in weeks]
        bin_size = (len(weeks) + 23) // 24
        bins = [sum(group) for group in chunks(weekly_counts, bin_size)]
        pitch = 452 / len(bins)
        for index, count in enumerate(bins):
            levels = max(1, round(13 * count / max(bins))) if count else 0
            color = PINK if count == max(bins) else PURPLE
            for level in range(levels):
                c.box(574 + int(index * pitch), 580 - level * 19,
                      min(79, max(2, int(pitch * 0.8))), 15, color)
        caption = "Weekly commits" if bin_size == 1 else f"Commits per {bin_size}-week group"
        c.text(574, 617, caption, 28, MUTED, 452)

        tokens = total("tokens")
        amount, unit = "No records", ""
        if tokens is not None:
            for scale, suffix in [(10**9, "billion"), (10**6, "million"), (10**3, "thousand"), (1, "")]:
                if tokens >= scale or scale == 1:
                    amount = f"{tokens/scale:,.1f}" if suffix else str(tokens)
                    unit = suffix
                    break
        c.box(52, 704, 976, 268, LIME)
        c.text(80, 739, "Recorded tokens", 39, BG)
        c.text(71, 807, amount, 150, BG, 520)
        c.text(607, 872, unit, 57, BG, 370)
        c.box(52, 987, 567, 300, PURPLE)
        c.box(632, 987, 396, 300, PINK)
        c.text(80, 1024, "Estimated active time", 38, BG, 505)
        seconds = total("active_seconds")
        c.text(73, 1111, f"{seconds/3600:,.1f}" if seconds is not None else "No records",
               119, BG, 337 if seconds is not None else 510)
        if seconds is not None:
            c.text(430, 1171, "hours", 38, BG, 159)
        c.text(660, 1024, "Git commits", 38, BG, 340)
        c.text(652, 1111, len(lookup), 119, BG, 350)
        c.text(53, 1334, "Calendar weeks cover the reporting window.", 27, MUTED)
        c.text(53, 1378, "Usage and active time come from project-linked session records.", 26, MUTED)
        save(c, "cover")

    for name, title, field in [("tokens","Weekly token usage","tokens"),
                               ("hours","Weekly active time","active_seconds")]:
        if name not in args.cards:
            continue
        hours = name == "hours"
        series = values(field)
        peak = max((v for v in series if v is not None), default=0)
        sources = sorted({key for row in rows for key in row.get("by_source", {})})
        colors = [PURPLE, PINK, LIME, "#73C7DE"]
        stacked = not hours and 1 < len(sources) <= len(colors)
        for page, group in enumerate(chunks(list(zip(weeks, series)), 13)):
            c = card(title)
            c.text(52, 303, number(total(field), hours), 85, LIME)
            c.text(53, 417, "Recorded total" if not hours else "Estimated total", 32, MUTED)
            if stacked:
                for index, source in enumerate(sources):
                    x = 52 + index * 245
                    c.box(x, 479, 20, 20, colors[index])
                    c.text(x+30, 478, source, 25, FG, 202)
            for j, (w, v) in enumerate(group):
                y = 543+j*56
                c.text(52,y,w,29,FG,166)
                c.box(240,y,518,27,TRACK)
                if stacked and v is not None and peak:
                    left = 240
                    cumulative = 0
                    for index, source in enumerate(sources):
                        cumulative += stats["weekly"][w]["by_source"].get(source, 0)
                        right = 240 + round(518*cumulative/peak)
                        c.box(left,y,right-left,27,colors[index])
                        left = right
                elif v is not None and peak:
                    c.box(240,y,max(1,round(518*v/peak)) if v else 0,27,PINK if v==peak else PURPLE)
                c.text(785,y,number(v,hours),29,MUTED if v is None else FG,239)
            c.footer(f"Adjacent events up to {stats.get('idle_minutes',15)} min count. Overlapping intervals count once."
                     if hours else "Weekly sums use dated, project-linked usage records.")
            save(c,name,page)

    if "features" in args.cards:
        features = notes["features"]
        if not features:
            raise ValueError("supply at least one feature with its commit hashes")
        page = 0
        for group in chunks(list(features), 9):
            counts = defaultdict(int)
            for feature in group:
                for sha in set(features[feature]):
                    counts[feature, lookup[sha]["week"]] += 1
            for period in chunks(weeks, 12):
                c = card("Weekly feature activity")
                c.text(52,310,"Commits touching each feature",45,LIME)
                width = 775//len(group)
                for j, feature in enumerate(group):
                    c.text(248+j*width,440,feature,28,FG,width-8)
                for i,w in enumerate(period):
                    y=503+i*62
                    c.text(52,y+10,w,27,MUTED,170)
                    for j,feature in enumerate(group):
                        n=counts[feature,w]
                        color=TRACK if n==0 else PURPLE if n<4 else PINK if n<7 else LIME
                        x=243+j*width
                        c.box(x,y,width-4,51,color)
                        c.text(x+8,y+8,str(n),30,BG if n else MUTED,width-15)
                c.footer("One commit can touch multiple features. Counts are unique within each cell.")
                save(c,"features",page)
                page+=1

    if "milestones" in args.cards:
        by_week=defaultdict(list)
        for item in notes["milestones"]:
            commit=lookup[item["commit"]]
            by_week[commit["week"]].append((commit["date"],item["label"]))
        lines=[]
        for w in weeks:
            events=sorted(by_week[w]) or [(w,"—")]
            for i,(day,label) in enumerate(events):
                lines.append((day,label,git["daily"][w] if i==0 else None,w))
        for page,group in enumerate(chunks(lines,16)):
            c=card("Feature milestones")
            c.text(52,310,"From commit history",45,LIME)
            c.text(52,441,"Date",27,MUTED)
            c.text(206,441,"Feature or fix",27,MUTED)
            for j, day in enumerate("MTWTFSS"):
                c.text(745+j*34,441,day,22,MUTED,28)
            c.text(989,441,"Σ",24,MUTED)
            for i,(day,label,daily,w) in enumerate(group):
                y=509+i*47
                c.text(52,y,day,24,MUTED,136)
                c.text(206,y,label,32,FG,515)
                if daily is None and i==0:
                    daily=git["daily"][w]
                if daily is not None:
                    for j,n in enumerate(daily):
                        x=742+j*34
                        c.box(x,y,31,29,TRACK if n==0 else PURPLE if n<4 else PINK)
                        if n:
                            c.text(x+4,y+3,n,21,BG,24)
                    c.text(987,y,sum(daily),27,LIME,42)
            c.footer("Daily commit counts run Monday to Sunday. Dates mark implementation commits.")
            save(c,"milestones",page)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("git","annotations","out"):
        p.add_argument("--"+name,required=True,type=Path)
    p.add_argument("--stats",type=Path)
    p.add_argument("--font",help="TrueType/OpenType font with glyphs for your labels")
    p.add_argument("--cards",nargs="+",choices=CARDS,default=CARDS)
    try:
        render(p.parse_args())
    except (ValueError, KeyError) as exc:
        p.error(str(exc))
