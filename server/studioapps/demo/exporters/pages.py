"""Pages' document (docs/formats/pages.md): the studio's website and six months of visits.

The site is a Pages template document (studiosite/1) on the Studio Ink look of Pages' Service
business starter, in the studio's sage: Home, Timetable, Pricing, Instructors, Workplace yoga,
About, Contact and a blog of eight posts. Its forms are Forms' own (embedded by their address), and
its prices link to Members' pack pages. Visitor addresses come from the documentation ranges only.
"""

from __future__ import annotations

import random
from datetime import date, time, timedelta
from typing import Any

import yaml

from .. import scenario
from ..config import Settings
from ..world import World
from . import iso, pack_slug

DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
DAY_NAMES = dict(zip(DAYS, ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], strict=True))
ICONS = {"vinyasa": "wind", "power": "flame", "hatha": "sun", "gentle": "leaf", "yin": "moon",
         "restorative": "heart", "pregnancy": "baby"}  # fmt: skip
STARTER = "org.studioapps.templates.service-business"
NETWORKS = ("192.0.2.", "198.51.100.", "203.0.113.")  # documentation ranges (RFC 5737): no real address
PLACES = [("AU", "Australia", "Western Australia", "Perth")] * 14 + [
    ("AU", "Australia", "Western Australia", "Fremantle"),
    ("AU", "Australia", "Western Australia", "Joondalup"),
    ("AU", "Australia", "New South Wales", "Sydney"),
    ("AU", "Australia", "Victoria", "Melbourne"),
    ("SG", "Singapore", "", "Singapore"),
    ("GB", "United Kingdom", "England", "London"),
]
BROWSERS = [("Safari", "iOS", "mobile")] * 5 + [("Chrome", "Android", "mobile")] * 3 + [
    ("Chrome", "Windows", "desktop"), ("Chrome", "macOS", "desktop"), ("Safari", "macOS", "desktop"),
    ("Edge", "Windows", "desktop"), ("Safari", "iPadOS", "tablet"),
]  # fmt: skip
REFERRERS = ["", "", "", "www.google.com", "www.google.com", "www.google.com.au", "l.instagram.com", "m.facebook.com"]
THEME: dict[str, Any] = {
    "colors": {
        "light": {"bg": "#FBFCFA", "text": "#1D261E", "accent": "#4F6B52", "accent-2": "#6F8F72",
                  "muted": "#56625A", "surface": "#F1F5EF", "border": "#D9E1D6"},
        "dark": {},
    },
    "darkMode": "auto",
    "fonts": {"heading": "Manrope", "body": "Inter"},
    "radius": "12px", "buttons": "rounded", "maxWidth": "1120px", "spacing": "comfortable",
    "style": {"headings": "heavy", "tracking": "tighter", "labels": "second", "cards": "outlined",
              "images": "soft", "icons": "tinted", "feature": "dark", "motion": "rise"},
    "fontFiles": [
        {"family": family, "file": f"assets/fonts/{name}.woff2", "weight": weight, "style": style, "subset": subset}
        for family, name, weight, style, subset in (
            ("Manrope", "manrope-latin-wght-normal", "200 800", "normal", "latin"),
            ("Manrope", "manrope-latin-ext-wght-normal", "200 800", "normal", "latin-ext"),
            ("Inter", "inter-latin-wght-normal", "100 900", "normal", "latin"),
            ("Inter", "inter-latin-ext-wght-normal", "100 900", "normal", "latin-ext"),
            ("Inter", "inter-latin-wght-italic", "100 900", "italic", "latin"),
            ("Inter", "inter-latin-ext-wght-italic", "100 900", "italic", "latin-ext"),
        )
    ],
}  # fmt: skip
"""The Studio Ink look, in sage. The font files come with the starter (`assets_from`)."""


def _clock(at: str) -> str:
    hour, minute = (int(x) for x in at.split(":"))
    return f"{hour % 12 or 12}:{minute:02d}{'am' if hour < 12 else 'pm'}"


def _nav() -> dict[str, Any]:
    return {"component": "core/nav", "values": {"sticky": True}}


def _footer(w: World) -> dict[str, Any]:
    b = w.business
    a = b["address"]
    return {
        "component": "core/footer", "variant": "columns",
        "values": {
            "text": f"{b['name']}, {a['line1']}, {a['city']} {a['region']} {a['postcode']}. {b['phone']}.",
            "links": [{"label": label, "link": link} for label, link in (
                ("Timetable", "/timetable"), ("Pricing", "/pricing"), ("Blog", "/blog"), ("Contact", "/contact"))],
            "social": [{"icon": "brand-instagram", "label": "Instagram", "link": "https://instagram.com/"},
                       {"icon": "brand-facebook", "label": "Facebook", "link": "https://facebook.com/"}],
        },
    }  # fmt: skip


def _form(heading: str, intro: str, slug: str, title: str, height: int = 640) -> dict[str, Any]:
    return {
        "component": "studio/form",
        "values": {"heading": heading, "intro": intro, "form": {"slug": slug, "title": title}, "width": "narrow",
                   "height": height},
    }  # fmt: skip


def _page(
    pid: str, slug: str, title: str, description: str, sections: list[dict[str, Any]], w: World
) -> dict[str, Any]:
    return {"id": pid, "slug": slug, "title": title, "seo": {"description": description},
            "sections": [_nav(), *sections, _footer(w)]}  # fmt: skip


def _template(w: World, posts: list[dict[str, Any]], quotes: list[str]) -> dict[str, Any]:
    b = w.business
    classes = w.classes()
    staff = {s["key"]: s for s in w.scenario["people"]["staff"]}
    timetable = sorted(w.scenario["timetable"]["timetable"], key=lambda t: (DAYS.index(t["day"]), t["at"]))
    packs = list(w.packs().values())
    teaches: dict[str, list[str]] = {}
    for t in timetable:
        teaches.setdefault(t["by"], []).append(
            f"{DAY_NAMES[t['day']][:3]} {_clock(t['at'])} {classes[t['class']]['name']}"
        )

    home = _page("home", "/", "Home", f"Yoga classes in central Perth, every day of the week. {b['name']}.", [
        {"component": "core/hero", "variant": "wide", "values": {
            "eyebrow": "Yoga in central Perth, every day",
            "heading": "Breathe, move, rest.",
            "text": "Twenty-five classes a week by the river, from strong early-morning flows to slow, quiet "
                    "evenings. New to yoga? You're very welcome.",
            "buttons": [{"label": "See the timetable", "link": "/timetable", "style": "primary"},
                        {"label": "Intro pack: 3 classes for $39", "link": "/pricing", "style": "secondary"}],
            "note": "Mats and props provided. Free parking after 5pm."}},
        {"component": "core/cards-grid", "variant": "details", "values": {
            "eyebrow": "Classes", "heading": "Seven ways to practise",
            "intro": "Every class is 60 minutes (Yin is 75) and capped, so there's always room to move.",
            "cards": [{"icon": ICONS.get(k, "sparkles"), "title": c["name"], "text": f"{c['about']} {c['level']}.",
                       "link": "/timetable"} for k, c in classes.items()]}},
        {"component": "core/stats", "values": {
            "heading": "The studio in numbers",
            "stats": [{"value": "25", "label": "classes a week"},
                      {"value": str(sum(1 for s in staff.values() if s.get("instructor"))), "label": "instructors"},
                      {"value": "2", "label": "studios, 20 and 10 mats"},
                      {"value": "2019", "label": "teaching since"}]}},
        {"component": "core/testimonials", "values": {
            "eyebrow": "From our students", "heading": "What people say after class",
            "quotes": [{"quote": q, "name": "A student", "role": "after-class feedback"} for q in quotes]}},
        {"component": "core/post-list", "values": {
            "heading": "From the blog", "posts": "blog", "perPage": 3, "pager": "No page links", "columns": "3",
            "readMore": "Read more", "moreLabel": "All posts", "moreLink": "/blog"}},
        _form("The newsletter", "About once a month: the pose of the month, workshops and studio news.",
              "newsletter", "The Swan River Yoga newsletter", 360),
        {"component": "core/cta", "values": {
            "heading": "Your first three classes: $39",
            "text": "The Intro pack gives you three weeks to find the classes you like.",
            "buttons": [{"label": "Get the Intro pack", "link": f"/members/my/p/{pack_slug('intro')}",
                         "style": "primary"}]}},
    ], w)  # fmt: skip

    days: dict[str, list[str]] = {d: [] for d in DAYS}
    for t in timetable:
        c = classes[t["class"]]
        who = staff[t["by"]]["first"]
        days[t["day"]].append(f"- **{_clock(t['at'])}** {c['name']} with {who} · {c['minutes']} min · {c['level']}")
    timetable_page = _page("timetable", "/timetable", "Timetable", "Our weekly class timetable.", [
        {"component": "core/page-header", "values": {
            "eyebrow": "Timetable", "heading": "Classes every day",
            "text": "Book a place up to four weeks ahead. Cancel up to two hours before and the class goes "
                "back on your pack."}},
        {"component": "core/tabs", "values": {
            "heading": "",
            "items": [{"title": DAY_NAMES[d], "body": "\n".join(days[d])} for d in DAYS]}},
        {"component": "core/faq", "variant": "centred", "values": {"heading": "Before you book", "items": [
            {"question": "Do I need to book?", "answer": "Yes, please: classes are capped at 20 (10 in the "
                "small studio)."},
            {"question": "What if a class is full?", "answer": "Join the waiting list. If someone cancels, "
                "you'll get their place and an email."},
            {"question": "What if my instructor is away?", "answer": "Hannah or another instructor covers, "
                "and the timetable says so."},
        ]}},
    ], w)  # fmt: skip

    pricing = _page("pricing", "/pricing", "Pricing", "Class packs: buy once, book any class.", [
        {"component": "core/page-header", "values": {
            "eyebrow": "Pricing", "heading": "Class packs",
            "text": "Buy a pack, then book any class on the timetable. Every pack opens Yoga Basics and the "
                "Pose Library."}},
        {"component": "core/plan-cards", "values": {
            "heading": "", "intro": "",
            "plans": [{
                "name": p["name"], "price": f"${p['price']}",
                "period": "unlimited classes" if not p["classes"] else f"{p['classes']} classes",
                "summary": p["about"],
                "points": [{"text": f"Use within {p['days']} days"},
                           {"text": "Any class on the timetable"},
                           {"text": "Yoga Basics and the Pose Library"}]
                          + ([{"text": "Once per person"}] if p.get("once") else []),
                "button": "Buy", "link": f"/members/my/p/{pack_slug(p['key'])}",
                "featured": p["key"] == "ten",
            } for p in packs],
            "note": "Prices include GST. Packs can't be shared or refunded once a class is booked."}},
        {"component": "core/faq", "variant": "centred", "values": {"heading": "Questions", "items": [
            {"question": "Can I pause my pack?", "answer": "For illness or travel, yes: email us and we'll extend it."},
            {"question": "What are Yoga Basics and the Pose Library?",
             "answer": "Two guides for members: the basics of breathing, alignment and props, and every pose "
                 "we teach. They open with any pack."},
        ]}},
    ], w)  # fmt: skip

    instructors = _page("instructors", "/instructors", "Instructors", "The people who teach at the studio.", [
        {"component": "core/page-header", "values": {
            "eyebrow": "Instructors", "heading": "Who'll be teaching you",
            "text": "Eight instructors, each with their own style. Most teach a few times a week; some just once."}},
        {"component": "core/team", "variant": "list", "values": {
            "eyebrow": "", "heading": "", "intro": "",
            "people": [{"name": f"{s['first']} {s['last']}", "role": ", ".join(s.get("styles", [])),
                        "text": s["bio"] + ("\n\nTeaches: " + "; ".join(teaches[k]) if teaches.get(k)
                                            else "\n\nCovers classes across the week."),
                        "link": "/timetable"}
                       for k, s in staff.items() if s.get("instructor")]}},
    ], w)  # fmt: skip

    workplace = _page("workplace-yoga", "/workplace-yoga", "Workplace yoga", "Yoga at your workplace, at lunchtime.", [
        {"component": "core/page-header", "values": {
            "eyebrow": "Workplace yoga", "heading": "We'll come to you",
            "text": "An hour of yoga in your meeting room at lunchtime, weekly or fortnightly, for up to "
                "fifteen people."}},
        {"component": "core/feature-list", "variant": "ticks", "values": {
            "heading": "How it works", "items": [
                {"icon": "check", "title": "We bring the mats", "text": "And the instructor. You bring a room "
                    "with space to lie down."},
                {"icon": "check", "title": "Thursdays at 12:30", "text": "Tom teaches our workplace sessions; "
                    "other times on request."},
                {"icon": "check", "title": "Every level", "text": "Gentle enough for first-timers, in work "
                    "clothes if need be."},
                {"icon": "check", "title": "One invoice", "text": "Monthly, to the company, with GST."}]}},
        {"component": "core/testimonials", "values": {
            "eyebrow": "", "heading": "", "quotes": [{
                "quote": "The team look forward to Thursdays now. It's the best hour of the week.",
                "name": "Megan Price", "role": "Coastline Engineering"}]}},
        _form("Ask about workplace yoga", "Tell us about your team and we'll reply within a working day.",
              "workplace-yoga", "Workplace yoga"),
    ], w)  # fmt: skip

    about = _page("about", "/about", "About", f"About {b['name']}.", [
        {"component": "core/page-header", "variant": "split", "values": {
            "eyebrow": "About", "heading": "A small studio by the river",
            "text": "Swan River Yoga opened in 2019 with one room and six classes a week. Now it's two rooms, "
                "eight instructors and twenty-five classes."}},
        {"component": "core/text", "values": {"heading": "What we believe", "width": "narrow", "body":
            "Yoga is for everyone: every body, every age and every level of fitness. Our classes are small "
            "enough for the instructor to know your name, and our timetable runs from 6am flows to Sunday-"
            "evening Yin.\n\nWe keep things simple: buy a pack, book a class, come as you are."}},
        {"component": "core/cta", "values": {
            "heading": "Meet the instructors", "text": "Find out who teaches what, and when.",
            "buttons": [{"label": "Our instructors", "link": "/instructors", "style": "primary"}]}},
    ], w)  # fmt: skip

    a = b["address"]
    contact = _page("contact", "/contact", "Contact", f"Find and contact {b['name']}.", [
        {"component": "core/page-header", "values": {
            "eyebrow": "Contact", "heading": "Come and see us",
            "text": f"{a['line1']}, {a['city']} {a['region']} {a['postcode']} · {b['phone']} · {b['email']}"}},
        _form("New to the studio?", "Tell us a little about yourself before your first class.", "new-student",
              "New student"),
        {"component": "core/contact-form", "values": {
            "heading": "Or send us a message", "intro": "We reply within a day, usually sooner.",
            "showName": True, "showPhone": True, "showSubject": False, "button": "Send",
            "thanks": "Thanks! We'll be in touch soon.", "privacy": "We only use your details to reply."}},
    ], w)  # fmt: skip

    blog = _page("blog", "/blog", "Blog", "Articles for beginners, practice ideas and studio news.", [
        {"component": "core/page-header", "values": {
            "eyebrow": "Blog", "heading": "Notes from the studio",
            "text": "Articles for beginners, ideas for your practice, and studio news."}},
        {"component": "core/post-list", "values": {
            "heading": "", "posts": "blog", "perPage": 6, "pager": "Numbered", "columns": "3",
            "readMore": "Read more", "moreLabel": "", "moreLink": ""}},
    ], w)  # fmt: skip
    item = _page("blog-item", "/blog/item-template", "Blog: each post", "", [
        {"component": "core/article", "values": {"showCover": False, "showTags": True, "backLabel": "All posts"}},
    ], w)  # fmt: skip
    item["template"] = True

    return {
        "format": "studiosite/1",
        "id": "example.swan-river-yoga.site",
        "name": b["name"],
        "version": "1.0.0",
        "author": {"name": b["name"]},
        "license": "MIT",
        "description": "The sample yoga studio's website (StudioHub's Demo module).",
        "theme": THEME,
        "globals": {
            "siteName": b["name"], "description": "Yoga classes in central Perth, every day.",
            "copyright": b["legal_name"],
            "nav": [{"label": label, "page": page} for label, page in (
                ("Timetable", "timetable"), ("Pricing", "pricing"), ("Instructors", "instructors"),
                ("Workplace yoga", "workplace-yoga"), ("Blog", "blog"), ("About", "about"))]
            + [{"label": "Contact", "page": "contact", "style": "button"}],
        },
        "pages": [home, timetable_page, pricing, instructors, workplace, about, contact, blog, item],
        "collections": [{
            "id": "blog", "name": "Blog", "preset": "blog", "path": "/blog", "sort": "-date", "feed": True,
            "indexPage": "blog", "itemPage": "blog-item",
            "fields": [{"key": "title", "type": "text", "label": "Title"},
                       {"key": "summary", "type": "text", "label": "Summary", "multiline": True},
                       {"key": "cover", "type": "image", "label": "Cover image"},
                       {"key": "coverAlt", "type": "text", "label": "Cover description"},
                       {"key": "category", "type": "text", "label": "Category"},
                       {"key": "tags", "type": "tags", "label": "Tags"},
                       {"key": "body", "type": "markdown", "label": "Article"}],
            "items": posts,
        }],
    }  # fmt: skip


def export(w: World, settings: Settings) -> dict[str, Any]:
    rng = random.Random(f"{w.business['seed']}-pages")
    source = yaml.safe_load(scenario.text(settings.scenario, "content/blog.yaml"))["posts"]
    staff = {s["key"]: s for s in w.scenario["people"]["staff"]}
    posts = []
    for p in sorted(source, key=lambda p: p["days"], reverse=True):
        when = w.ago(p["days"], "07:00")
        posts.append({
            "slug": p["slug"], "status": "published", "published_at": iso(when),
            "values": {"title": p["title"], "summary": p["summary"], "category": p["category"], "tags": p["tags"],
                       "body": p["body"] + f"\n\n*{staff[p['by']]['first']} {staff[p['by']]['last']}*"},
        })  # fmt: skip
    quotes = ["Best class of my week.", "Really clear cues, I finally got my headstand prep.", "So calming after work."]
    template = _template(w, posts, quotes)

    # Six months of visits: about 90 views a day, busier on Mondays and Sundays, growing slowly, with
    # a bump for each new post.
    paths = {"/": 30, "/timetable": 24, "/pricing": 12, "/instructors": 6, "/workplace-yoga": 3, "/about": 4,
             "/contact": 6, "/blog": 5}  # fmt: skip
    titles = {p["slug"]: p["title"] for p in template["pages"]}
    titles.update({f"/blog/{p['slug']}": p["values"]["title"] for p in posts})
    released = {f"/blog/{p['slug']}": (w.today - timedelta(days=d["days"])) for p, d in
                zip(posts, sorted(source, key=lambda p: p["days"], reverse=True), strict=True)}  # fmt: skip
    days: list[dict[str, Any]] = []
    for back in range(182, -1, -1):
        day: date = w.today - timedelta(days=back)
        scale = (0.7 + 0.3 * (182 - back) / 182) * (1.2 if day.weekday() in (0, 6) else 1.0)
        counts: dict[str, int] = {}
        for path, base in paths.items():
            n = max(0, round(base * scale * rng.uniform(0.6, 1.4)))
            if n:
                counts[path] = n
        for path, out in released.items():
            age = (day - out).days
            if age >= 0:
                n = round((25 if age < 3 else 6 if age < 14 else 1.5) * rng.uniform(0.5, 1.5))
                if n:
                    counts[path] = n
        views = sum(counts.values())
        days.append({"day": day.isoformat(), "views": views, "visitors": max(1, round(views * rng.uniform(0.45, 0.6))),
                     "pages": dict(sorted(counts.items()))})  # fmt: skip

    # The last 30 days in detail: who came, from where, and what they read.
    visitors: list[dict[str, Any]] = []
    for n in range(1, 161):
        visitors.append(
            {"key": f"v{n:03d}", **dict(zip(("browser", "os", "device"), rng.choice(BROWSERS), strict=True))}
        )
    visits: list[dict[str, Any]] = []
    weights = list(paths.values())
    for back in range(29, -1, -1):
        day = w.today - timedelta(days=back)
        for _ in range(rng.randint(6, 14)):
            who = rng.choice(visitors)
            start = w.local(day, time(rng.randint(6, 21), rng.randint(0, 59), rng.randint(0, 59)))
            if start > w.now:
                continue
            first = rng.choices(list(paths), weights)[0]
            if rng.random() < 0.15:
                first = rng.choice(list(released))
            route = [first, *rng.sample([p for p in paths if p != first], rng.choice((0, 1, 1, 2, 3)))]
            at = start
            seen: list[dict[str, Any]] = []
            for path in route:
                seconds = rng.randint(8, 150)
                seen.append({"path": path, "title": titles.get(path, ""), "at": iso(at), "seconds": seconds})
                at += timedelta(seconds=seconds + rng.randint(1, 6))
            country_code, country, region, city = rng.choice(PLACES)
            visits.append({
                "visitor": who["key"], "started_at": iso(start), "ip": rng.choice(NETWORKS) + str(rng.randint(1, 254)),
                "country_code": country_code, "country": country, "region": region, "city": city,
                "browser": who["browser"], "os": who["os"], "device": who["device"],
                "referrer": rng.choice(REFERRERS), "views": seen,
            })  # fmt: skip
    visits.sort(key=lambda v: v["started_at"])
    site = {
        "assets_from": STARTER,
        "template": template,
        "publish": True,
        "members": [{"person": "priya", "role": "manager"}],
    }
    logins = [{"key": p.key, "name": p.name, "email": p.email} for p in w.staff() if p.login]
    return {"records": {"staff": logins, "site": site,
                        "visits": {"days": days, "visits": visits}}}  # fmt: skip
