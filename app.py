from __future__ import annotations

import html
import os
import re
import sqlite3
from dataclasses import dataclass
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Iterable
from urllib.parse import quote_plus

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent

def resolve_db_path() -> Path:
    explicit = os.environ.get("BIBLE_DB_PATH")
    if explicit:
        path = Path(explicit)
        if path.exists():
            return path

    railway_volume = os.environ.get("RAILWAY_VOLUME_MOUNT_PATH")
    if railway_volume:
        candidate = Path(railway_volume) / "SVDONG.SQLite3"
        if candidate.exists():
            return candidate

    return BASE_DIR / "SVDONG.SQLite3"

DB_PATH = resolve_db_path()

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False

DIACRITICS_RE = re.compile(r"[\u064B-\u0652\u0670\u0640]")
EASTERN_TO_WESTERN = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
WESTERN_TO_EASTERN = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

BOOK_ALIASES: dict[int, list[str]] = {
    10:["تك","التكوين","سفر التكوين","تكوين"],
    20:["خر","الخروج","سفر الخروج"],
    30:["لا","اللاويين","سفر اللاويين","لاويين"],
    40:["عد","العدد","سفر العدد"],
    50:["تث","التثنية","سفر التثنية","تثنية"],
    60:["يش","يهو","يشوع","يهوشوع","سفر يشوع","سفر يهوشوع"],
    70:["قض","القضاة","سفر القضاة"],
    80:["را","راعوث","سفر راعوث"],
    90:["1صم","١صم","1 صم","١ صم","صموئيل الاول","صموئيل الأول","صموئيل الأولى","سفر صموئيل الاول"],
    100:["2صم","٢صم","2 صم","٢ صم","صموئيل الثاني","صموئيل الثانى","صموئيل الثانية","سفر صموئيل الثاني"],
    110:["1مل","١مل","1 مل","١ مل","الملوك الاول","الملوك الأول","سفر الملوك الاول"],
    120:["2مل","٢مل","2 مل","٢ مل","الملوك الثاني","الملوك الثانى","سفر الملوك الثاني"],
    130:["1اخ","١اخ","1 أخ","١ أخ","1أخ","١أخ","اخبار الايام الاول","أخبار الأيام الأول","اخبار الاول","أخبار الأول"],
    140:["2اخ","٢اخ","2 أخ","٢ أخ","2أخ","٢أخ","اخبار الايام الثاني","أخبار الأيام الثاني","اخبار الثاني","أخبار الثاني"],
    150:["عز","عزرا"],
    160:["نح","نحميا"],
    190:["اس","إس","استير","أستير"],
    220:["اي","أي","ايوب","أيوب"],
    230:["مز","مزمور","مزامير","المزامير"],
    240:["ام","أم","امثال","أمثال"],
    250:["جا","الجامعة"],
    260:["نش","نشيد الانشاد","نشيد الأنشاد","نشيد"],
    290:["اش","إش","اشعياء","إشعياء"],
    300:["ار","إر","ارميا","إرميا"],
    310:["مرا","مراثي","مراثي ارميا","مراثي إرميا"],
    330:["حز","حزقيال"],
    340:["دا","دانيال","دانيآل"],
    350:["هو","هوشع"],
    360:["يوء","يؤ","يوئيل"],
    370:["عا","عاموس"],
    380:["عو","عوبديا"],
    390:["يون","يونان"],
    400:["مي","ميخا"],
    410:["نا","ناحوم"],
    420:["حب","حبقوق"],
    430:["صف","صفنيا"],
    440:["حج","حجي"],
    450:["زك","زكريا"],
    460:["ملا","ملاخي"],
    470:["مت","متى"],
    480:["مر","مرقس"],
    490:["لو","لوقا"],
    500:["يو","يوحنا"],
    510:["اع","أع","اعمال","أعمال","اعمال الرسل","أعمال الرسل"],
    520:["رو","رومية","روميه"],
    530:["1كور","١كور","1 كور","١ كور","كورنثوس الاولى","كورنثوس الأولى"],
    540:["2كور","٢كور","2 كور","٢ كور","كورنثوس الثانية"],
    550:["غل","غلاطية","غلاطيه"],
    560:["اف","أف","افسس","أفسس"],
    570:["في","فيلبي"],
    580:["كو","كولوسي"],
    590:["1تس","١تس","1 تس","١ تس","تسالونيكي الاولى","تسالونيكي الأولى"],
    600:["2تس","٢تس","2 تس","٢ تس","تسالونيكي الثانية"],
    610:["1تم","١تم","1 تم","١ تم","تيموثاوس الاولى","تيموثاوس الأولى"],
    620:["2تم","٢تم","2 تم","٢ تم","تيموثاوس الثانية"],
    630:["تي","تيطس"],
    640:["فل","فليمون"],
    650:["عب","العبرانيين"],
    660:["يع","يعقوب"],
    670:["1بط","١بط","1 بط","١ بط","بطرس الاولى","بطرس الأولى"],
    680:["2بط","٢بط","2 بط","٢ بط","بطرس الثانية"],
    690:["1يو","١يو","1 يو","١ يو","يوحنا الاولى","يوحنا الأولى"],
    700:["2يو","٢يو","2 يو","٢ يو","يوحنا الثانية"],
    710:["3يو","٣يو","3 يو","٣ يو","يوحنا الثالثة"],
    720:["يه","يهوذا"],
    730:["رؤ","رؤيا","الرؤيا","رؤيا يوحنا"],
}


@dataclass(frozen=True)
class Reference:
    book_number: int
    chapter: int
    verse: int | None = None


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("pragma query_only = on")
    return conn


def normalize_arabic(text: str | None) -> str:
    if not text:
        return ""
    value = str(text).translate(EASTERN_TO_WESTERN)
    value = DIACRITICS_RE.sub("", value)
    replacements = {
        "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
        "ى": "ي", "ئ": "ي", "ؤ": "و", "ة": "ه",
        "ـ": " ", "\u200f": " ", "\u200e": " ",
        "،": " ", ":": " ", "؛": " ", "؟": " ", ".": " ",
        "/": " ", "-": " ", "_": " ", ",": " ",
        "(": " ", ")": " ", "[": " ", "]": " ", "{": " ", "}": " ",
    }
    for src, dst in replacements.items():
        value = value.replace(src, dst)
    return re.sub(r"\s+", " ", value).strip()


def compact_normalized(text: str | None) -> str:
    return normalize_arabic(text).replace(" ", "")


@lru_cache(maxsize=1)
def get_books() -> list[sqlite3.Row]:
    with get_db() as conn:
        return conn.execute(
            """
            select b.book_number, b.short_name, b.long_name,
                   max(v.chapter) as chapter_count,
                   case when b.book_number < 470 then 'old' else 'new' end as testament
            from books b
            join verses v on v.book_number = b.book_number
            group by b.book_number, b.short_name, b.long_name
            order by b.book_number
            """
        ).fetchall()


@lru_cache(maxsize=1)
def alias_to_book() -> dict[str, int]:
    mapping: dict[str, int] = {}
    for row in get_books():
        aliases = set(BOOK_ALIASES.get(row["book_number"], []))
        aliases.update({row["short_name"], row["long_name"]})
        for alias in aliases:
            mapping[compact_normalized(alias)] = row["book_number"]
    return mapping


def split_terms(query: str) -> list[str]:
    normalized = normalize_arabic(query)
    if not normalized:
        return []
    return [term for term in normalized.split(" ") if term]


def parse_reference(raw: str | None) -> Reference | None:
    normalized = normalize_arabic(raw)
    if not normalized:
        return None

    match = re.match(r"^(.+?)\s+(\d+)(?:\s+(\d+))?$", normalized)
    if not match:
        return None

    book_key = compact_normalized(match.group(1))
    book_number = alias_to_book().get(book_key)
    if not book_number:
        return None

    chapter = int(match.group(2))
    verse = int(match.group(3)) if match.group(3) else None
    return Reference(book_number=book_number, chapter=chapter, verse=verse)


def to_eastern_digits(value: int | str) -> str:
    return str(value).translate(WESTERN_TO_EASTERN)


def testament_label(testament: str) -> str:
    return "العهد القديم" if testament == "old" else "العهد الجديد"


def display_text(text: str | None) -> str:
    if not text:
        return ""
    return text.strip()


def highlight_match(text: str, terms: Iterable[str]) -> str:
    escaped = html.escape(display_text(text))
    patterns: list[str] = []
    seen: set[str] = set()
    for term in terms:
        normalized = normalize_arabic(term)
        if len(normalized) < 2 or normalized in seen:
            continue
        seen.add(normalized)
        chunks = []
        for ch in normalized:
            if ch == "ا":
                chunks.append(r"(?:ا|أ|إ|آ|ٱ)[\u064B-\u0652\u0670\u0640]*")
            elif ch == "ي":
                chunks.append(r"(?:ي|ى|ئ)[\u064B-\u0652\u0670\u0640]*")
            elif ch == "و":
                chunks.append(r"(?:و|ؤ)[\u064B-\u0652\u0670\u0640]*")
            elif ch == "ه":
                chunks.append(r"(?:ه|ة)[\u064B-\u0652\u0670\u0640]*")
            elif ch.isspace():
                chunks.append(r"\s+")
            else:
                chunks.append(re.escape(ch) + r"[\u064B-\u0652\u0670\u0640]*")
        patterns.append("".join(chunks))
    if not patterns:
        return escaped
    regex = re.compile("(" + "|".join(patterns) + ")", re.UNICODE)
    return regex.sub(r'<mark class="match-highlight">\1</mark>', escaped)


def verse_reference_label(book_name: str, chapter: int, verse: int) -> str:
    return f"{book_name} {to_eastern_digits(chapter)}:{to_eastern_digits(verse)}"


def chapter_reference_label(book_name: str, chapter: int) -> str:
    return f"{book_name} {to_eastern_digits(chapter)}"


def get_book(book_number: int) -> sqlite3.Row | None:
    for row in get_books():
        if row["book_number"] == book_number:
            return row
    return None


def chapter_count(book_number: int) -> int:
    book = get_book(book_number)
    return int(book["chapter_count"]) if book else 0


def build_candidate_sql(term_count: int, scoped_clause: str) -> str:
    partial_where = " or ".join([f"v.normalized_text like :term{i}" for i in range(term_count)]) or "1=1"
    score_parts = [f"(case when v.normalized_text like :term{i} then 1 else 0 end)" for i in range(term_count)]
    score_sql = " + ".join(score_parts) if score_parts else "0"
    return f"""
        select
            b.book_number,
            b.short_name,
            b.long_name,
            v.chapter,
            v.verse,
            trim(v.text) as text,
            trim(v.normalized_text) as normalized_text,
            case when b.book_number < 470 then 'old' else 'new' end as testament,
            trim((select text from verses vp where vp.book_number=v.book_number and vp.chapter=v.chapter and vp.verse=v.verse-1)) as prev_text,
            (select verse from verses vp where vp.book_number=v.book_number and vp.chapter=v.chapter and vp.verse=v.verse-1) as prev_verse,
            trim((select text from verses vn where vn.book_number=v.book_number and vn.chapter=v.chapter and vn.verse=v.verse+1)) as next_text,
            (select verse from verses vn where vn.book_number=v.book_number and vn.chapter=v.chapter and vn.verse=v.verse+1) as next_verse,
            instr(v.normalized_text, :phrase) as phrase_pos,
            ({score_sql}) as match_score
        from verses v
        join books b on b.book_number = v.book_number
        where {scoped_clause}
          and ({partial_where})
    """


def tokenize_normalized(text: str | None) -> list[str]:
    return [part for part in normalize_arabic(text).split(" ") if part]


def exact_match_kind(normalized_text: str, query_tokens: list[str]) -> tuple[bool, int, int]:
    verse_tokens = tokenize_normalized(normalized_text)
    if not verse_tokens or not query_tokens:
        return False, -1, -1
    q_len = len(query_tokens)
    for idx in range(len(verse_tokens) - q_len + 1):
        if verse_tokens[idx:idx + q_len] == query_tokens:
            return True, idx, q_len
    return False, -1, -1


def scoped_where(scope: str, book_number: int | None, current_book: int | None, params: dict[str, object]) -> str:
    clauses = []
    if scope == "old":
        clauses.append("b.book_number < 470")
    elif scope == "new":
        clauses.append("b.book_number >= 470")
    elif scope == "book" and book_number:
        clauses.append("b.book_number = :book_number")
        params["book_number"] = book_number
    elif scope == "current" and current_book:
        clauses.append("b.book_number = :current_book")
        params["current_book"] = current_book
    return " and ".join(clauses) if clauses else "1=1"


def build_result_payload(rows: list[sqlite3.Row], highlighted_terms: list[str], total_count: int, mode: str) -> list[dict]:
    results: list[dict] = []
    for row in rows:
        entry = dict(row)
        entry["text_html"] = highlight_match(row["text"], highlighted_terms)
        entry["prev_text"] = display_text(row["prev_text"])
        entry["next_text"] = display_text(row["next_text"])
        entry["reference"] = f"{row['long_name']} {to_eastern_digits(row['chapter'])}:{to_eastern_digits(row['verse'])}"
        entry["testament_label"] = testament_label(row["testament"])
        entry["chapter_e"] = to_eastern_digits(row["chapter"])
        entry["verse_e"] = to_eastern_digits(row["verse"])
        entry["prev_verse_e"] = to_eastern_digits(row["prev_verse"]) if row["prev_verse"] else None
        entry["next_verse_e"] = to_eastern_digits(row["next_verse"]) if row["next_verse"] else None
        results.append(entry)
    if results:
        results[0]["total_count"] = total_count
        results[0]["mode"] = mode
    return results


def run_search(query: str, scope: str, book_number: int | None, current_book: int | None, match_mode: str = "exact") -> list[dict]:
    query_tokens = split_terms(query)
    if not query_tokens:
        return []

    normalized_phrase = normalize_arabic(query)
    params: dict[str, object] = {"phrase": normalized_phrase}
    for idx, term in enumerate(query_tokens):
        params[f"term{idx}"] = f"%{term}%"

    scoped_clause = scoped_where(scope, book_number, current_book, params)
    highlighted_terms = query_tokens

    with get_db() as conn:
        candidate_rows = conn.execute(build_candidate_sql(len(query_tokens), scoped_clause), params).fetchall()

    if not candidate_rows:
        return []

    exact_rows: list[sqlite3.Row] = []
    partial_rows: list[sqlite3.Row] = []
    for row in candidate_rows:
        normalized_text = row["normalized_text"] or ""
        is_exact, _token_pos, _token_len = exact_match_kind(normalized_text, query_tokens)
        if is_exact:
            exact_rows.append(row)
        else:
            partial_rows.append(row)

    location_key = lambda row: (int(row["book_number"]), int(row["chapter"]), int(row["verse"]))
    exact_rows = sorted(exact_rows, key=location_key)
    partial_rows = sorted(partial_rows, key=location_key)

    if match_mode == "exact":
        final_rows = exact_rows[:150]
        total_count = len(exact_rows)
        mode = "exact"
    elif match_mode == "partial":
        final_rows = partial_rows[:150]
        total_count = len(partial_rows)
        mode = "partial"
    else:
        combined = exact_rows + partial_rows
        combined.sort(key=location_key)
        final_rows = combined[:150]
        total_count = len(combined)
        mode = "all"

    if not final_rows:
        return []
    return build_result_payload(final_rows, highlighted_terms, total_count, mode)


def fetch_verse(book_number: int, chapter: int, verse: int) -> sqlite3.Row | None:
    with get_db() as conn:
        return conn.execute(
            """
            select b.book_number, b.short_name, b.long_name, v.chapter, v.verse, trim(v.text) as text,
                   case when b.book_number < 470 then 'old' else 'new' end as testament
            from verses v
            join books b on b.book_number = v.book_number
            where v.book_number=? and v.chapter=? and v.verse=?
            """,
            (book_number, chapter, verse),
        ).fetchone()


def fetch_chapter(book_number: int, chapter: int) -> list[sqlite3.Row]:
    with get_db() as conn:
        return conn.execute(
            """
            select b.book_number, b.short_name, b.long_name, v.chapter, v.verse, trim(v.text) as text,
                   (select max(chapter) from verses where book_number = v.book_number) as max_chapter,
                   case when b.book_number < 470 then 'old' else 'new' end as testament
            from verses v
            join books b on b.book_number = v.book_number
            where v.book_number=? and v.chapter=?
            order by v.verse
            """,
            (book_number, chapter),
        ).fetchall()


def quick_books() -> list[sqlite3.Row]:
    picks = [10, 230, 470, 500]
    lookup = {row["book_number"]: row for row in get_books()}
    return [lookup[num] for num in picks if num in lookup]


def fetch_named_verse(book_number: int, chapter: int, verse: int) -> dict | None:
    row = fetch_verse(book_number, chapter, verse)
    if not row:
        return None
    book = get_book(book_number)
    return {
        "book_number": book_number,
        "chapter": chapter,
        "verse": verse,
        "book_name": book["long_name"],
        "reference": verse_reference_label(book["long_name"], chapter, verse),
        "text": display_text(row["text"]),
    }


def name_stats() -> dict[str, int]:
    with get_db() as conn:
        yahweh_mentions = conn.execute(
            "select cast(sum((length(normalized_text)-length(replace(normalized_text,'يهوه','')))/length('يهوه')) as integer) from verses"
        ).fetchone()[0] or 0
        elohim_mentions = conn.execute(
            "select cast(sum((length(normalized_text)-length(replace(normalized_text,'ايلوهيم','')))/length('ايلوهيم')) as integer) from verses"
        ).fetchone()[0] or 0
    return {"yahweh_mentions": int(yahweh_mentions), "elohim_mentions": int(elohim_mentions)}


def translation_name() -> str:
    return "رُوحٌ وَحَيَاةٌ"


@app.context_processor
def inject_helpers():
    return {
        "to_eastern_digits": to_eastern_digits,
        "display_text": display_text,
        "quote_plus": quote_plus,
        "verse_reference_label": verse_reference_label,
        "chapter_reference_label": chapter_reference_label,
        "translation_name": translation_name,
    }




@app.route("/healthz")
def healthz():
    try:
        with get_db() as conn:
            conn.execute("select 1").fetchone()
        return jsonify({"ok": True}), 200
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/")
def home():
    stats = name_stats()
    project_verse = fetch_named_verse(500, 6, 63)
    return render_template("index.html", quick_books=quick_books(), stats=stats, project_verse=project_verse)


@app.route("/about")
def about_translation():
    stats = name_stats()
    project_verse = fetch_named_verse(500, 6, 63)
    proofs = [
        fetch_named_verse(10, 1, 1),
        fetch_named_verse(10, 2, 4),
        fetch_named_verse(500, 1, 1),
    ]
    return render_template("about.html", stats=stats, project_verse=project_verse, proofs=[p for p in proofs if p])


@app.route("/names")
def names_meaning():
    stats = name_stats()
    elohim_refs = [
        fetch_named_verse(10, 1, 1),
        fetch_named_verse(10, 2, 4),
        fetch_named_verse(500, 1, 1),
    ]
    yahweh_refs = [
        fetch_named_verse(20, 3, 15),
        fetch_named_verse(230, 83, 18),
        fetch_named_verse(60, 23, 7),
        fetch_named_verse(20, 23, 13),
    ]
    return render_template(
        "names.html",
        stats=stats,
        elohim_refs=[r for r in elohim_refs if r],
        yahweh_refs=[r for r in yahweh_refs if r],
    )


@app.route("/books")
@app.route("/SVDONG/books_list")
def books_list():
    books = get_books()
    return render_template(
        "books.html",
        old_books=[b for b in books if b["testament"] == "old"],
        new_books=[b for b in books if b["testament"] == "new"],
    )


@app.route("/book/<int:book_number>")
@app.route("/SVDONG/chapters")
def chapters(book_number: int | None = None):
    if book_number is None:
        book_number = request.args.get("book_number", type=int)
    book = get_book(book_number or 0)
    if not book:
        abort(404)
    max_chapter = int(book["chapter_count"])
    return render_template("chapters.html", book=book, max_chapter=max_chapter)


@app.route("/read/<int:book_number>/<int:chapter>")
@app.route("/SVDONG/chapter")
def chapter(book_number: int | None = None, chapter: int | None = None):
    if book_number is None:
        book_number = request.args.get("book_number", type=int)
    if chapter is None:
        chapter = request.args.get("chapter", type=int)
    if not book_number or not chapter:
        abort(404)
    rows = fetch_chapter(book_number, chapter)
    if not rows:
        abort(404)
    book = get_book(book_number)
    chapter_reference = chapter_reference_label(book["long_name"], chapter)
    return render_template(
        "chapter.html",
        rows=rows,
        book=book,
        chapter=chapter,
        max_chapter=rows[0]["max_chapter"],
        chapter_reference=chapter_reference,
    )


@app.route("/verse/<int:book_number>/<int:chapter>/<int:verse>")
def verse_view(book_number: int, chapter: int, verse: int):
    verse_row = fetch_verse(book_number, chapter, verse)
    if not verse_row:
        abort(404)
    book = get_book(book_number)
    reference = verse_reference_label(book["long_name"], chapter, verse)
    share_text = f"{reference}\n﴿{to_eastern_digits(verse)}﴾ {display_text(verse_row['text'])}"
    return render_template(
        "verse.html",
        verse_row=verse_row,
        book=book,
        chapter=chapter,
        verse=verse,
        reference=reference,
        share_text=share_text,
    )


@app.route("/search")
@app.route("/SVDONG/search_ui")
def search_ui():
    q = request.args.get("q", "").strip()
    scope = request.args.get("scope", "all")
    book_number = request.args.get("book", type=int)
    current_book = request.args.get("current_book", type=int)
    match_mode = request.args.get("match_mode", "exact")
    search_error = None

    if scope not in {"all", "old", "new", "book", "current"}:
        scope = "all"
    if match_mode not in {"exact", "partial", "all"}:
        match_mode = "exact"

    reference = parse_reference(q)
    if reference:
        if reference.verse is None:
            return redirect(url_for("chapter", book_number=reference.book_number, chapter=reference.chapter))
        verse_row = fetch_verse(reference.book_number, reference.chapter, reference.verse)
        if verse_row:
            return redirect(url_for("verse_view", book_number=reference.book_number, chapter=reference.chapter, verse=reference.verse))

    if q and scope == "book" and not book_number:
        results = []
        search_error = "اختر السفر أولًا إذا أردت حصر البحث داخل سفر واحد."
    else:
        results = run_search(q, scope, book_number, current_book, match_mode=match_mode) if q else []

    selected_book = get_book(book_number) if book_number else None
    current_book_row = get_book(current_book) if current_book else None
    return render_template(
        "search.html",
        books=get_books(),
        q=q,
        scope=scope,
        book_number=book_number,
        current_book=current_book,
        selected_book=selected_book,
        current_book_row=current_book_row,
        match_mode=match_mode,
        results=results,
        total_count=results[0]["total_count"] if results else 0,
        search_mode=results[0].get("mode", "exact") if results else None,
        search_error=search_error,
    )


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


@app.context_processor
def inject_runtime_context():
    return {"site_runtime": {"db_path": str(DB_PATH)}}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
