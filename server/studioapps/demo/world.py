"""The sample business as it is today: everyone in it, and a year of what they did.

`build(scenario, now)` reads a scenario's YAML (people, timetable, packs) and simulates the year up
to `now`, plus the bookings already made for the next few weeks:

- members join through the year, buy an intro pack, then the packs they like, and come to the
  classes they like at the times they like, as often as they like;
- each class uses a credit; a late cancel or a no-show uses it too; an early cancel gives it back;
- packs run out of credits or expire; active members buy the next one (a renewal), lapsed ones don't;
- the last few weeks are real sessions on the timetable, with who came; earlier months only count
  credits, so packs and sales look right without thousands of old sessions;
- the journeys (docs/Demo-Design.md §4) are then written in by hand on top: Sarah, Daniel, Grace,
  the workplace deal, a covered class and a full one.

Everything comes from one seeded random generator, so the same `now` gives the same world, and
every date is relative to `now`, so the world always looks current. The app exporters
(`exporters/`) turn this into each app's document.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


# --------------------------------------------------------------------------- the pieces


@dataclass
class Person:
    key: str
    first: str
    last: str
    email: str
    kind: str
    """staff, member, lead or contact (someone at a company)."""
    created: datetime
    phone: str = ""
    company: str = ""
    job_title: str = ""
    source: str = ""
    """How they found the studio: website, walk-in, referral, workplace."""
    tags: set[str] = field(default_factory=set)
    newsletter: bool = False
    injury: str = ""
    habits: list[str] = field(default_factory=list)
    """Slot keys of the classes they usually come to."""
    weekly: float = 0.0
    """Classes a week they aim for."""
    joined: date | None = None
    stopped: date | None = None
    """The day they stopped coming (lapsed members)."""
    login: str = ""
    """'user', 'accountant', 'member' or '' (no login)."""
    notes: list[tuple[datetime, str]] = field(default_factory=list)

    @property
    def name(self) -> str:
        return f"{self.first} {self.last}"


@dataclass
class Slot:
    key: str
    day: str
    at: time
    class_key: str
    instructor: str
    room: str


@dataclass
class Place:
    key: str
    person: str
    booked_at: datetime
    status: str
    """booked, attended, no_show, late_cancel or cancelled."""
    order: str = ""
    """The pack it used a credit from ("" for unlimited or a refunded place)."""
    cancelled_at: datetime | None = None


@dataclass
class Session:
    key: str
    slot: str
    class_key: str
    starts: datetime
    minutes: int
    instructor: str
    room: str
    capacity: int
    places: list[Place] = field(default_factory=list)
    waitlist: list[tuple[str, datetime]] = field(default_factory=list)
    cover_for: str = ""
    """The usual instructor, when someone else is covering."""
    note: str = ""
    workplace: str = ""
    """The company, for a session at a workplace (not on the public timetable)."""

    def taken(self) -> int:
        return sum(1 for p in self.places if p.status in ("booked", "attended", "no_show", "late_cancel"))


@dataclass
class Order:
    key: str
    person: str
    pack: str
    paid_at: datetime
    expires_at: datetime
    amount: float
    credits: int
    """0 for unlimited."""
    used: int = 0
    renewal: bool = False

    def left(self) -> int:
        return max(0, self.credits - self.used) if self.credits else 0

    def usable(self, at: datetime) -> bool:
        return at < self.expires_at and (self.credits == 0 or self.used < self.credits)


@dataclass
class World:
    scenario: dict[str, Any]
    now: datetime
    tz: ZoneInfo
    people: dict[str, Person] = field(default_factory=dict)
    slots: dict[str, Slot] = field(default_factory=dict)
    sessions: list[Session] = field(default_factory=list)
    orders: list[Order] = field(default_factory=list)
    companies: list[str] = field(default_factory=list)
    marks: dict[str, Any] = field(default_factory=dict)
    """Things the journeys set up that exporters need (Sarah's booking, the full class…)."""

    @property
    def business(self) -> dict[str, Any]:
        return dict(self.scenario["business"])

    @property
    def today(self) -> date:
        return self.now.astimezone(self.tz).date()

    def local(self, day: date, at: time) -> datetime:
        return datetime.combine(day, at, tzinfo=self.tz)

    def ago(self, days: int, at: str = "10:00") -> datetime:
        """A moment `days` before today (negative: after) at a local time."""
        return self.local(self.today - timedelta(days=days), time.fromisoformat(at))

    def orders_of(self, person: str) -> list[Order]:
        return [o for o in self.orders if o.person == person]

    def current_order(self, person: str) -> Order | None:
        """The pack in use now: the newest that hasn't expired."""
        live = [o for o in self.orders_of(person) if o.expires_at > self.now]
        return max(live, key=lambda o: o.paid_at) if live else None

    def active(self, person: str) -> bool:
        return self.current_order(person) is not None

    def classes(self) -> dict[str, dict[str, Any]]:
        return {c["key"]: c for c in self.scenario["timetable"]["classes"]}

    def packs(self) -> dict[str, dict[str, Any]]:
        return {p["key"]: p for p in self.scenario["packs"]["packs"]}

    def rooms(self) -> dict[str, dict[str, Any]]:
        return {r["key"]: r for r in self.scenario["business"]["rooms"]}

    def staff(self) -> list[Person]:
        return [p for p in self.people.values() if p.kind == "staff"]

    def instructors(self) -> list[Person]:
        keys = {s["key"] for s in self.scenario["people"]["staff"] if s.get("instructor")}
        return [p for p in self.people.values() if p.key in keys]


# --------------------------------------------------------------------------- building


def build(scenario: dict[str, Any], now: datetime) -> World:
    business = scenario["business"]
    world = World(scenario=scenario, now=now, tz=ZoneInfo(business["time_zone"]))
    rng = random.Random(f"{business['seed']}")
    _staff(world)
    _slots(world)
    _crowd(world, rng)
    _simulate(world, rng)
    _journeys(world, rng)
    return world


def _staff(world: World) -> None:
    start = world.ago(900)
    for s in world.scenario["people"]["staff"]:
        world.people[s["key"]] = Person(
            key=s["key"], first=s["first"], last=s["last"], email=s["email"], kind="staff", created=start,
            login=(s.get("role") or "user") if s.get("login") else "", tags={"staff"},
            job_title="Instructor" if s.get("instructor") else "Bookkeeper",
        )  # fmt: skip


def _slots(world: World) -> None:
    for entry in world.scenario["timetable"]["timetable"]:
        cls = world.classes()[entry["class"]]
        key = f"{entry['day']}-{entry['at'].replace(':', '')}-{entry['class']}"
        world.slots[key] = Slot(
            key=key, day=entry["day"], at=time.fromisoformat(entry["at"]), class_key=entry["class"],
            instructor=entry["by"], room=cls["room"],
        )  # fmt: skip


def _crowd(world: World, rng: random.Random) -> None:
    crowd = world.scenario["people"]["crowd"]
    taken = {p.email for p in world.people.values()}
    named = {n["email"] for n in world.scenario["people"]["named"]}
    mobiles = list(crowd["mobiles"])

    def make(kind: str, index: int) -> Person:
        while True:
            first, last = rng.choice(crowd["first_names"]), rng.choice(crowd["last_names"])
            email = f"{first}.{last}".lower().replace("'", "") + f"@{rng.choice(crowd['email_domains'])}"
            if email not in taken and email not in named:
                taken.add(email)
                break
        person = Person(
            key=f"{kind}-{index:03d}", first=first, last=last, email=email, kind=kind,
            created=world.ago(rng.randint(10, 360), f"{rng.randint(7, 20):02d}:{rng.choice(('05', '20', '35', '50'))}"),
            phone=mobiles[index % len(mobiles)] if rng.random() < 0.7 else "",
            source=rng.choices(("website", "walk-in", "referral", "instagram"), (5, 2, 2, 1))[0],
            newsletter=rng.random() < 0.8,
            injury=rng.choice(crowd["injuries"]),
        )  # fmt: skip
        return person

    popularity = world.scenario["timetable"]["popularity"]
    slot_keys = list(world.slots)
    weights = [popularity.get(world.slots[k].at.strftime("%H:%M"), 0.5) ** 2 for k in slot_keys]
    lapsed_share = crowd["lapsed_share"]
    for i in range(crowd["members"]):
        person = make("member", i)
        person.tags.add("member")
        person.joined = (person.created + timedelta(days=rng.randint(0, 6))).date()
        if person.joined >= world.today - timedelta(days=3):
            person.joined = world.today - timedelta(days=rng.randint(4, 20))
        if rng.random() < lapsed_share:
            span = max(30, (world.today - person.joined).days - 10)
            person.stopped = person.joined + timedelta(days=rng.randint(21, span))
            if person.stopped > world.today - timedelta(days=45):
                person.stopped = world.today - timedelta(days=rng.randint(45, 150))
            if person.stopped <= person.joined:
                person.stopped = person.joined + timedelta(days=21)
        chosen: list[str] = []
        for _ in range(rng.choice((1, 2, 2, 3))):
            pick = rng.choices(slot_keys, weights)[0]
            if pick not in chosen:
                chosen.append(pick)
        person.habits = chosen
        person.weekly = min(len(chosen) * 1.0, rng.choice((1.0, 1.3, 1.6, 2.0, 2.5, 3.0)))
        world.people[person.key] = person
    for i in range(crowd["leads"]):
        person = make("lead", i)
        person.tags.add("enquiry" if rng.random() < 0.4 else "newsletter")
        person.newsletter = person.newsletter or "newsletter" in person.tags
        world.people[person.key] = person
    for i, company in enumerate(crowd["company_names"][: crowd["companies"]]):
        person = make("contact", i)
        person.company, person.source = company, "workplace"
        person.job_title = rng.choice(("Office Manager", "People & Culture", "Practice Manager", "Director"))
        person.tags.add("corporate")
        world.people[person.key] = person
        world.companies.append(company)


def _buy(world: World, rng: random.Random, person: Person, at: datetime, pack: str | None = None) -> Order:
    packs = world.packs()
    had = world.orders_of(person.key)
    if pack is None:
        if not had:
            pack = "intro"
        else:
            mix = world.scenario["packs"]["mix"]
            liked = sorted({o.pack for o in had if o.pack != "intro"})  # sorted: sets aren't in a fixed order
            pack = liked[0] if liked and rng.random() < 0.75 else rng.choices(list(mix), list(mix.values()))[0]
    info = packs[pack]
    order = Order(
        key=f"order-{len(world.orders) + 1:04d}", person=person.key, pack=pack, paid_at=at,
        expires_at=at + timedelta(days=info["days"]), amount=float(info["price"]), credits=int(info["classes"]),
        renewal=bool(had),
    )  # fmt: skip
    world.orders.append(order)
    return order


def _credit(world: World, rng: random.Random, person: Person, at: datetime, can_buy: bool) -> Order | None:
    """A pack to take a credit from at `at`: the one in use, or a new one if they'd buy it."""
    live = [o for o in world.orders_of(person.key) if o.usable(at)]
    if live:
        return min(live, key=lambda o: o.expires_at)
    if not can_buy:
        return None
    bought_at = at - timedelta(hours=rng.randint(2, 60))
    return _buy(world, rng, person, max(bought_at, world.local(person.joined or world.today, time(8))))


def _session_for(world: World, slot: Slot, day: date) -> Session:
    cls = world.classes()[slot.class_key]
    room = world.rooms()[slot.room]
    return Session(
        key=f"s-{day.isoformat()}-{slot.key}", slot=slot.key, class_key=slot.class_key,
        starts=world.local(day, slot.at), minutes=int(cls["minutes"]), instructor=slot.instructor,
        room=slot.room, capacity=int(room["capacity"]),
    )  # fmt: skip


def _simulate(world: World, rng: random.Random) -> None:
    timetable = world.scenario["timetable"]
    window = world.today - timedelta(weeks=timetable["history_weeks"])
    ahead = world.today + timedelta(weeks=timetable["ahead_weeks"])
    first = min((p.joined for p in world.people.values() if p.joined), default=window)
    by_day: dict[str, list[Slot]] = {d: [] for d in DAYS}
    for slot in world.slots.values():
        by_day[slot.day].append(slot)
    members = [p for p in world.people.values() if p.kind == "member"]
    counter = 0
    day = first
    while day < ahead:
        weekday = DAYS[day.weekday()]
        for slot in sorted(by_day[weekday], key=lambda s: s.at):
            session = _session_for(world, slot, day) if day >= window else None
            for person in members:
                if slot.key not in person.habits or person.joined is None or day < person.joined:
                    continue
                if person.stopped is not None and day >= person.stopped:
                    continue
                chance = person.weekly / max(1, len(person.habits))
                starts = world.local(day, slot.at)
                future = starts > world.now
                if future:
                    chance *= max(0.15, 1 - (day - world.today).days / 28)
                if rng.random() >= min(0.95, chance):
                    continue
                order = _credit(world, rng, person, starts - timedelta(days=1), can_buy=True)
                if order is None:
                    continue
                if session is None:  # before the window: only the credit
                    order.used += 1 if order.credits else 0
                    continue
                counter += 1
                booked_at = starts - timedelta(hours=rng.randint(3, 96))
                if session.taken() >= session.capacity:
                    if future:
                        session.waitlist.append((person.key, booked_at))
                    continue
                roll = rng.random()
                status = "booked" if future else "attended"
                if not future and roll < 0.03:
                    status = "no_show"
                elif roll < 0.08:
                    status = "late_cancel" if not future else "booked"
                elif roll < 0.14:
                    status = "cancelled"
                place = Place(key=f"p-{counter:05d}", person=person.key, booked_at=booked_at, status=status)
                if status == "cancelled":
                    place.cancelled_at = booked_at + timedelta(hours=rng.randint(1, 24))
                elif status == "late_cancel":
                    place.cancelled_at = starts - timedelta(hours=rng.randint(1, 10))
                if status != "cancelled" and order.credits:
                    order.used += 1
                    place.order = order.key
                session.places.append(place)
            if session is not None:
                world.sessions.append(session)
        day += timedelta(days=1)


# --------------------------------------------------------------------------- the journeys


def _find(
    world: World, near: date, *, class_key: str | None = None, instructor: str | None = None,
    at: str | None = None, after: bool = True, without: str | None = None,
) -> Session:  # fmt: skip
    """The first session on or after (or before) `near` matching what's given; `without`: one that
    person isn't already in."""
    candidates = [
        s for s in world.sessions
        if (class_key is None or s.class_key == class_key)
        and (without is None or all(p.person != without for p in s.places))
        and (instructor is None or s.instructor == instructor)
        and (at is None or s.starts.strftime("%H:%M") == at)
        and not s.workplace
    ]  # fmt: skip
    if after:
        later = sorted((s for s in candidates if s.starts.date() >= near), key=lambda s: s.starts)
        if later:
            return later[0]
    earlier = sorted((s for s in candidates if s.starts.date() <= near), key=lambda s: s.starts, reverse=True)
    if not earlier:
        raise LookupError(f"No session like that near {near}")
    return earlier[0]


def _named(world: World, key: str, created: datetime) -> Person:
    entry = next(n for n in world.scenario["people"]["named"] if n["key"] == key)
    person = Person(
        key=key, first=entry["first"], last=entry["last"], email=entry["email"],
        kind="contact" if entry.get("company") else "member", created=created,
        company=entry.get("company", ""), job_title=entry.get("role", ""), login=entry.get("login", "") or "",
        source="website", newsletter=not entry.get("company"),
    )  # fmt: skip
    world.people[key] = person
    return person


def _attend(world: World, session: Session, person: Person, order: Order | None, status: str = "attended") -> Place:
    place = Place(
        key=f"p-{person.key}-{session.key}", person=person.key, booked_at=session.starts - timedelta(days=2),
        status=status, order=order.key if order and order.credits else "",
    )  # fmt: skip
    if status == "late_cancel":
        place.cancelled_at = session.starts - timedelta(hours=3)
    if order is not None and order.credits and status != "cancelled":
        order.used += 1
    # A full class makes room: the newest place someone from the crowd took goes (its credit back).
    if session.taken() >= session.capacity:
        bumped = next(
            (p for p in reversed(session.places)
             if p.status != "cancelled" and world.people[p.person].kind == "member" and p.person.startswith("member-")),
            None,
        )  # fmt: skip
        if bumped is not None:
            session.places.remove(bumped)
            gave = next((o for o in world.orders if o.key == bumped.order), None)
            if gave is not None:
                gave.used -= 1
    session.places.append(place)
    return place


def _journeys(world: World, rng: random.Random) -> None:
    today = world.today

    # J1 Sarah: website → regular member, the member login.
    sarah = _named(world, "sarah", world.ago(75, "20:14"))
    sarah.tags |= {"member", "intro"}
    sarah.injury = "Lower back — go gently"
    sarah.joined = (world.ago(74)).date()
    intro = _buy(world, rng, sarah, world.ago(74, "08:42"), "intro")
    for offset, cls, who in ((73, "gentle", "priya"), (66, "vinyasa", "tom"), (57, "yin", "mei")):
        _attend(
            world,
            _find(world, today - timedelta(days=offset), class_key=cls, instructor=who, without="sarah"),
            sarah,
            intro,
        )
    ten = _buy(world, rng, sarah, world.ago(55, "07:15"), "ten")
    for n, offset in enumerate((52, 45, 38, 31, 24, 17, 10, 4)):
        status = "late_cancel" if n == 5 else "attended"
        _attend(
            world,
            _find(world, today - timedelta(days=offset), class_key="vinyasa", without="sarah"),
            sarah,
            ten,
            status,
        )
    tomorrow = _find(
        world, today + timedelta(days=1), class_key="vinyasa", instructor="alex", at="06:00", without="sarah"
    )
    world.marks["sarah_next"] = _attend(world, tomorrow, sarah, ten, "booked").key
    world.marks["sarah_session"] = tomorrow.key
    sarah.notes.append(
        (world.ago(75, "20:30"), "Asked about classes for a bad lower back. Suggested Gentle Hatha first.")
    )

    # J2 Daniel: lapsed, then renewed.
    daniel = _named(world, "daniel", world.ago(160))
    daniel.tags |= {"member"}
    daniel.joined = world.ago(150).date()
    old = _buy(world, rng, daniel, world.ago(150, "12:05"), "ten")
    old.renewal = True
    old.expires_at = world.ago(30, "12:05")
    old.used = 8
    fresh = _buy(world, rng, daniel, world.ago(10, "18:40"), "twenty")
    for offset in (9, 7, 2):
        _attend(
            world,
            _find(world, today - timedelta(days=offset), class_key="power", after=False, without="daniel"),
            daniel,
            fresh,
        )
    daniel.notes.append((world.ago(28), "Pack ran out; started the 'We miss you' follow-up."))

    # J3 Grace: still lapsed.
    grace = _named(world, "grace", world.ago(200))
    grace.tags |= {"member", "lapsed"}
    grace.joined = world.ago(190).date()
    lapsed = _buy(world, rng, grace, world.ago(132, "09:10"), "ten")
    lapsed.renewal = True
    lapsed.expires_at = world.ago(12, "09:10")
    lapsed.used = 7

    # Liam and Nadia: regulars, one on the waiting list for the full class.
    for key in ("liam", "nadia"):
        person = _named(world, key, world.ago(rng.randint(90, 200)))
        person.tags.add("member")
        person.joined = person.created.date()
        _buy(world, rng, person, world.ago(rng.randint(15, 40)), "ten")

    # J4 Coastline Engineering: workplace yoga, weekly on site with Tom.
    megan = _named(world, "coastline", world.ago(40, "11:02"))
    megan.tags.add("corporate")
    megan.source = "website"
    world.marks["workplace_company"] = megan.company
    start = today - timedelta(days=21)
    while start.weekday() != 3:  # Thursdays (Tom teaches at 12:15 on Wednesdays)
        start += timedelta(days=1)
    for week in range(8):
        day = start + timedelta(weeks=week)
        world.sessions.append(
            Session(
                key=f"s-{day.isoformat()}-workplace", slot="", class_key="workplace",
                starts=world.local(day, time(12, 30)), minutes=45, instructor="tom", room="",
                capacity=15, workplace=megan.company,
                note="On site at Coastline Engineering, 14 Marine Tce. Bring 12 mats.",
            )
        )  # fmt: skip

    # J5 Cover: Mei is away next Wednesday; Hannah takes her Yin.
    covered = _find(world, today + timedelta(days=7), class_key="yin", instructor="mei")
    covered.cover_for, covered.instructor = "mei", "hannah"
    covered.note = "Mei is away. Hannah is covering."
    world.marks["covered"] = covered.key

    # J6 A full class with a waiting list: next Thursday's 6:00 pm Power.
    full = _find(world, today + timedelta(days=2), class_key="power", at="18:00")
    regulars = [p for p in world.people.values() if p.kind == "member" and world.active(p.key) and p.key != "sarah"]
    rng.shuffle(regulars)
    for person in regulars:
        if full.taken() >= full.capacity:
            break
        if all(pl.person != person.key for pl in full.places):
            _attend(world, full, person, _credit(world, rng, person, full.starts, can_buy=False), "booked")
    full.waitlist = [(k, full.starts - timedelta(hours=h)) for k, h in (("liam", 30), ("nadia", 20))]
    others = [p.key for p in regulars if all(pl.person != p.key for pl in full.places)][:1]
    full.waitlist += [(k, full.starts - timedelta(hours=8)) for k in others]
    world.marks["full"] = full.key
    # An hour ago someone cancelled in time, so the place is offered to the first in line (Liam)
    # until a deadline: the class still shows as full.
    gone = next((p for p in reversed(full.places) if p.status == "booked" and p.order and p.person != "sarah"), None)
    if gone is not None:
        gone.status, gone.cancelled_at = "cancelled", world.now - timedelta(hours=1)
        order = next(o for o in world.orders if o.key == gone.order)
        order.used = max(0, order.used - 1)
        world.marks["offered"] = full.waitlist[0][0]
