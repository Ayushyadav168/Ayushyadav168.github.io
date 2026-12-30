"""Add or remove a LinkedIn post on the portfolio, from the "LinkedIn post" issue form."""
import datetime, html, json, os, re, sys, unicodedata
from urllib.parse import unquote

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA, PAGE, SHOW = os.path.join(ROOT, "posts.json"), os.path.join(ROOT, "index.html"), 6
START, END = "<!-- posts:start -->", "<!-- posts:end -->"
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))


def fields(body):
    out = {}
    names = "Post link|Post text|Title|Summary|What to do"  # so a "### " inside a post is left alone
    for part in re.split(rf"(?m)^### (?=(?:{names})$)", body.replace("\r\n", "\n"))[1:]:
        name, _, value = part.partition("\n")
        value = value.strip()
        out.setdefault(name.strip(), "" if value == "_No response_" else value)
    return out


def post_ref(link):
    m = re.search(r"(activity|share|ugcPost)[-:](\d{19})(?!\d)", unquote(link))
    if not m or "linkedin.com/" not in link:
        sys.exit("Yeh LinkedIn post ka link nahi lag raha. LinkedIn par post ke teen dots dabao, 'Copy link to post' chuno aur wahi link paste karo.")
    return m[1], m[2]


def cut(text, limit):
    if len(text) <= limit:
        return text
    head = text[:limit]
    stop = max(head.rfind(". "), head.rfind("? "), head.rfind("! "))
    return head[: stop + 1] if stop > limit * 0.45 else head.rsplit(" ", 1)[0].rstrip(",;:") + "…"


def clean(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"https?://\S+|(?<!\w)#\w+", "", text)
    text = "".join(c for c in text if unicodedata.category(c) not in ("So", "Cs", "Co", "Cn") and c not in "\ufe0f\u200d")
    return [re.sub(r"\s+", " ", l).strip(" •-") for l in text.split("\n") if re.search(r"\w", l)]


def render(posts):
    rows = []
    for p in sorted(posts, key=lambda p: int(p["id"]), reverse=True)[:SHOW]:
        d = datetime.datetime.fromtimestamp((int(p["id"]) >> 22) / 1000, IST)
        e = lambda s: html.escape(s, quote=False)
        rows.append(f'<li><a href="https://www.linkedin.com/feed/update/urn:li:{p["type"]}:{p["id"]}/" target="_blank" rel="noopener">'
                    f'<time>{d.day} {d:%b %Y}</time><span class="pt">{e(p["title"])}</span><span class="pd">{e(p["summary"])}</span></a></li>')
    page = open(PAGE, encoding="utf-8").read()
    a, b = page.index(START) + len(START), page.index(END)
    page = page[:a] + "".join(rows) + page[b:]
    open(PAGE, "w", encoding="utf-8").write(page)


def main():
    posts = json.load(open(DATA, encoding="utf-8"))
    f = fields(json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))["issue"]["body"] or "")
    kind, pid = post_ref(os.environ.get("PUBLISHED_LINK") or f.get("Post link", ""))
    rest = [p for p in posts if p["id"] != pid]
    if f.get("What to do", "").startswith("Remove"):
        if len(rest) == len(posts):
            sys.exit("Yeh post portfolio par hai hi nahi, isliye kuch nahi hataya.")
        posts, msg = rest, "Post portfolio se hata di."
    else:
        lines = clean(f.get("Post text", ""))
        title = " ".join(clean(f.get("Title", "")))
        if not title:
            if not lines:
                sys.exit("Post ka text ya title, dono mein se ek zaroori hai.")
            title = lines.pop(0)
        summary = " ".join(clean(f.get("Summary", ""))) or " ".join(l for l in lines if not re.match(r"(?i)source\b", l))
        posts = rest + [{"id": pid, "type": kind, "title": cut(title, 90).rstrip("."), "summary": cut(summary, 190)}]
        posts.sort(key=lambda p: int(p["id"]), reverse=True)
        place = [p["id"] for p in posts].index(pid)
        msg = f'"{posts[place]["title"]}" portfolio par add ho gayi. 1-2 minute mein dikhegi: https://ayushyadav168.github.io/#writing'
        if place >= SHOW:
            msg = f"Post save ho gayi, par site sirf {SHOW} sabse nayi posts dikhati hai aur yeh usse purani hai."
    json.dump(posts, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    render(posts)
    print(msg)


if __name__ == "__main__":
    main()
