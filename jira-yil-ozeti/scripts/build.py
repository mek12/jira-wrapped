#!/usr/bin/env python3
"""Tamamlanan işlerin listesinden yıl özeti sayfası üretir. Yalnızca standart kütüphane kullanır.

Kullanım: python3 build.py isler.tsv profil.json ozet.html
"""
import csv
import json
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
# Bundan kısa süren işler genellikle bittikten sonra kaydedilmiştir, en hızlı bitiriş sayılmaz.
SHORTEST = timedelta(minutes=10)
# Art arda bu kadar kısa arayla kapatılan işler tek bir kapatma sayılır.
BATCH_GAP = timedelta(minutes=15)


def fail(message):
    sys.exit(f"HATA: {message}")


def parse_time(value, n):
    """Yerel saati döndürür. İkinci değer, metinde saat olup olmadığını söyler."""
    try:
        return datetime.fromisoformat(value[:16]), len(value) >= 16
    except ValueError:
        fail(f"satır {n}: tarih okunamadı: {value!r}")


def read_issues(path, year):
    """TSV satırları: anahtar, açılış zamanı ya da "-", tamamlanma zamanı, tema."""
    issues, skipped = {}, 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, row in enumerate(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE), 1):
            if not row or not row[0].strip() or row[0].strip() == "key":
                continue
            if len(row) != 4:
                fail(f"satır {n}: 4 sütun bekleniyordu, {len(row)} geldi")
            key, opened, closed, theme = (c.strip() for c in row)
            done, timed = parse_time(closed, n)
            created = None
            if opened != "-":
                created, created_timed = parse_time(opened, n)
                if created > done:
                    fail(f"satır {n}: açılış, tamamlanmadan sonra")
                if not (timed and created_timed):
                    created = None
            if not theme:
                fail(f"satır {n}: tema boş")
            if done.year != year:
                skipped += 1
                continue
            issues[key] = {"key": key, "created": created, "done": done, "timed": timed, "theme": theme}
    return list(issues.values()), skipped


def longest_week_streak(days):
    """En az bir iş tamamlanan, art arda gelen haftaların en uzun dizisi."""
    weeks = sorted({d - timedelta(days=d.weekday()) for d in days})
    best = run = 1
    for a, b in zip(weeks, weeks[1:]):
        run = run + 1 if b - a == timedelta(days=7) else 1
        best = max(best, run)
    return best


def top_themes(issues, limit=5):
    return [{"name": t, "count": c} for t, c in Counter(i["theme"] for i in issues).most_common(limit)]


def by_duration(issues):
    """Süresi bilinen işler, kısadan uzuna."""
    return sorted((i for i in issues if i["created"]), key=lambda i: i["done"] - i["created"])


def extremes(issues):
    """En uzun süren ve en hızlı biten iş. Az veri varsa boş döner."""
    ranked = [i for i in by_duration(issues) if i["done"] - i["created"] >= SHORTEST]
    if len(ranked) < 5 or ranked[-1]["done"] - ranked[-1]["created"] < timedelta(days=2):
        return {}

    def card(issue):
        return {"minutes": round((issue["done"] - issue["created"]).total_seconds() / 60), "theme": issue["theme"],
                "from": issue["created"].date().isoformat(), "to": issue["done"].date().isoformat()}

    return {"longest": card(ranked[-1]), "fastest": card(ranked[0])}


def part_of_day(t):
    if 5 <= t.hour < 12:
        return "morning"
    if 12 <= t.hour < 17:
        return "afternoon"
    return "evening" if 17 <= t.hour < 22 else "night"


def character(issues):
    """Günün hangi bölümünde iş kapattığı. Toplu kapatmalar sonucu etkilemesin diye birleştirilir."""
    times = sorted(i["done"] for i in issues if i["timed"])
    sessions = [t for prev, t in zip([None] + times, times) if prev is None or t - prev > BATCH_GAP]
    if len(times) < len(issues) or len(sessions) < 8:
        return {}
    part, count = Counter(map(part_of_day, sessions)).most_common(1)[0]
    days = Counter(t.weekday() for t in sessions).most_common(2)
    clear_day = days[0][1] * 4 >= len(sessions) and (len(days) == 1 or days[0][1] > days[1][1])
    return {"character": {
        "part": part if count * 2 >= len(sessions) else None,
        "share": round(sum(part_of_day(t) == part for t in times) / len(times) * 100),
        "day": days[0][0] if clear_day else None,
    }}


def summarize(issues):
    days = [i["done"].date() for i in issues]
    months = [0] * 12
    weekdays = [0] * 7
    for d in days:
        months[d.month - 1] += 1
        weekdays[d.weekday()] += 1
    return {
        "total": len(issues),
        "months": months,
        "weekdays": weekdays,
        "streak": longest_week_streak(days),
        "themes": top_themes(issues),
        **extremes(issues),
        **character(issues),
    }


def main():
    if len(sys.argv) != 4:
        fail("kullanım: build.py isler.tsv profil.json ozet.html")
    issues_path, profile_path, out_path = sys.argv[1:]
    profile = json.loads(Path(profile_path).read_text(encoding="utf-8"))
    for field in ("name", "year", "asOf", "title", "reason"):
        if not profile.get(field):
            fail(f"profil.json içinde {field!r} eksik")
    if profile.setdefault("lang", "tr") not in ("tr", "en"):
        fail("lang yalnızca 'tr' veya 'en' olabilir")
    if len(profile["title"]) > 48:
        fail("title en fazla 48 karakter olmalı")
    if len(profile["reason"]) > 180:
        fail("reason en fazla 180 karakter olmalı")

    issues, skipped = read_issues(issues_path, int(profile["year"]))
    if not issues:
        fail("bu yıl için tamamlanan iş bulunamadı")

    keep = ("name", "year", "asOf", "title", "reason", "lang", "sample")
    data = {k: profile[k] for k in keep if k in profile} | summarize(issues)
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    fonts = (ASSETS / "fonts.css").read_text(encoding="utf-8")
    html = (ASSETS / "template.html").read_text(encoding="utf-8")
    html = html.replace("__FONTS__", fonts).replace("__DATA__", payload)
    Path(out_path).write_text(html, encoding="utf-8")

    print(json.dumps(data, ensure_ascii=False, indent=2))
    print("En uzun süren işler (sayfaya yazılmaz, 7. adımdaki kontrol için):")
    for i in by_duration(issues)[:-4:-1]:
        print(f"  {i['key']}: {(i['done'] - i['created']).days} gün")
    if skipped:
        print(f"Not: {skipped} iş {profile['year']} dışında olduğu için sayılmadı.")
    print(f"Yazıldı: {out_path}")


if __name__ == "__main__":
    main()
