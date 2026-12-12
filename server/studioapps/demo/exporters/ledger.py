"""Ledger's document (docs/formats/ledger.md): a year of Swan River Yoga's books.

Pack sales come from the world's orders: one invoice each for the last few weeks (as Members sends
them), and one summary invoice a month before that, so the books are complete without thousands of
documents to build. Then the overheads: rent, the instructors' invoices (contractors, paid by the
class), power, phone, insurance, props for the front desk, card fees and the owner's drawings.
"""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from ..config import Settings
from ..world import World
from . import money

PER_ORDER_DAYS = 56
"""Pack sales this recent get an invoice each; older ones are summed up by month."""
CLASS_RATE = Decimal("65.00")
"""What an instructor invoices per class taught (GST included)."""


def _month_start(day: date) -> date:
    return day.replace(day=1)


def _add_months(day: date, months: int) -> date:
    year, month = divmod(day.month - 1 + months, 12)
    return date(day.year + year, month + 1, 1)


def _end_of_month(day: date) -> date:
    return _add_months(day, 1) - timedelta(days=1)


def export(w: World, settings: Settings) -> dict[str, Any]:
    rng = random.Random(f"{w.business['seed']}-ledger")
    b = w.business
    a = b["address"]
    today = w.today
    start = _add_months(_month_start(today), -12)
    packs = w.packs()

    records: dict[str, Any] = {
        "organisation": {
            "name": b["name"],
            "country": a["country"],
            "tax_registered": True,
            "region": a["region"],
            "address": f"{a['line1']}\n{a['city']} {a['region']} {a['postcode']}",
            "business_number": b["abn"],
            "phone": b["phone"],
            "email": b["email"],
            "payment_details": "BSB 016-002  Account 1234 5678\nPlease use the invoice number as the reference.",
            "payment_terms_days": 7,
        },
        "accounts": [
            {
                "code": "4050",
                "name": "Class pass income",
                "type": "income",
                "description": "Class packs and memberships sold through Members.",
            },
            {
                "code": "4150",
                "name": "Workplace yoga income",
                "type": "income",
                "description": "Sessions at clients' workplaces.",
            },
            {"code": "6900", "name": "Depreciation", "type": "expense"},
            {
                "code": "1550",
                "name": "Accumulated depreciation",
                "type": "asset",
                "description": "Wear on the studio fit-out and equipment so far (a negative asset).",
            },
        ],
        "contacts": [],
        "items": [],
        "invoices": [],
        "quotes": [],
        "bills": [],
        "money": [],
        "journals": [],
        "repeats": [],
    }
    contacts: dict[str, dict[str, Any]] = {}

    def contact(key: str, name: str, kind: str, email: str = "", address: str = "") -> str:
        if key not in contacts:
            contacts[key] = {"key": key, "name": name, "kind": kind, "email": email, "address": address}
            records["contacts"].append(contacts[key])
        return key

    for pack in packs.values():
        records["items"].append(
            {
                "key": f"item-{pack['key']}",
                "code": pack["key"].upper()[:12],
                "name": pack["name"],
                "kind": "service",
                "sale_price": money(pack["price"]),
                "sale_account": "Class pass income",
            }
        )
    retail = {
        "mat": ("Yoga mat", 69, 32),
        "block": ("Cork block", 18, 7),
        "strap": ("Cotton strap", 12, 4),
        "bottle": ("Water bottle", 25, 11),
    }
    for code, (name, sale, cost) in retail.items():
        records["items"].append(
            {
                "key": f"item-{code}",
                "code": code.upper(),
                "name": name,
                "kind": "product",
                "sale_price": money(sale),
                "sale_account": "Sales",
                "purchase_price": money(cost),
                "purchase_account": "Cost of goods sold",
            }
        )

    records["opening"] = {
        "switch_date": start.isoformat(),
        "lines": [
            {"account": "bank", "debit": "18000.00"},
            {"account": "Equipment", "debit": "24000.00"},
            {"account": "GST", "credit": "1320.00"},
            {"account": "Owner's capital", "credit": "40680.00"},
        ],
    }

    # Pack sales.
    online = contact("members-online", "Members online sales", "customer", "")
    recent_from = today - timedelta(days=PER_ORDER_DAYS)
    by_month: dict[date, Counter[str]] = defaultdict(Counter)
    for order in sorted(w.orders, key=lambda o: o.paid_at):
        paid = order.paid_at.astimezone(w.tz).date()
        if paid < start:
            continue
        if paid >= recent_from:
            person = w.people[order.person]
            who = contact(order.person, person.name, "customer", person.email)
            paid_on = paid.isoformat()
            records["invoices"].append(
                {
                    "key": f"inv-{order.key}",
                    "contact": who,
                    "date": paid_on,
                    "due_date": paid_on,
                    "reference": f"Members {order.key}",
                    "lines": [
                        {
                            "item": f"item-{order.pack}",
                            "description": packs[order.pack]["name"],
                            "quantity": "1",
                            "unit_price": money(order.amount),
                        }
                    ],
                    "payments": [{"date": paid_on}],
                }
            )
        else:
            by_month[_month_start(paid)][order.pack] += 1
    for month, counted in sorted(by_month.items()):
        end = min(_end_of_month(month), recent_from - timedelta(days=1))
        records["invoices"].append(
            {
                "key": f"inv-online-{month:%Y-%m}",
                "contact": online,
                "date": end.isoformat(),
                "due_date": end.isoformat(),
                "reference": f"Members sales {month:%B %Y}",
                "lines": [
                    {
                        "item": f"item-{pack}",
                        "description": f"{packs[pack]['name']} x {n}",
                        "quantity": str(n),
                        "unit_price": money(packs[pack]["price"]),
                    }
                    for pack, n in sorted(counted.items())
                ],
                "payments": [{"date": end.isoformat()}],
            }
        )

    # Front-desk sales of props, to members.
    members = [p for p in w.people.values() if p.kind == "member"]
    for n in range(28):
        day = start + timedelta(days=rng.randint(5, (today - start).days - 1))
        person = rng.choice(members)
        code = rng.choices(list(retail), (3, 4, 2, 3))[0]
        name, sale, _cost = retail[code]
        who = contact(person.key, person.name, "customer", person.email)
        records["invoices"].append(
            {
                "key": f"inv-shop-{n + 1}",
                "contact": who,
                "date": day.isoformat(),
                "due_date": day.isoformat(),
                "reference": "Front desk",
                "lines": [{"item": f"item-{code}", "description": name, "quantity": "1", "unit_price": money(sale)}],
                "payments": [{"date": day.isoformat()}],
            }
        )

    # Workplace yoga: quotes, the Coastline deal, one invoice paid and one overdue.
    coastline = w.people["coastline"]
    coast = contact("coastline", coastline.company, "customer", coastline.email, "14 Marine Tce\nFremantle WA 6160")
    records["quotes"].append(
        {
            "key": "quote-coastline",
            "contact": coast,
            "date": (today - timedelta(days=38)).isoformat(),
            "reference": "Workplace yoga, 8 weeks",
            "lines": [
                {
                    "description": "Lunchtime yoga on site, Thursdays 12:30 (8 sessions, up to 15 people)",
                    "quantity": "8",
                    "unit_price": "300.00",
                    "account": "Workplace yoga income",
                }
            ],
            "status": "accepted",
            "invoice": {
                "date": (today - timedelta(days=30)).isoformat(),
                "due_date": (today + timedelta(days=14)).isoformat(),
                "payments": [{"date": (today - timedelta(days=27)).isoformat(), "amount": "1200.00"}],
            },
        }
    )
    others = [p for p in w.people.values() if p.kind == "contact" and p.key != "coastline"]
    for n, (title, total, back, status) in enumerate(
        (
            ("Weekly classes, term 1", 3600, 10, "sent"),
            ("Lunchtime yoga for the practice", 1800, 16, "sent"),
            ("Yoga for the warehouse crew", 2400, 85, "declined"),
        )
    ):
        client = others[n % len(others)]
        records["quotes"].append(
            {
                "key": f"quote-{n + 1}",
                "contact": contact(client.key, client.company, "customer", client.email),
                "date": (today - timedelta(days=back)).isoformat(),
                "reference": title,
                "status": status,
                "lines": [
                    {
                        "description": title,
                        "quantity": "1",
                        "unit_price": money(total),
                        "account": "Workplace yoga income",
                    }
                ],
            }
        )
    for n, (title, total, back, paid_after) in enumerate(
        (
            ("Team day: yoga and breakfast", 1200, 50, None),  # overdue
            ("End-of-year wind-down session", 450, 33, 13),
        )
    ):
        client = others[(n + 3) % len(others)]
        when = today - timedelta(days=back)
        records["invoices"].append(
            {
                "key": f"inv-workplace-{n + 1}",
                "contact": contact(client.key, client.company, "customer", client.email),
                "date": when.isoformat(),
                "due_date": (when + timedelta(days=14)).isoformat(),
                "reference": title,
                "lines": [
                    {
                        "description": title,
                        "quantity": "1",
                        "unit_price": money(total),
                        "account": "Workplace yoga income",
                    }
                ],
                "payments": [{"date": (when + timedelta(days=paid_after)).isoformat()}] if paid_after else [],
            }
        )
    # Next week's props order, not finished yet.
    sarah = w.people["sarah"]
    records["invoices"].append(
        {
            "key": "inv-draft",
            "contact": contact("sarah", sarah.name, "customer", sarah.email),
            "date": today.isoformat(),
            "reference": "Front desk",
            "draft": True,
            "lines": [{"item": "item-mat", "description": "Yoga mat", "quantity": "1", "unit_price": "69.00"}],
        }
    )

    # Overheads.
    landlord = contact("riverside-properties", "Riverside Walk Properties", "supplier", "leasing@riversidewalk.example")
    power = contact("perth-power", "Perth Power", "supplier", "accounts@perthpower.example")
    telco = contact("telcoone", "TelcoOne", "supplier", "billing@telcoone.example")
    insurer = contact("anchor-insurance", "Anchor Insurance", "supplier", "policies@anchorinsurance.example")
    props = contact("props-supplier", "Yoga Props Australia", "supplier", "orders@yogaprops.example")
    month = start
    while month <= today:
        end = _end_of_month(month)
        label = f"{month:%B %Y}"
        rent_day = month
        paid = rent_day + timedelta(days=5)
        records["bills"].append(
            {
                "key": f"bill-rent-{month:%Y-%m}",
                "contact": landlord,
                "date": rent_day.isoformat(),
                "due_date": (rent_day + timedelta(days=7)).isoformat(),
                "reference": f"RW-{month:%y%m}",
                "lines": [{"description": f"Studio rent, {label}", "unit_price": "4400.00", "account": "Rent"}],
                "payments": [{"date": paid.isoformat()}] if paid < today - timedelta(days=1) else [],
            }
        )
        phone_day = month + timedelta(days=17)
        if phone_day < today:
            records["bills"].append(
                {
                    "key": f"bill-phone-{month:%Y-%m}",
                    "contact": telco,
                    "date": phone_day.isoformat(),
                    "reference": f"T{month:%y%m}21",
                    "lines": [
                        {
                            "description": "Phone and internet",
                            "unit_price": "99.00",
                            "account": "Telephone and internet",
                        }
                    ],
                    "payments": [{"date": (phone_day + timedelta(days=10)).isoformat()}]
                    if phone_day + timedelta(days=10) < today
                    else [],
                }
            )
        if month.month in (1, 4, 7, 10) and month + timedelta(days=12) < today:
            day = month + timedelta(days=12)
            records["bills"].append(
                {
                    "key": f"bill-power-{month:%Y-%m}",
                    "contact": power,
                    "date": day.isoformat(),
                    "reference": f"PP-{month:%y%m}",
                    "lines": [
                        {"description": "Electricity for the quarter", "unit_price": "642.50", "account": "Utilities"}
                    ],
                    "payments": [{"date": (day + timedelta(days=14)).isoformat()}]
                    if day + timedelta(days=14) < today
                    else [],
                }
            )
        if end < today:
            # Card fees on the month's online sales, the bank's fee, and what Alex took out.
            sales = sum(o.amount for o in w.orders if _month_start(o.paid_at.astimezone(w.tz).date()) == month)
            fee = Decimal(str(sales)) * Decimal("0.0175") + Decimal("0.30") * sum(
                1 for o in w.orders if _month_start(o.paid_at.astimezone(w.tz).date()) == month
            )
            records["money"] += [
                {
                    "key": f"fees-{month:%Y-%m}",
                    "direction": "out",
                    "date": end.isoformat(),
                    "account": "Bank fees",
                    "amount": money(float(fee)),
                    "description": "Stripe fees",
                    "tax_code": "",
                },
                {
                    "key": f"draw-{month:%Y-%m}",
                    "direction": "out",
                    "date": end.isoformat(),
                    "account": "Owner's drawings",
                    "amount": "4000.00",
                    "description": "Owner's drawings",
                    "tax_code": "",
                },
                {
                    "key": f"keeping-{month:%Y-%m}",
                    "direction": "out",
                    "date": end.isoformat(),
                    "account": "Bank fees",
                    "amount": "10.00",
                    "description": "Account keeping fee",
                    "tax_code": "",
                },
            ]
        month = _add_months(month, 1)

    # The instructors invoice monthly for the classes they taught (Alex owns the studio; Priya is staff).
    taught: dict[tuple[str, date], int] = Counter()
    week_counts = Counter(s.instructor for s in w.slots.values())
    for session in w.sessions:
        if session.starts <= w.now and not session.workplace:
            taught[(session.instructor, _month_start(session.starts.astimezone(w.tz).date()))] += 1
    month = start
    while _end_of_month(month) < today:
        for person in w.instructors():
            if person.key in ("alex", "priya"):
                continue
            count = taught.get((person.key, month)) or round(week_counts.get(person.key, 0) * 4.3)
            if person.key == "hannah":
                count = count or rng.randint(1, 3)
            if not count:
                continue
            day = _end_of_month(month)
            supplier = contact(f"instructor-{person.key}", person.name, "supplier", person.email)
            records["bills"].append(
                {
                    "key": f"bill-{person.key}-{month:%Y-%m}",
                    "contact": supplier,
                    "date": day.isoformat(),
                    "reference": f"{person.last.upper()}-{month:%y%m}",
                    "lines": [
                        {
                            "description": f"Classes taught in {month:%B %Y}",
                            "quantity": str(count),
                            "unit_price": money(float(CLASS_RATE)),
                            "account": "Contractors",
                        }
                    ],
                    "payments": [{"date": (day + timedelta(days=7)).isoformat()}]
                    if day + timedelta(days=7) < today
                    else [],
                }
            )
        month = _add_months(month, 1)

    # Insurance once a year, and props for the front desk a few times.
    records["bills"].append(
        {
            "key": "bill-insurance",
            "contact": insurer,
            "date": (start + timedelta(days=20)).isoformat(),
            "reference": "AI-77120",
            "lines": [
                {"description": "Public liability and contents", "unit_price": "1980.00", "account": "Insurance"}
            ],
            "payments": [{"date": (start + timedelta(days=30)).isoformat()}],
        }
    )
    for n, back in enumerate((300, 170, 60)):
        day = today - timedelta(days=back)
        records["bills"].append(
            {
                "key": f"bill-props-{n + 1}",
                "contact": props,
                "date": day.isoformat(),
                "reference": f"YPA-{2210 + n}",
                "lines": [
                    {"item": "item-mat", "description": "Yoga mats", "quantity": "10", "unit_price": "32.00"},
                    {"item": "item-block", "description": "Cork blocks", "quantity": "20", "unit_price": "7.00"},
                    {"item": "item-strap", "description": "Cotton straps", "quantity": "20", "unit_price": "4.00"},
                    {"item": "item-bottle", "description": "Water bottles", "quantity": "12", "unit_price": "11.00"},
                ],
                "payments": [{"date": (day + timedelta(days=12)).isoformat()}],
            }
        )

    # Depreciation each quarter, and the rent repeating.
    quarter = start
    while quarter < today:
        end = _end_of_month(_add_months(quarter, 2))
        if end < today:
            records["journals"].append(
                {
                    "key": f"dep-{end:%Y-%m}",
                    "date": end.isoformat(),
                    "memo": "Depreciation for the quarter (fit-out and equipment)",
                    "lines": [
                        {"account": "Depreciation", "debit": "600.00"},
                        {"account": "Accumulated depreciation", "credit": "600.00"},
                    ],
                }
            )
        quarter = _add_months(quarter, 3)
    records["repeats"].append(
        {
            "document": f"bill-rent-{_month_start(today):%Y-%m}",
            "name": "Studio rent",
            "start_date": _add_months(_month_start(today), 1).isoformat(),
            "action": "approve",
        }
    )

    records["bank"] = {
        "since": (today - timedelta(days=42)).isoformat(),
        "extra": [
            {"date": (today - timedelta(days=9)).isoformat(), "description": "OFFICEWORKS 0391", "amount": "-48.20"},
            {"date": (today - timedelta(days=4)).isoformat(), "description": "BUNNINGS 6110", "amount": "-36.50"},
            {"date": (today - timedelta(days=2)).isoformat(), "description": "TRANSFER FROM G CHEN", "amount": "39.00"},
        ],
        "rules": [{"contains": "STRIPE", "direction": "out", "account": "Bank fees", "description": "Card fees"}],
    }
    records["layout"] = {"name": "Swan River look", "starter": "modern"}
    quarter_start = date(today.year, ((today.month - 1) // 3) * 3 + 1, 1)
    records["lock_through"] = (_add_months(quarter_start, -3) - timedelta(days=1)).isoformat()
    # Who Ledger builds the books as: the studio's manager first, then the others who sign in.
    logins = sorted((p for p in w.staff() if p.login), key=lambda p: p.key != "priya")
    records["staff"] = [{"key": p.key, "name": p.name, "email": p.email} for p in logins]
    return {"records": records}
