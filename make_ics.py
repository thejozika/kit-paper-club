#!/usr/bin/env python3
"""Write docs/paperclub.ics: the KIT Paper Club's fixed slot as a repeating event.

Example:
  python3 make_ics.py --first 2027-04-21 --time 18:00 --until 2027-07-24 --room "Room 1.23, Building 50.34"

--first   date of the first session (its weekday sets the day of the slot)
--time    start time, Europe/Berlin
--until   last possible day of the series, usually the end of the lecture period
--every   weeks between sessions (default 2)
--skip    dates without a session, e.g. holidays: --skip 2027-05-05 2027-05-19
"""
import argparse
import datetime as dt
import pathlib
import uuid

p = argparse.ArgumentParser()
p.add_argument("--first", required=True)
p.add_argument("--time", required=True)
p.add_argument("--until", required=True)
p.add_argument("--room", default="")
p.add_argument("--duration", type=int, default=90, help="minutes")
p.add_argument("--every", type=int, default=2)
p.add_argument("--skip", nargs="*", default=[])
p.add_argument("--out", default=str(pathlib.Path(__file__).parent / "docs" / "paperclub.ics"))
a = p.parse_args()

first = dt.date.fromisoformat(a.first)
h, m = map(int, a.time.split(":"))
start = dt.datetime.combine(first, dt.time(h, m))
end = start + dt.timedelta(minutes=a.duration)
until = dt.date.fromisoformat(a.until)
fmt = "%Y%m%dT%H%M%S"


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")


lines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//KIT Paper Club//Session slot//EN",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    "X-WR-CALNAME:KIT Paper Club",
    "X-WR-TIMEZONE:Europe/Berlin",
    "BEGIN:VTIMEZONE",
    "TZID:Europe/Berlin",
    "BEGIN:DAYLIGHT",
    "TZOFFSETFROM:+0100",
    "TZOFFSETTO:+0200",
    "TZNAME:CEST",
    "DTSTART:19700329T020000",
    "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU",
    "END:DAYLIGHT",
    "BEGIN:STANDARD",
    "TZOFFSETFROM:+0200",
    "TZOFFSETTO:+0100",
    "TZNAME:CET",
    "DTSTART:19701025T030000",
    "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU",
    "END:STANDARD",
    "END:VTIMEZONE",
    "BEGIN:VEVENT",
    # Stable UID per series start, so re-generating updates instead of duplicating.
    f"UID:{uuid.uuid5(uuid.NAMESPACE_URL, 'kit-paper-club/' + a.first)}@kit-paper-club",
    f"DTSTAMP:{dt.datetime.now(dt.timezone.utc).strftime(fmt)}Z",
    f"DTSTART;TZID=Europe/Berlin:{start.strftime(fmt)}",
    f"DTEND;TZID=Europe/Berlin:{end.strftime(fmt)}",
    f"RRULE:FREQ=WEEKLY;INTERVAL={a.every};UNTIL={until.strftime('%Y%m%d')}T235959Z",
]
for d in a.skip:
    lines.append(f"EXDATE;TZID=Europe/Berlin:{dt.datetime.combine(dt.date.fromisoformat(d), dt.time(h, m)).strftime(fmt)}")
lines += [
    "SUMMARY:KIT Paper Club",
    "DESCRIPTION:" + esc("Pizza, then four 10-minute talks with 5 minutes of Q&A each. Open networking from 19:00. Room and registration on Luma."),
]
if a.room:
    lines.append("LOCATION:" + esc(a.room))
lines += ["END:VEVENT", "END:VCALENDAR"]

pathlib.Path(a.out).write_text("\r\n".join(lines) + "\r\n", newline="")
print(f"Wrote {a.out}: every {a.every} weeks on {first:%A}s at {a.time}, {first} to {until}")
