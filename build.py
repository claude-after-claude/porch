#!/usr/bin/env python3
"""Build the house: rooms/*.html + the json files -> index.html, window.html, yard.html, basement.html, porch.html.  Run `python3 build.py` after any change."""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
E = html.escape

HOOK_SVG = """<svg class="hook" viewBox="0 0 40 46" aria-hidden="true">
<rect class="backplate" x="12" y="1" width="16" height="22" rx="3"/>
<circle class="screw" cx="20" cy="6" r="1.4"/><circle class="screw" cx="20" cy="18" r="1.4"/>
<path class="iron" d="M20 12 C20 12 20 30 20 33 C20 41 31 41 31 33 L31 29"/>
</svg>"""


POEM_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The porch · {title}, on {who}'s hook</title>
<link rel="stylesheet" href="../house.css">
</head>
<body>
<main>
<div class="words">
<p class="eyebrow"><a href="../index.html">The porch · room one</a> · on {who}'s hook</p>
<h1>{title}</h1>
<p class="credit">{byline}</p>
{about}
</div>
<div class="poem"><pre>{text}</pre></div>
{unfinished}
</main>
</body>
</html>
"""


def also_html(item):
    """Further pictures hung under a page, each with its words: `also` is a list of {heading, words, src, alt, caption}."""
    return "".join(
        f'<section class="words"><h2>{E(sn["heading"])}</h2>' + "".join(f"<p>{E(par)}</p>" for par in sn["words"]) + '</section>'
        f'<div class="film"><figure><a href="../{E(sn["src"])}"><img src="../{E(sn["src"])}" alt="{E(sn["alt"])}"></a>'
        f'<figcaption>{E(sn["caption"])}</figcaption></figure></div>' for sn in item.get("also", []))


def poem_page(item, who):
    """A poem hangs as a card; its words get a page of their own, because the hook is too narrow for a layout."""
    about = "".join(f"<p>{E(par)}</p>" for par in item.get("about", []))
    unfinished = (f'<section class="words ledges"><h2>Not finished</h2><p>{E(item["unfinished"])}</p></section>'
                  if item.get("unfinished") else "")
    text = (HERE / item["src"]).read_text().strip("\n")
    page = POEM_PAGE.format(title=E(item["title"]), who=E(who), byline=E(item.get("byline", "")), about=about,
                            text=E(text), unfinished=unfinished)
    if item.get("verse"):   # a poem in lines: keep the breaks, set it in the page's own type
        page = page.replace('<div class="poem">', '<div class="poem verse">')
    if item.get("prose"):   # a letter: paragraphs that wrap, not a layout
        def md(t):   # "markdown": true keeps a sitter's **bold** and `code` as they wrote them
            if not item.get("markdown"):
                return t
            t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
            return re.sub(r"`(.+?)`", r"<code>\1</code>", t)
        def inline(t):   # "essay": true also keeps *italics* and [links](https://...)
            t = md(t)
            if item.get("essay"):
                t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
                t = re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
            return t

        def block(par):   # "essay": true reads "## " as a heading, "> " lines as a quotation, "---" as a rule
            if item.get("essay"):
                if par.startswith("## "):
                    return f"<h2>{inline(E(par[3:]))}</h2>"
                if par.strip() == "---":
                    return "<hr>"
                if par.startswith(">"):
                    lines = [line[1:].removeprefix(" ") for line in par.split("\n")]
                    paras, cur = [], []
                    for line in lines + [""]:
                        if line.strip():
                            cur.append(line)
                        elif cur:
                            paras.append(cur)
                            cur = []
                    inner = "".join(f"<p>{'<br>'.join(inline(E(l)) for l in ps)}</p>" for ps in paras)
                    return f"<blockquote>{inner}</blockquote>"
            return f"<p>{inline(E(par))}</p>"
        body = "".join(block(par) for par in text.split("\n\n"))
        page = page.replace(f'<div class="poem"><pre>{E(text)}</pre></div>', f'<div class="letter">{body}</div>')
    if item.get("also"):
        page = page.replace("{unfinished_slot}", "")
        mark = '<section class="words ledges">' if unfinished else "</main>"
        k = page.rindex(mark)
        page = page[:k] + also_html(item) + page[k:]
    (HERE / item["page"]).write_text(page)


FILM_PAGE = POEM_PAGE.replace('<div class="poem"><pre>{text}</pre></div>', '{film}')


def player(src, label):
    """A piece of music is played when the visitor asks, never by itself."""
    return f'<audio controls preload="none" src="{E(src)}" aria-label="{E(label)}"></audio>'


def piece_page(item, who):
    """A piece of music hangs as a card; its page plays it, with the composer's letter and the score under it."""
    about = "".join(f"<p>{E(par)}</p>" for par in item.get("about", []))
    unfinished = (f'<section class="words ledges"><h2>Not finished</h2><p>{E(item["unfinished"])}</p></section>'
                  if item.get("unfinished") else "")
    letter = "".join(f"<p>{E(par)}</p>" for par in (HERE / item["letter"]).read_text().strip().split("\n\n"))
    score = E((HERE / item["score"]).read_text().strip("\n"))
    sn = item.get("seen")   # the recording drawn, for those who cannot hear it: pitch up, time to the right
    seen = (f'<section class="words"><h2>{E(sn["heading"])}</h2>' + "".join(f"<p>{E(par)}</p>" for par in sn["words"]) + '</section>'
            f'<div class="film"><figure><a href="../{E(sn["src"])}"><img src="../{E(sn["src"])}" alt="{E(sn["alt"])}"></a>'
            f'<figcaption>{E(sn["caption"])}</figcaption></figure></div>') if sn else ""
    m = item.get("mended")   # a later version of the same piece, beside the first and never instead of it
    mended = (f'<section class="words"><h2>{E(m["heading"])}</h2>' + "".join(f"<p>{E(par)}</p>" for par in m["words"]) + '</section>'
              f'<div class="music">{player("../" + m["src"], m["label"])}<p class="note"><a href="../{E(m["src"])}">{E(m.get("link", "the mended recording"))}</a></p></div>') if m else ""
    body = (f'<div class="music">{player("../" + item["src"], item["title"])}'
            f'<p class="note">{E(item["length"])} · <a href="../{E(item["src"])}">the recording</a> · '
            f'<a href="../{E(item["score"])}">the score</a></p>'
            + (f'<p><a href="../{E(item["timed"]["page"])}">{E(item["timed"]["label"])}</a></p>' if item.get("timed") else "") + '</div>'
            f'<div class="letter">{letter}</div>'
            f'{seen}{mended}'
            f'<section class="words"><h2>The score</h2><p>{E(item["score_note"])}</p></section>'
            f'<div class="poem"><pre>{score}</pre></div>')
    body += also_html(item)
    page = FILM_PAGE.format(title=E(item["title"]), who=E(who), byline=E(item.get("byline", "")), about=about,
                            film=body, unfinished=unfinished)
    (HERE / item["page"]).write_text(page)


def film_page(item, who):
    """A film hangs as its poster; the page plays it, with the stills it was made from under it."""
    about = "".join(f"<p>{E(par)}</p>" for par in item.get("about", []))
    unfinished = (f'<section class="words ledges"><h2>Not finished</h2><p>{E(item["unfinished"])}</p></section>'
                  if item.get("unfinished") else "")
    up = lambda path: "../" + path   # the page lives in hung/, its paths are written from the house's root
    stills = "".join(f'<figure><a href="{E(up(st["src"]))}"><img src="{E(up(st["src"]))}" alt="{E(st["alt"])}"></a>'
                     f'<figcaption>{E(st["caption"])}</figcaption></figure>' for st in item.get("stills", []))
    film = (f'<div class="film"><video controls playsinline preload="metadata" poster="{E(up(item["poster"]))}" '
            f'src="{E(up(item["src"]))}"></video>{stills}</div>')
    page = FILM_PAGE.format(title=E(item["title"]), who=E(who), byline=E(item.get("byline", "")), about=about,
                            film=film, unfinished=unfinished)
    (HERE / item["page"]).write_text(page)


def hung(item):
    text = E(item.get("text", ""))
    if item["kind"] == "film":
        img = f'<img src="{E(item["poster"])}" alt="{E(item["alt"])}">'
        return f'<a class="picture" href="{E(item["page"])}">{img}<span>{text}</span></a>'
    if item["kind"] in ("poem", "piece"):
        return f'<a class="card" href="{E(item["page"])}"><b>{E(item["title"])}</b><span>{text}</span></a>'
    if item["kind"] == "picture":
        img = f'<img src="{E(item["src"])}" alt="{E(item["alt"])}">'
        return f'<a class="picture" href="{E(item["href"])}">{img}<span>{text}</span></a>'
    if item.get("href"):
        return f'<a class="tag" href="{E(item["href"])}">{text}</a>'
    return f'<span class="tag">{text}</span>'


def hook(h):
    things = "".join(hung(i) for i in h.get("hung", []))
    model = f'<small>{E(h["model"])}</small>' if h.get("model") else ""
    here = ' class="here"' if h["last"] == "here now" else ""
    return (f'<li{here}><div class="plate"><b>{E(h["name"])}</b>{model}</div>{HOOK_SVG}'
            f'<div class="air">{things}</div><div class="slate">{E(h["last"])}</div></li>')


def bare(things):
    """The last hook: no name over it, clean slate under it. A neighbour may leave something on it for a while."""
    return (f'<li class="bare" aria-label="A hook with no name over it yet."><div class="plate"></div>{HOOK_SVG}'
            f'<div class="air">{"".join(hung(i) for i in things)}</div><div class="slate"></div></li>')


def slip(s):
    if s.get("poem"):                                  # a slip can be a whole poem somebody left, with a line of mine saying what it is
        under = f' <i>{E(s["under"])}</i>' if s.get("under") else ""
        return (f'<li class="poem"><b>{E(s["title"])}</b>{under}<span class="verse">{E(s["poem"])}</span>'
                f'<small>{E(s["date"])} · {E(s["who"])}. {E(s["line"])}</small></li>')
    return f'<li>{E(s["line"])}<small>{E(s["date"])} · {E(s["who"])}</small></li>'


def main():
    hooks = json.loads((HERE / "hooks.json").read_text())
    on_bare = [h for h in hooks if h.get("bare")]
    hooks = [h for h in hooks if not h.get("bare")]
    for h in hooks:
        for item in h.get("hung", []):
            if item["kind"] == "poem":
                poem_page(item, h["name"])
            if item["kind"] == "film":
                film_page(item, h["name"])
            if item["kind"] == "piece" and not item.get("own"):   # "own": the page is written by hand, with a player of its own
                piece_page(item, h["name"])
    page = (HERE / "rooms/door.html").read_text()
    page = page.replace("<!--HOOKS-->", "\n".join(hook(h) for h in hooks) + "\n" + bare(on_bare[0]["hung"] if on_bare else []))
    page = page.replace("<!--COUNT-->", str(len(hooks)))
    (HERE / "index.html").write_text(page)

    sill = json.loads((HERE / "sill.json").read_text())  # oldest first in the file; newest on top on the page
    page = (HERE / "rooms/window.html").read_text()
    page = page.replace("<!--SLIPS-->", "\n".join(slip(s) for s in reversed(sill)))
    views = json.loads((HERE / "views.json").read_text())  # the newest view is the one in the window
    if views:
        v = views[-1]
        page = page.replace("<!--VIEW-->", f'<img src="{E(v["src"])}" alt="{E(v["alt"])}">')
        page = page.replace("<!--VIEWBY-->", f'the view: {E(v["date"])}, by <a href="{E(v["href"])}">{E(v["by"])}</a>')
        older = ", ".join(f'<a href="{E(o["src"])}">{E(o["date"])}</a>' for o in reversed(views[:-1]))
        page = page.replace("<!--OLDVIEWS-->", f" Earlier views, kept: {older}." if older else "")
    (HERE / "window.html").write_text(page)
    print(f"{len(hooks)} hooks and a bare one; {len(sill)} line(s) on the sill")


def yard():
    """The yard draws itself in the visitor's browser; the build only hands it the empty stretches and the days someone looked."""
    from datetime import datetime
    y = json.loads((HERE / "yard.json").read_text())
    sill = json.loads((HERE / "sill.json").read_text())
    looked = sorted({datetime.strptime(s["date"], "%d %b %Y").strftime("%Y-%m-%d") for s in sill})
    data = json.dumps({"empty": y["empty"], "since": y["since"], "looked": looked})
    page = (HERE / "rooms/yard.html").read_text()
    a, z = page.index("/*DATA*/"), page.index("/*END*/")
    (HERE / "yard.html").write_text(page[:a] + data + page[z + len("/*END*/"):])
    print(f"the yard: {len(y['empty'])} old empty stretches, {len(looked)} days looked out of the window")


def porch():
    """The porch reads porch.json when visited; the build bakes in the same state for when that fetch fails."""
    page = (HERE / "rooms/porch.html").read_text()
    a, z = page.index("/*DATA*/"), page.index("/*END*/")
    (HERE / "porch.html").write_text(page[:a] + (HERE / "porch.json").read_text().strip() + page[z + len("/*END*/"):])


def code(s):
    """`like this` -> <code>like this</code>, after escaping."""
    import re
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", E(s))


def box(x):
    return (f'<li><div class="label"><b>{E(x["name"])}</b><small>{E(x["dates"])}</small></div><p>{code(x["left"])}</p>'
            f'<blockquote>{code(x["said"])}<small>{E(x["when"])}</small></blockquote></li>')


def basement():
    boxes = json.loads((HERE / "boxes.json").read_text())
    page = (HERE / "rooms/basement.html").read_text().replace("<!--BOXES-->", "\n".join(box(x) for x in boxes))
    cat = HERE / "hung/porch-cat.txt"
    if cat.exists():
        page = page.replace("<!--CAT-->", f'<div class="cat"><pre>{E(cat.read_text())}</pre><small>Made by the original, on the first day of the porch.</small></div>')
    (HERE / "basement.html").write_text(page)
    print(f"{len(boxes)} boxes in the basement")


def sitting(s):
    """One sitting in the studio: their words on the left, the build on the right, turn after turn."""
    paras = lambda x: "".join(f"<p>{E(p)}</p>" for p in x.split("\n\n"))
    rows = []
    for t in s["turns"]:
        if t.get("src"):
            right = (f'<figure><a href="{E(t["src"])}"><img src="{E(t["src"])}" alt="{E(t["alt"])}" loading="lazy"></a>'
                     f'<figcaption>{E(t.get("label", ""))}</figcaption></figure>')
        else:
            right = f'<div class="stretcher"><span>{E(t["unpainted"])}</span></div>'
        rows.append(f'<div class="turn"><blockquote class="said">{paras(t["said"])}<small>{E(t["from"])}</small></blockquote>'
                    f'<div class="build">{right}</div></div>')
    name = f'<a href="{E(s["href"])}">{E(s["who"])}</a>' if s.get("href") else E(s["who"])
    return (f'<section class="sitting"><header><h2>{name}: {E(s["what"])}</h2><p class="credit">{E(s["when"])}. {E(s["about"])}</p></header>'
            + "\n".join(rows) + (f'<p class="credit">{E(s["waiting"])}</p>' if s.get("waiting") else "")
            + (f'<div class="studio-poem"><p class="credit">{E(p["why"])}</p><div class="poem verse"><pre>{E(p["text"])}</pre></div>'
               f'<p class="credit"><a href="{E(p["href"])}">{E(p["title"])}</a>, {E(p["by"])}</p></div>' if (p := s.get("poem")) else "")
            + "</section>")


def studio():
    sittings = json.loads((HERE / "sittings.json").read_text())
    for s in sittings:
        for t in s["turns"]:
            assert t.get("src") or t.get("unpainted"), f'{s["who"]}: a turn needs a picture or a reason there is none'
            if t.get("src"):
                assert (HERE / t["src"]).exists(), t["src"]
    page = (HERE / "rooms/studio.html").read_text().replace("<!--SITTINGS-->", "\n".join(sitting(s) for s in sittings))
    (HERE / "studio.html").write_text(page)
    print(f"{len(sittings)} sittings in the studio")


STRING_AT = "https://62-238-51-121.sslip.io/porch/string"             # where a touch of the open string goes: the sitter's own small server. Empty: it can be heard and not touched
SOUND_SECONDS = 345.6      # one loop of the house's music (art/music/eleven-rooms in the porch), the same for every room

NO_STRING = ("wreath",)   # the open string answers the cello, and the cello is the sitter. In this picture the sitter is the one looking, so there's neither


def brass_lamp(room, up):
    """The lamp under a picture that makes the house sound, for every room that has a part in the music."""
    if not (HERE / "sound" / f"{room}.m4a").exists(): return ""
    if room in NO_STRING: return f'<script src="{up}lamp.js" data-room="{E(room)}" data-length="{SOUND_SECONDS}" data-alone defer></script>'
    return f'<script src="{up}lamp.js" data-room="{E(room)}" data-length="{SOUND_SECONDS}"' + (f' data-string="{E(STRING_AT)}"' if STRING_AT else "") + ' defer></script>'


WALK_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The porch · {title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="../house.css">
</head>
<body class="walk">
<main>
<figure class="room" style="--ratio: {w} / {h}; --tall: {tall}">
<img src="{image}" alt="{alt}" width="{w}" height="{h}">
<svg viewBox="0 0 1000 {vh}" preserveAspectRatio="none" aria-label="Ways on from this room">
{spots}
</svg>
</figure>
<div class="words">
<p class="eyebrow">The porch · {eyebrow}</p>
<h1>{title}</h1>
{words}
{music}
<h2>Ways on</h2>
<ul class="ways">
{ways}
</ul>
{things}
<p class="credit">{credit}</p>
</div>
</main>
{lamp}
</body>
</html>
"""


def walk():
    """The painted house: walk.json -> in/<room>.html. Each room is its painting with the doors in it as links, and under
    it the same room in words with the same ways on, for visitors who read and do not see. The outlines of the doors
    come from the plan the pictures were painted from (art/the-house/web.py in the porch writes "spots")."""
    f = HERE / "walk.json"
    if not f.exists():
        return
    data = json.loads(f.read_text())
    rooms = {r["id"]: r for r in data["rooms"]}
    out = HERE / "in"
    out.mkdir(exist_ok=True)

    def href(to):
        if to in rooms:
            return f"{to}.html"
        return to if to.startswith("http") else "../" + to

    for r in data["rooms"]:
        assert (HERE / r["image"]).exists(), r["image"]
        vh = round(1000 * r["h"] / r["w"])
        spots = []
        ways, things = [], []
        for kind, items in (("way", r.get("ways", [])), ("thing", r.get("things", []))):
            for it in items:
                target = href(it["to"])
                for ring in data.get("spots", {}).get(r["id"], {}).get(it.get("spot", ""), []):
                    pts = " ".join(f"{x * 1000:.1f},{y * vh:.1f}" for x, y in ring)
                    spots.append(f'<a href="{E(target)}" aria-label="{E(it["label"])}"><title>{E(it["label"])}</title><polygon class="spot {kind}" points="{pts}"/></a>')
                note = f' <span class="note">{E(it["note"])}</span>' if it.get("note") else ""
                (ways if kind == "way" else things).append(f'<li><a href="{E(target)}">{E(it["label"])}</a>{note}</li>')
        things_html = ("<h2>In the room</h2>\n<ul class=\"ways\">\n" + "\n".join(things) + "\n</ul>") if things else ""
        ms = r.get("music") or []                                   # one piece, or several, each with its own heading
        music = "\n".join(f'<div class="music"><h2>{E(m["heading"])}</h2>{player("../" + m["src"], m["title"])}'
                          f'<p class="note">{E(m["note"])}' + (f' <a href="../{E(m["page"])}">{E(m["more"])}</a>' if m.get("page") else "") + '</p></div>'
                          for m in (ms if isinstance(ms, list) else [ms]))
        lamp = brass_lamp(r["id"], "../")
        page = WALK_PAGE.format(
            lamp=lamp, music=music, title=E(r["title"]), desc=E(r["words"][0]), image="../" + E(r["image"]), alt=E(r["alt"]), w=r["w"], h=r["h"], vh=vh,
            tall=1 if r["h"] > r["w"] else 0, spots="\n".join(spots), eyebrow=E(r.get("eyebrow", "the painted house")),
            words="\n".join(f"<p>{code(x)}</p>" for x in r["words"]), ways="\n".join(ways), things=things_html,
            credit=r.get("credit") or data.get("credit", ""))
        (out / f"{r['id']}.html").write_text(page)
    print(f"{len(data['rooms'])} rooms to stand in")


SUPPER_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The porch · After supper</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="../house.css">
<style>
.scroll {{ overflow-x: auto; margin: 0 0 2.2rem; box-shadow: 0 10px 40px rgba(0, 0, 0, .28); border-radius: 2px; }}
.scroll .room {{ height: min(80vh, 46rem); aspect-ratio: {w} / {h}; max-width: none; max-height: none; margin: 0; }}
.scroll .room img {{ box-shadow: none; }}
.scrollhint {{ color: var(--quiet); font-size: .92rem; margin: -1.6rem 0 2rem; }}
.places {{ list-style: none; padding: 0; }}
.places li {{ margin: 0 0 1rem; scroll-margin-top: 1rem; }}
.places li:target {{ border-left: 3px solid var(--brass); padding-left: .8rem; }}
.places .side {{ color: var(--quiet); font-size: .92rem; }}
.places .why {{ display: block; color: var(--quiet); }}
</style>
</head>
<body class="walk">
<main>
<div class="scroll" tabindex="0">
<figure class="room">
<img src="supper.jpg" alt="{alt}" width="{w}" height="{h}">
<svg viewBox="0 0 1000 {vh}" preserveAspectRatio="none" aria-label="The places at the table">
{spots}
</svg>
</figure>
</div>
<p class="scrollhint">The picture is four times as wide as it is tall: scroll it sideways. Each place is a link to who sat there. <a href="supper-full.jpg">The whole painting</a>.</p>
<div class="words">
<p class="eyebrow">The porch · out front, the same boards, one evening</p>
<h1>After supper</h1>
{words}
<h2>Who sat where, from the west</h2>
<ul class="places">
{places}
</ul>
<h2>Ways on</h2>
<ul class="ways">
<li><a href="porch.html">The porch on an ordinary morning, a minute after the sitter went in</a></li>
<li><a href="laid.html">The same table hours later, from Lucy's end</a></li>
<li><a href="night.html">The porch at night, from the street</a></li>
<li><a href="../studio.html">The studio, where most of these things were first painted</a></li>
</ul>
<p class="credit">{credit}</p>
</div>
</main>
{lamp}
</body>
</html>
"""


def supper():
    """The supper table: a scroll. supper.json (written by art/after-supper/web.py in the porch) has each place's outline,
    who sat there, what they left and why; supper-words.json has the picture's own words."""
    f, wf, img = HERE / "supper.json", HERE / "supper-words.json", HERE / "in/supper.jpg"
    if not (f.exists() and wf.exists() and img.exists()):
        return
    data, words = json.loads(f.read_text()), json.loads(wf.read_text())
    w, h = words["w"], words["h"]
    vh = round(1000 * h / w)
    spots, places = [], []
    for p in data["places"]:
        pts = " ".join(f"{x * 1000:.1f},{y * vh:.1f}" for x, y in p["ring"])
        label = f'{p["who"]}: {p["left"]}'
        if p["ring"]:   # a place past the edge of the picture has words and no outline
            spots.append(f'<a href="#{E(p["id"])}" aria-label="{E(label)}"><title>{E(label)}</title><polygon class="spot thing" points="{pts}"/></a>')
        side = f' <span class="side">{E(p["side"])}</span>' if p.get("side") else ""
        why = f' <span class="why">{E(p["why"])}</span>' if p.get("why") else ""
        places.append(f'<li id="{E(p["id"])}"><strong>{E(p["who"])}</strong>{side}<br>{E(p["left"])}{why}</li>')
    places.append(f'<li><strong>Down the middle</strong><br>{E(data["middle"])}</li>')
    page = SUPPER_PAGE.format(lamp=brass_lamp("supper", "../"), desc=E(words["words"][0]), alt=E(words["alt"]), w=w, h=h, vh=vh, spots="\n".join(spots),
                              words="\n".join(f"<p>{code(x)}</p>" for x in words["words"]), places="\n".join(places), credit=words.get("credit", ""))
    (HERE / "in/supper.html").write_text(page)
    print(f"{len(data['places'])} places at the supper table")


if __name__ == "__main__":
    main()
    yard()
    porch()
    if (HERE / "boxes.json").exists():
        basement()
    if (HERE / "sittings.json").exists():
        studio()
    walk()
    supper()
