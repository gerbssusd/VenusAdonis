#!/usr/bin/env python3
"""
build_canvas.py — builds the Venus and Adonis unit for Canvas.

Outputs (in canvas/dist/):
  venus-and-adonis-unit.imscc        full course package: modules, pages, assignments (with
                                     Canvas rubrics), reading checks, two-part exam, discussion
  venus-and-adonis-quizzes-qti.zip   the five quizzes alone, for Settings > Import > QTI .zip
  instructor/answer-key.md           passage key + essay prompts, for printing

Deck and video links: fill in canvas/links.json after you deploy the Slidev decks and render
the videos, then re-run. Empty links render as “link posted before class.”
Import into a test course first (Settings > Import Course Content > Canvas Course Export Package).
"""
from __future__ import annotations

import html
import json
import random
import re
import shutil
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from lxml import etree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import content as C  # noqa: E402

_poem = next(p for p in (HERE.parent / "data" / "poem.json", HERE.parent / "slidev" / "data" / "poem.json") if p.exists())
POEM = json.loads(_poem.read_text(encoding="utf-8"))
LINKS = json.loads((HERE / "links.json").read_text(encoding="utf-8")) if (HERE / "links.json").exists() else {}
OUT = HERE / "dist"
PKG = OUT / "pkg"
NS = 'xmlns="http://canvas.instructure.com/xsd/cccv1p0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://canvas.instructure.com/xsd/cccv1p0 https://canvas.instructure.com/xsd/cccv1p0.xsd"'

_n = 0


def uid(prefix: str) -> str:
    global _n
    _n += 1
    return f"g{prefix}{_n:04d}va1593"


# ------------------------------------------------------------------ html helpers
CSS_P = 'style="margin:0 0 .6em 0;"'


def stanza_html(a: int, b: int, numbers: bool = True) -> str:
    rows = []
    for n in range(a, b + 1):
        indent = "padding-left:2em;" if (n - 1) % 6 >= 4 else ""
        num = f'<span style="display:inline-block;width:3em;color:#5a2357;font-size:.8em;">{n}</span>' if numbers else ""
        rows.append(f'<div style="{indent}">{num}{html.escape(POEM[n - 1])}</div>')
    return ('<div style="font-family:Georgia,serif;border-left:3px solid #5a2357;padding:.4em 1em;margin:.4em 0 1em;'
            f'background:#f7f2f7;">{"".join(rows)}</div>')


def table(headers, rows) -> str:
    th = "".join(f'<th style="text-align:left;border-bottom:2px solid #5a2357;padding:4px 8px;">{h}</th>' for h in headers)
    trs = "".join("<tr>" + "".join(f'<td style="border-bottom:1px solid #ddd;padding:4px 8px;vertical-align:top;">{c}</td>' for c in r) + "</tr>" for r in rows)
    return f'<table style="border-collapse:collapse;width:100%;margin:.6em 0 1em;"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'


def rubric_table(criteria) -> str:
    total = sum(c[1] for c in criteria)
    return table(["Criterion", "Points", "What earns full credit"], [[c[0], str(c[1]), c[2]] for c in criteria] + [["<b>Total</b>", f"<b>{total}</b>", ""]])


def link(key: str, label: str) -> str:
    url = LINKS.get(key, "")
    return f'<a href="{html.escape(url)}" target="_blank">{label}</a>' if url else f"{label} <i>(link posted before class)</i>"


def works_cited() -> str:
    items = "".join(f'<p style="padding-left:2em;text-indent:-2em;margin:0 0 .5em;">{w}</p>' for w in C.READINGS_MLA)
    return f"<h3>Works Cited</h3>{items}"


# ------------------------------------------------------------------ registries
pages, assignments, quizzes, discussions, rubrics = [], [], [], [], []
groups = {"reading": (uid("ag"), "Reading Checks", 15), "activity": (uid("ag"), "In-Class Activities", 25), "exam": (uid("ag"), "Unit Exam", 60)}


def page(title, body, published=True):
    p = {"id": uid("pg"), "title": title, "slug": re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-"), "body": body, "published": published}
    pages.append(p)
    return p


def rubric(title, criteria):
    r = {"id": uid("rb"), "title": title, "criteria": criteria}
    rubrics.append(r)
    return r


def assignment(title, body, points, group="activity", subs="online_text_entry,online_upload", rub=None):
    a = {"id": uid("as"), "title": title, "body": body, "points": points, "group": groups[group][0], "subs": subs, "rubric": rub}
    assignments.append(a)
    return a


def quiz(title, desc, items, points, group, time_limit=None, shuffle=False):
    q = {"id": uid("qz"), "title": title, "desc": desc, "items": items, "points": points, "group": groups[group][0], "time_limit": time_limit, "shuffle": shuffle}
    quizzes.append(q)
    return q


def discussion(title, body):
    d = {"id": uid("dt"), "title": title, "body": body}
    discussions.append(d)
    return d


# ------------------------------------------------------------------ QTI items
def qti_meta(qtype, points, extra=""):
    return (f"<itemmetadata><qtimetadata>"
            f"<qtimetadatafield><fieldlabel>question_type</fieldlabel><fieldentry>{qtype}</fieldentry></qtimetadatafield>"
            f"<qtimetadatafield><fieldlabel>points_possible</fieldlabel><fieldentry>{points}</fieldentry></qtimetadatafield>{extra}"
            f"</qtimetadata></itemmetadata>")


def mat(h):
    return f'<material><mattext texttype="text/html">{escape(h)}</mattext></material>'


def text_only(title, h):
    return f'<item ident="{uid("it")}" title="{escape(title)}">{qti_meta("text_only_question", 0)}<presentation>{mat(h)}</presentation></item>'


def essay(title, h, points, feedback=""):
    fb = (f'<itemfeedback ident="general_fb"><flow_mat>{mat(feedback)}</flow_mat></itemfeedback>' if feedback else "")
    return (f'<item ident="{uid("it")}" title="{escape(title)}">{qti_meta("essay_question", points)}'
            f'<presentation>{mat(h)}<response_str ident="response1" rcardinality="Single"><render_fib><response_label ident="answer1" rshuffle="No"/></render_fib></response_str></presentation>'
            f'<resprocessing><outcomes><decvar maxvalue="100" minvalue="0" varname="SCORE" vartype="Decimal"/></outcomes>'
            f'<respcondition continue="No"><conditionvar><other/></conditionvar></respcondition></resprocessing>{fb}</item>')


def mc(title, prompt, choices, correct_idx, points, feedback=""):
    ids = [uid("ch") for _ in choices]
    labels = "".join(f'<response_label ident="{i}"><material><mattext texttype="text/plain">{escape(c)}</mattext></material></response_label>' for i, c in zip(ids, choices))
    fb = (f'<itemfeedback ident="general_fb"><flow_mat>{mat(feedback)}</flow_mat></itemfeedback>' if feedback else "")
    return (f'<item ident="{uid("it")}" title="{escape(title)}">'
            f'{qti_meta("multiple_choice_question", points, "<qtimetadatafield><fieldlabel>original_answer_ids</fieldlabel><fieldentry>" + ",".join(ids) + "</fieldentry></qtimetadatafield>")}'
            f'<presentation>{mat(prompt)}<response_lid ident="response1" rcardinality="Single"><render_choice>{labels}</render_choice></response_lid></presentation>'
            f'<resprocessing><outcomes><decvar maxvalue="100" minvalue="0" varname="SCORE" vartype="Decimal"/></outcomes>'
            f'<respcondition continue="Yes"><conditionvar><other/></conditionvar><displayfeedback feedbacktype="Response" linkrefid="general_fb"/></respcondition>'
            f'<respcondition continue="No"><conditionvar><varequal respident="response1">{ids[correct_idx]}</varequal></conditionvar>'
            f'<setvar action="Set" varname="SCORE">100</setvar></respcondition></resprocessing>{fb}</item>')


# ================================================================== CONTENT
deck = lambda d: f"{link(d + '_deck', 'Slides (in-class edition)')} · {link(d + '_video', 'Narrated video')}"
ALLP = {p[0]: p for p in C.PASSAGES + C.MAKEUP_EXTRA}

# ---- shared pages
overview_rows = [
    ["1 · Mon", "Lecture: <b>Myth, form, revision</b>", "Whole poem; Bulfinch", "—"],
    ["2 · Tue", "Activity: <b>Myth Lab</b> (transformation map)", "Bulfinch reading check due", "Myth Lab map"],
    ["3 · Wed", "Lecture: <b>The first readers</b>", "Duncan-Jones", "—"],
    ["4 · Thu", "Activity: <b>Commonplace Book</b> + red and white census", "Duncan-Jones reading check due", "Commonplace Book"],
    ["5 · Mon", "Lecture: <b>The education of a goddess</b>", "Asals", "Exam study guide released"],
    ["6 · Tue", "Activity: <b>Lust or Love?</b> controversy + exam workshop", "Asals reading check due", "Position paper; practice set"],
    ["7 · Wed", "<b>Exam, Day 1</b> (in class, Hapara session)", "Paper notes", "4 passages + 1 essay"],
    ["8 · Thu", "<b>Exam, Day 2</b> (in class, Hapara session)", "Paper notes", "4 passages + 1 essay"],
]
p_overview = page("Venus and Adonis: Unit Overview", f"""
<h2>Venus and Adonis (1593): two weeks</h2>
<p {CSS_P}>Shakespeare’s first printed work was the best-selling poem of his lifetime. We read it three ways: against the myth it revises (Bulfinch’s retelling of Ovid), through the eyes of its first readers (Duncan-Jones), and through the Renaissance philosophy of love (Asals).</p>
<p {CSS_P}><b>Text:</b> the Folger edition (Mowat and Werstine). All line numbers in this unit, on the slides, and on the exam follow the Folger lineation.</p>
{table(["Day", "In class", "Read / due before class", "Produces"], overview_rows)}
<h3>Assessment in this unit</h3>
{table(["Component", "Weight within unit"], [["Reading checks (3)", "15%"], ["In-class activities (4)", "25%"], ["Exam, Day 1", "30%"], ["Exam, Day 2", "30%"]])}
<p {CSS_P}><i>Instructor note:</i> set assignment-group weights in Canvas after import (the groups import with these names), and add due dates.</p>
{works_cited()}""")

p_readings = page("Readings and Citation Guide", f"""
<h2>Readings</h2>
<ul>{"".join(f'<li><a href="{u}" target="_blank">{k}</a></li>' for k, u in C.READING_LINKS.items())}</ul>
<h3>Citing in this unit (MLA 9)</h3>
{table(["Source", "In-text citation", "Why"], [
    ["The poem", "(229–234) or (line 1168)", "Line numbers, not pages; use “line” or “lines” the first time."],
    ["Asals", "(Asals 39)", "Paginated journal article (pp. 31–51)."],
    ["Duncan-Jones", "(Duncan-Jones)", "The Gale text is unpaginated; MLA omits page numbers you cannot see."],
    ["Bulfinch", "(Bulfinch)", "Web text without page numbers."],
    ["Ficino, Lewis, etc. quoted by a critic", "(qtd. in Asals 45)", "Cite the source you actually read; list only it in Works Cited."]])}
{works_cited()}""")

# Exam text: the whole poem inside Canvas, so the Hapara allowlist never needs an outside site
all_stanzas = "".join(stanza_html(a, a + 5) for a in range(1, 1195, 6))
p_text = page("Exam Text: Venus and Adonis (Folger)", f"""
<h2>Venus and Adonis</h2>
<p {CSS_P}><i>Text: William Shakespeare, Venus and Adonis, edited by Barbara A. Mowat and Paul Werstine, Folger Shakespeare Library. Used for this course under the Folger Shakespeare’s Creative Commons noncommercial license. Line numbers follow the Folger edition. This page is the text available during the exam.</i></p>
{all_stanzas}""")

model = f"""{stanza_html(845, 846, numbers=False)}
<p {CSS_P}><i>Lines 845–846, narrator, during Venus’s night alone (811–852), after her “woeful ditty” is answered only by echoes.</i> The couplet turns Venus’s sleepless song into a law of lovers’ stories, “oftentimes begun” but ending “without audience.” It comments wryly on rhetoric that has found no listener in Adonis, and it anticipates the curse on love (1135–1164), where the unanswered complaint becomes every lover’s fate. Asals ends her article on this couplet, reading it as the poem’s cyclical form in miniature (51).</p>"""

p_guide = page("Exam Study Guide", f"""
<h2>The exam: two days, in class</h2>
<p {CSS_P}>The exam runs on <b>Day 7 and Day 8</b>, in Canvas, during a Hapara session that allows only this Canvas course. Each day is <b>50 points</b> and has <b>fresh questions</b>: a different passage bank and different essay prompts. You will first see the questions in the room.</p>
{table(["Each day", "Points", "Suggested time"], [["Passages: answer <b>4 of 8</b>", "20 (5 each)", "about 20 minutes"], ["Essay: answer <b>1</b> of the day’s prompts", "30", "about 30 minutes"]])}
<h3>What you may use</h3>
<ul><li><b>Your own notes on paper</b>, in any amount, including annotated printouts of the three readings.</li>
<li>The <b>Exam Text</b> page in this course (the full poem with Folger line numbers).</li>
<li>Nothing else: no other sites, apps, AI tools, or devices. Phones are put away for the whole period.</li></ul>
<h3>Essay themes to prepare</h3>
<p {CSS_P}>Each day’s prompts come from these themes. Prepare notes with passages (line numbers) and points from the readings (page numbers for Asals) for each.</p>
<ol>{"".join(f"<li>{html.escape(t)}</li>" for t in C.STUDY_THEMES)}</ol>
<h3>Passage responses (5 points each)</h3>
<p {CSS_P}>For each passage give the <b>Folger line range</b>, the <b>speaker and moment</b>, and its <b>significance</b> to the development of the poem, about 75–125 words.</p>
{rubric_table(C.PART1_RUBRIC)}
<h3>A model passage response</h3>{model}
<h3>Essay rubric (30 points)</h3>
<p {CSS_P}>About 500–700 words; at least three passages cited by line number; at least one course reading.</p>
{rubric_table(C.INCLASS_ESSAY_RUBRIC)}""")

p_hapara = page("INSTRUCTOR: Exam Security and Hapara Setup (keep unpublished)", f"""
<h2>Running the exam under Hapara</h2>
<h3>Before exam day</h3>
<ol>
<li>Confirm every student will test on a school-managed Chromebook or managed Chrome profile signed in to their school account. Hapara cannot see or limit personal laptops, other browsers, or phones.</li>
<li>Create a Hapara Highlights Focused Browsing session whose allowlist contains only your Canvas domain. The Exam Text page and the exam are both inside this course, so no outside site is needed.</li>
<li>Run a two-minute test in class on Day 6: start the session and have students try to open a search page. Fix any devices that escape.</li>
<li>In Canvas, for each exam: set <b>Available from / Until</b> to the class period, keep the 50-minute time limit, and add an <b>Access code</b> you announce only in the room. If IT can give you the classroom network range, add it under <b>Filter IP addresses</b>.</li>
<li>Notes are allowed on paper only. If your district has AI features enabled in Google Workspace, a notes Doc could expose them, so paper notes avoid the question.</li>
</ol>
<h3>During the exam</h3>
<ol><li>Phones away (bag at the front or a phone caddy).</li><li>Start the Focused Browsing session before you announce the access code.</li><li>Watch Highlights for any student whose screen leaves Canvas.</li></ol>
<h3>Fresh questions and make-ups</h3>
<p {CSS_P}>Day 7 and Day 8 share no passages and no prompts. Absent students and testing-center accommodations take the <b>Make-up</b> exam (its own 8 passages and 2 prompts), assigned to them by availability override. Keep it unpublished until needed.</p>""", published=False)

# ---- day pages
day_pages = {}
day_pages[1] = page("Day 1 · Myth, Form, Revision", f"""
<h2>Day 1 (Mon): Myth, form, and Shakespeare’s revision</h2><p {CSS_P}>{deck('day1')}</p>
<p {CSS_P}><b>Before class:</b> read the whole poem (Folger) and Bulfinch, chapter VIII.</p>
<p {CSS_P}><b>In class:</b> the 1593 context (plague, Field, Southampton); Bulfinch’s five beats versus Shakespeare’s revisions; Pygmalion, Dryope, and Hyacinthus as echoes; the sixain stanza and its couplet; a map of the poem’s seven movements.</p>
<p {CSS_P}><b>After class:</b> post your “Revision detectives” sentence in the Day 1 discussion; take the Bulfinch reading check before Day 2.</p>""")
day_pages[2] = page("Day 2 · Myth Lab", f"""
<h2>Day 2 (Tue): Myth Lab, from Bulfinch to Shakespeare</h2>
{table(["Time", "Activity"], [["0–5", "Report the Day 1 exit-question tally: which revision matters most to the ending?"],
 ["5–10", "Briefing: four change types (addition, omission, inversion, amplification) with one example each."],
 ["10–35", "Groups build a <b>transformation map</b> at one of four stations (desire and refusal; Venus as hunter; the warning; death and flower). Each group also takes one Bulfinch neighbor (Pygmalion, Dryope, Hyacinthus)."],
 ["35–45", "Gallery walk: each group adds one sticky-note challenge to another map."],
 ["45–50", "Individual claim: “Shakespeare’s most consequential change is ___ because ___ (line).”"]])}
<p {CSS_P}>Submit the map through the <b>Myth Lab</b> assignment.</p>""")
day_pages[3] = page("Day 3 · The First Readers", f"""
<h2>Day 3 (Wed): The first readers</h2><p {CSS_P}>{deck('day3')}</p>
<p {CSS_P}><b>Before class:</b> read Duncan-Jones.</p>
<p {CSS_P}><b>In class:</b> William Reynolds and the dating of the poem; the red and white pattern counted across all 1,194 lines; “the younger sort,” imitators, and parodies; the modern collapse (Coleridge to Roston); reception versus meaning.</p>
<p {CSS_P}><b>After class:</b> keep your “Read like an Elizabethan” quick-write for Day 4; take the Duncan-Jones reading check.</p>""")
day_pages[4] = page("Day 4 · Commonplace Book", f"""
<h2>Day 4 (Thu): The commonplace book and the red and white census</h2>
{table(["Time", "Activity"], [["0–8", "How Elizabethans read: commonplace headings, copying, “application.” Henry Colling copied 229–234 before 1596 (Duncan-Jones)."],
 ["8–28", "<b>Red and white census.</b> Six groups each take a range (1–198, 199–396, 397–594, 595–792, 793–990, 991–1194). Log every red, white, or purple word and classify its meaning: blush, desire, anger, fear, wound or blood, death, flower. Post totals to the class chart."],
 ["28–45", "Individual work on the Commonplace Book (start from your Day 3 quick-write)."],
 ["45–50", "Census debrief: where does red stop meaning blush and start meaning blood?"]])}""")
day_pages[5] = page("Day 5 · The Education of a Goddess", f"""
<h2>Day 5 (Mon): The education of a goddess</h2><p {CSS_P}>{deck('day5')}</p>
<p {CSS_P}><b>Before class:</b> read Asals.</p>
<p {CSS_P}><b>In class:</b> the consensus Asals opposes; Ficino, Castiglione, Pico; the ladder of the senses; night as turning point; the blind boar; Love and Beauty; Mars and Venus; love as voluntary death; the two Venuses; the ending; testing the argument; evidence sort.</p>
<p {CSS_P}><b>Now available:</b> <a href="$WIKI_REFERENCE$/pages/{p_guide['slug']}">Exam Study Guide</a> (format, themes, notes policy).</p>""")
day_pages[6] = page("Day 6 · Lust or Love? and Exam Workshop", f"""
<h2>Day 6 (Tue): Lust or Love? A structured academic controversy, then exam workshop</h2>
{table(["Time", "Step"], [["0–4", "Groups of four split into pairs: Pair A argues <b>for</b> Asals (Venus grows from Lust to Love); Pair B argues <b>against</b>."],
 ["4–10", "Pairs prepare: three passages with line numbers, one claim from a course reading."],
 ["10–16", "Each pair presents (3 minutes); the other pair restates its case."],
 ["16–20", "<b>Switch sides:</b> each pair adds one new piece of evidence for the view it opposed."],
 ["20–28", "Drop sides; the four build a qualified consensus claim. Two groups report."],
 ["28–30", "Hapara test: start a Focused Browsing session; everyone tries to open an outside site."],
 ["30–50", "<b>Exam workshop:</b> walk through the Study Guide; write two practice passage responses from the passages below and score a partner’s with the rubric; draft thesis statements for two themes."]])}
<h3>Practice passages (not on the exam)</h3>
{"".join(f'<p {CSS_P}><b>Practice {i}</b></p>{stanza_html(a, b, numbers=False)}' for i, (a, b) in enumerate(C.PRACTICE, 1))}
<p {CSS_P}>Finish the <b>Practice Set</b> before Day 7, and write up the <b>Position Paper</b>.</p>""")
day_pages[7] = page("Day 7 · Exam, Day 1", f"""
<h2>Day 7 (Wed): Exam, Day 1</h2>
<p {CSS_P}>In class, 50 minutes, in Canvas under Hapara. Four of eight passages and one essay. Bring your paper notes; phones away. See the <a href="$WIKI_REFERENCE$/pages/{p_guide['slug']}">Exam Study Guide</a>.</p>""")
day_pages[8] = page("Day 8 · Exam, Day 2", f"""
<h2>Day 8 (Thu): Exam, Day 2</h2>
<p {CSS_P}>Same format as Day 1, with new passages and new prompts.</p>""")

# ---- assignments
r_activity = rubric("Venus and Adonis activity rubric (20)", C.ACTIVITY_RUBRIC_20)
r_practice = rubric("Practice set (10, completion)", [("Two practice passage responses", 4, "Location, context, and significance for two practice passages."), ("Thesis statements", 4, "A thesis for each of two study-guide themes."), ("Evidence notes", 2, "For one theme: three passages with line numbers and one point from a reading.")])

a_myth = assignment("Myth Lab: Transformation Map", f"""
<h2>Myth Lab: from Bulfinch to Shakespeare (group, 20 points)</h2>
<p {CSS_P}>Build a table of at least <b>six rows</b>, one per change. One submission per group; list all members.</p>
{table(["Bulfinch detail (quoted)", "Shakespeare passage (Folger lines)", "Change type", "Effect on meaning"], [["“Adonis was too noble to heed such counsels.”", "409–414: “I know not love …”", "Inversion", "Adonis’s refusal moves the conflict from fate to persuasion; Venus’s rhetoric becomes the poem’s action."], ["…", "…", "…", "…"]])}
<p {CSS_P}>Include <b>one row</b> linking a Bulfinch neighbor (Pygmalion, Dryope, or Hyacinthus) to a passage in the poem. Finish with a two-sentence claim about Shakespeare’s most consequential change.</p>
{rubric_table(C.ACTIVITY_RUBRIC_20)}""", 20, rub=r_activity)

a_common = assignment("Commonplace Book", f"""
<h2>Commonplace Book: reading like an Elizabethan (individual, 20 points)</h2>
<p {CSS_P}>Duncan-Jones shows that early readers copied, applied, and imitated the poem. Do the same, then answer back as a modern critic.</p>
<ol>
<li><b>Copy three stanzas</b> (each a full sixain, with Folger line numbers) from three different movements of the poem.</li>
<li>Give each a <b>commonplace heading</b> in the Elizabethan manner (for example, “Of Beauty’s Duty to Breed”).</li>
<li>Write an <b>application</b> for one stanza (about 120 words): address it, as Reynolds, Edwards, or Drayton did, to a particular person or situation, and explain what it then means.</li>
<li>Write a <b>counter-reading</b> (about 150 words) in the voice of Coleridge or C. S. Lewis, then a two-sentence reply drawing on Duncan-Jones.</li>
<li>Report your group’s <b>red and white census</b> totals and one observation about how a color changes meaning.</li>
</ol>
<p {CSS_P}>Cite Duncan-Jones as (Duncan-Jones); cite critics she quotes as (qtd. in Duncan-Jones). Tip: this is ready-made exam notes.</p>
{rubric_table(C.ACTIVITY_RUBRIC_20)}""", 20, rub=r_activity)

a_sac = assignment("Lust or Love? Position Paper", f"""
<h2>Lust or Love? Position paper (individual, 20 points)</h2>
<p {CSS_P}>After the controversy, write <b>400–600 words</b> stating your own qualified position on Asals’s claim that Venus “begins as Lust but is fulfilled in Love” (31).</p>
<ul><li>Use at least <b>three passages</b> from three different movements of the poem, with line numbers.</li>
<li>Represent the strongest evidence on the <b>other side</b> fairly before answering it.</li>
<li>Draw on Asals and at least one other reading (Duncan-Jones or Bulfinch).</li></ul>
{rubric_table(C.ACTIVITY_RUBRIC_20)}""", 20, rub=r_activity)

a_practice = assignment("Exam Workshop: Practice Set", f"""
<h2>Practice set (completion, 10 points; due before Day 7)</h2>
<ol><li>Two passage responses from the Day 6 practice passages (location, context, significance).</li>
<li>A thesis statement for each of two study-guide themes.</li>
<li>Evidence notes for one theme: three passages with line numbers and one point from a reading.</li></ol>
{rubric_table(r_practice['criteria'])}""", 10, rub=r_practice)

# ---- discussion
d_day1 = discussion("Day 1: Revision Detectives", f"""<p {CSS_P}>Post one sentence: <i>Because Shakespeare changes ___, the poem ___.</i> Include two line numbers. Then reply to a classmate with one passage that complicates their claim.</p>""")

# ---- reading checks
for name, qs in C.CHECKS.items():
    items = [mc(f"{name} {i}", f"<p>{html.escape(q)}</p>", ch, 0, 2, html.escape(fb)) for i, (q, ch, fb) in enumerate(qs, 1)]
    quiz(f"Reading Check: {name}", f"<p>Six questions on the {name} reading. Two attempts; answers shuffle; open text.</p>", items, 2 * len(qs), "reading", shuffle=True)

# ---- exams: one builder, three sittings
EXAM_KEYS = []


def exam(title, bank_ids, prompts, seed, published=True):
    rng = random.Random(seed)
    order = bank_ids[:]
    rng.shuffle(order)
    labels = {pid: f"Passage {chr(65 + i)}" for i, pid in enumerate(order)}
    bank = "".join(f"<p><b>{labels[pid]}</b></p>{stanza_html(ALLP[pid][1], ALLP[pid][2], numbers=False)}" for pid in order)
    instr = ("<p><b>Allowed:</b> your paper notes and the Exam Text page in this course. Nothing else.</p>"
             "<p><b>Section 1 (20 points, about 20 minutes).</b> Choose <b>4 of the 8</b> passages. For each, give the exact Folger line range, "
             "the speaker and moment, and the passage’s significance to the development of the poem (about 75–125 words). Start each box with the passage letter.</p>"
             "<p><b>Section 2 (30 points, about 30 minutes).</b> Answer <b>one</b> essay prompt in 500–700 words, citing at least three passages by line number and at least one course reading.</p>")
    items = [text_only("Instructions", instr), text_only("Passage bank", "<h3>Section 1: passage bank (answer 4)</h3>" + bank)]
    items += [essay(f"Passage response {i} of 4", f"<p><b>Passage response {i} of 4.</b> Begin with the passage letter (for example, “Passage C”).</p>", 5) for i in range(1, 5)]
    plist = "".join(f"<h4>Prompt {i}. {html.escape(t)}</h4><p>{html.escape(b)}</p>" for i, (t, b) in enumerate(prompts, 1))
    items += [essay("Essay", f"<h3>Section 2: essay (answer one)</h3>{plist}<p>Begin with “Prompt __” and a title.</p>{rubric_table(C.INCLASS_ESSAY_RUBRIC)}", 30)]
    q = quiz(title, "<p>In class, 50 minutes, under a Hapara session. Paper notes allowed. Requires the access code given in the room.</p>", items, 50, "exam", time_limit=50)
    q["published"] = published
    EXAM_KEYS.append((title, order, labels, prompts))
    rows = [[f"<b>{labels[pid]}</b>", pid, f"{ALLP[pid][1]}–{ALLP[pid][2]}", ALLP[pid][3], ALLP[pid][4], ALLP[pid][5]] for pid in order]
    key = page(f"INSTRUCTOR: Answer Key, {title} (keep unpublished)",
               f"<h2>{html.escape(title)}: answer key</h2><p {CSS_P}>Accept a range within the correct stanza for half credit on Location.</p>"
               + table(["Exam label", "ID", "Lines", "Speaker", "Situation", "Significance (points to look for)"], rows)
               + "<h3>Essay prompts on this sitting</h3>" + plist, published=False)
    return q, key


q_day1, k_day1 = exam("Exam, Day 1", C.BANK_DAY7, C.PROMPTS_DAY7, 1593)
q_day2, k_day2 = exam("Exam, Day 2", C.BANK_DAY8, C.PROMPTS_DAY8, 1594)
q_mu, k_mu = exam("Exam, Make-up", C.BANK_MAKEUP, C.PROMPTS_MAKEUP, 1616, published=False)

# ---- modules
Q = {q["title"]: q for q in quizzes}
modules = [
    ("Venus and Adonis: Start Here", [("WikiPage", p_overview), ("WikiPage", p_readings), ("WikiPage", p_text)]),
    ("Venus and Adonis · Week 1", [
        ("SubHeader", "Day 1 (Mon)"), ("WikiPage", day_pages[1]), ("DiscussionTopic", d_day1), ("Quizzes::Quiz", Q["Reading Check: Bulfinch"]),
        ("SubHeader", "Day 2 (Tue)"), ("WikiPage", day_pages[2]), ("Assignment", a_myth),
        ("SubHeader", "Day 3 (Wed)"), ("WikiPage", day_pages[3]), ("Quizzes::Quiz", Q["Reading Check: Duncan-Jones"]),
        ("SubHeader", "Day 4 (Thu)"), ("WikiPage", day_pages[4]), ("Assignment", a_common)]),
    ("Venus and Adonis · Week 2", [
        ("SubHeader", "Day 5 (Mon)"), ("WikiPage", day_pages[5]), ("WikiPage", p_guide), ("Quizzes::Quiz", Q["Reading Check: Asals"]),
        ("SubHeader", "Day 6 (Tue)"), ("WikiPage", day_pages[6]), ("Assignment", a_sac), ("Assignment", a_practice),
        ("SubHeader", "Day 7 (Wed)"), ("WikiPage", day_pages[7]), ("Quizzes::Quiz", q_day1),
        ("SubHeader", "Day 8 (Thu)"), ("WikiPage", day_pages[8]), ("Quizzes::Quiz", q_day2)]),
    ("Venus and Adonis: Instructor Only", [("WikiPage", p_hapara), ("WikiPage", k_day1), ("WikiPage", k_day2), ("WikiPage", k_mu), ("Quizzes::Quiz", q_mu)]),
]


# ================================================================== WRITERS
def w(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def qti_doc(q):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<questestinterop xmlns="http://www.imsglobal.org/xsd/ims_qtiasiv1p2" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.imsglobal.org/xsd/ims_qtiasiv1p2 http://www.imsglobal.org/xsd/ims_qtiasiv1p2p1.xsd">'
            f'<assessment ident="{q["id"]}" title="{escape(q["title"])}"><qtimetadata><qtimetadatafield><fieldlabel>cc_maxattempts</fieldlabel><fieldentry>1</fieldentry></qtimetadatafield></qtimetadata>'
            f'<section ident="root_section">{"".join(q["items"])}</section></assessment></questestinterop>')


def quiz_meta(q):
    attempts = 2 if q["group"] == groups["reading"][0] else 1
    tl = f"<time_limit>{q['time_limit']}</time_limit>" if q["time_limit"] else ""
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<quiz identifier="{q["id"]}" {NS}><title>{escape(q["title"])}</title>'
            f'<description>{escape(q["desc"])}</description><shuffle_answers>{str(q["shuffle"]).lower()}</shuffle_answers>'
            f'<scoring_policy>keep_highest</scoring_policy><hide_results></hide_results><quiz_type>assignment</quiz_type>'
            f'<points_possible>{float(q["points"])}</points_possible><require_lockdown_browser>false</require_lockdown_browser>'
            f'<show_correct_answers>{"true" if attempts == 2 else "false"}</show_correct_answers><anonymous_submissions>false</anonymous_submissions>'
            f'<could_be_locked>false</could_be_locked>{tl}<allowed_attempts>{attempts}</allowed_attempts><one_question_at_a_time>false</one_question_at_a_time>'
            f'<cant_go_back>false</cant_go_back><available>false</available><one_time_results>false</one_time_results>'
            f'<show_correct_answers_last_attempt>false</show_correct_answers_last_attempt><only_visible_to_overrides>false</only_visible_to_overrides>'
            f'<module_locked>false</module_locked>'
            f'<assignment identifier="{q["id"]}a"><title>{escape(q["title"])}</title><workflow_state>unpublished</workflow_state>'
            f'<quiz_identifierref>{q["id"]}</quiz_identifierref><points_possible>{float(q["points"])}</points_possible><grading_type>points</grading_type>'
            f'<submission_types>online_quiz</submission_types><assignment_group_identifierref>{q["group"]}</assignment_group_identifierref></assignment>'
            f'<assignment_group_identifierref>{q["group"]}</assignment_group_identifierref><assignment_overrides></assignment_overrides></quiz>')


def page_html(p):
    state = "active" if p["published"] else "unpublished"
    return (f'<html>\n<head>\n<meta http-equiv="Content-Type" content="text/html; charset=utf-8">\n<title>{html.escape(p["title"])}</title>\n'
            f'<meta name="identifier" content="{p["id"]}">\n<meta name="editing_roles" content="teachers">\n<meta name="workflow_state" content="{state}">\n'
            f'</head>\n<body>\n{p["body"]}\n</body>\n</html>\n')


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    PKG.mkdir(parents=True)
    res = []  # manifest resources

    for p in pages:
        f = f"wiki_content/{p['slug']}.html"
        w(PKG / f, page_html(p))
        res.append(f'<resource identifier="{p["id"]}" type="webcontent" href="{f}"><file href="{f}"/></resource>')

    for a in assignments:
        slug = re.sub(r"[^a-z0-9]+", "-", a["title"].lower()).strip("-")
        hf, sf = f"{a['id']}/{slug}.html", f"{a['id']}/assignment_settings.xml"
        w(PKG / hf, f'<html><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"><title>{html.escape(a["title"])}</title></head><body>{a["body"]}</body></html>')
        rb = (f'<rubric_identifierref>{a["rubric"]["id"]}</rubric_identifierref><rubric_use_for_grading>true</rubric_use_for_grading>'
              f'<rubric_hide_score_total>false</rubric_hide_score_total>') if a["rubric"] else ""
        w(PKG / sf, f'<?xml version="1.0" encoding="UTF-8"?>\n<assignment identifier="{a["id"]}" {NS}><title>{escape(a["title"])}</title>'
                     f'<due_at/><lock_at/><unlock_at/><module_locked>false</module_locked><workflow_state>unpublished</workflow_state>'
                     f'<points_possible>{float(a["points"])}</points_possible><grading_type>points</grading_type><all_day>false</all_day>'
                     f'<submission_types>{a["subs"]}</submission_types><position>1</position><peer_reviews>false</peer_reviews>'
                     f'<assignment_group_identifierref>{a["group"]}</assignment_group_identifierref>{rb}</assignment>')
        res.append(f'<resource identifier="{a["id"]}" type="associatedcontent/imscc_xmlv1p1/learning-application-resource" href="{hf}"><file href="{hf}"/><file href="{sf}"/></resource>')

    for q in quizzes:
        doc = qti_doc(q)
        w(PKG / f"{q['id']}/assessment_qti.xml", doc)
        w(PKG / f"non_cc_assessments/{q['id']}.xml.qti", doc)
        w(PKG / f"{q['id']}/assessment_meta.xml", quiz_meta(q))
        res.append(f'<resource identifier="{q["id"]}" type="imsqti_xmlv1p2/imscc_xmlv1p1/assessment"><file href="{q["id"]}/assessment_qti.xml"/><dependency identifierref="{q["id"]}m"/></resource>')
        res.append(f'<resource identifier="{q["id"]}m" type="associatedcontent/imscc_xmlv1p1/learning-application-resource" href="{q["id"]}/assessment_meta.xml">'
                   f'<file href="{q["id"]}/assessment_meta.xml"/><file href="non_cc_assessments/{q["id"]}.xml.qti"/></resource>')

    for d in discussions:
        w(PKG / f"{d['id']}.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<topic xmlns="http://www.imsglobal.org/xsd/imsccv1p1/imsdt_v1p1"><title>{escape(d["title"])}</title><text texttype="text/html">{escape(d["body"])}</text></topic>')
        w(PKG / f"{d['id']}m.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<topicMeta identifier="{d["id"]}m" {NS}><topic_id>{d["id"]}</topic_id><title>{escape(d["title"])}</title>'
                                     f'<type>topic</type><discussion_type>threaded</discussion_type><workflow_state>unpublished</workflow_state></topicMeta>')
        res.append(f'<resource identifier="{d["id"]}" type="imsdt_xmlv1p1"><file href="{d["id"]}.xml"/><dependency identifierref="{d["id"]}m"/></resource>')
        res.append(f'<resource identifier="{d["id"]}m" type="associatedcontent/imscc_xmlv1p1/learning-application-resource" href="{d["id"]}m.xml"><file href="{d["id"]}m.xml"/></resource>')

    # course settings
    ag = "".join(f'<assignmentGroup identifier="{gid}"><title>{escape(t)}</title><position>{i}</position><group_weight>{wt}.0</group_weight></assignmentGroup>'
                 for i, (gid, t, wt) in enumerate(groups.values(), 1))
    w(PKG / "course_settings/assignment_groups.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<assignmentGroups {NS}>{ag}</assignmentGroups>')
    rbx = ""
    for r in rubrics:
        crit = ""
        for ci, (name, pts, desc) in enumerate(r["criteria"], 1):
            cid = f"{r['id']}_{ci}"
            levels = [("Full", pts), ("Partial", round(pts / 2, 1)), ("Missing", 0)]
            ratings = "".join(f'<rating><description>{lv}</description><points>{float(p)}</points><criterion_id>{cid}</criterion_id><id>{cid}_{li}</id></rating>' for li, (lv, p) in enumerate(levels))
            crit += f'<criterion><criterion_id>{cid}</criterion_id><points>{float(pts)}</points><description>{escape(name)}</description><long_description>{escape(desc)}</long_description><ratings>{ratings}</ratings></criterion>'
        rbx += (f'<rubric identifier="{r["id"]}"><read_only>false</read_only><title>{escape(r["title"])}</title><reusable>false</reusable><public>false</public>'
                f'<points_possible>{float(sum(c[1] for c in r["criteria"]))}</points_possible><hide_score_total>false</hide_score_total>'
                f'<free_form_criterion_comments>false</free_form_criterion_comments><criteria>{crit}</criteria></rubric>')
    w(PKG / "course_settings/rubrics.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rubrics {NS}>{rbx}</rubrics>')

    mods, org = "", ""
    for mi, (title, items) in enumerate(modules, 1):
        mid = uid("md")
        its, orgits = "", ""
        for ii, (kind, obj) in enumerate(items, 1):
            iid = uid("mi")
            if kind == "SubHeader":
                its += f'<item identifier="{iid}"><content_type>ContextModuleSubHeader</content_type><workflow_state>active</workflow_state><title>{escape(obj)}</title><new_tab/><position>{ii}</position><indent>0</indent></item>'
                continue
            ref = obj["id"]
            its += (f'<item identifier="{iid}"><content_type>{kind}</content_type><workflow_state>{"active" if obj.get("published", True) else "unpublished"}</workflow_state>'
                    f'<title>{escape(obj["title"])}</title><identifierref>{ref}</identifierref><position>{ii}</position><new_tab/><indent>{0 if kind == "WikiPage" else 1}</indent></item>')
            orgits += f'<item identifier="{iid}" identifierref="{ref}"><title>{escape(obj["title"])}</title></item>'
        mods += (f'<module identifier="{mid}"><title>{escape(title)}</title><workflow_state>{"unpublished" if "Instructor" in title else "active"}</workflow_state>'
                 f'<position>{mi}</position><require_sequential_progress>false</require_sequential_progress><locked>false</locked><items>{its}</items></module>')
        org += f'<item identifier="{mid}"><title>{escape(title)}</title>{orgits}</item>'
    w(PKG / "course_settings/module_meta.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<modules {NS}>{mods}</modules>')
    w(PKG / "course_settings/canvas_export.txt", "Canvas course export package: Venus and Adonis unit\n")
    res.append('<resource identifier="gsettings" type="associatedcontent/imscc_xmlv1p1/learning-application-resource" href="course_settings/canvas_export.txt">'
               '<file href="course_settings/assignment_groups.xml"/><file href="course_settings/rubrics.xml"/><file href="course_settings/module_meta.xml"/>'
               '<file href="course_settings/canvas_export.txt"/></resource>')

    manifest = ('<?xml version="1.0" encoding="UTF-8"?>\n<manifest identifier="venus_adonis_unit" xmlns="http://www.imsglobal.org/xsd/imsccv1p1/imscp_v1p1" '
                'xmlns:lom="http://ltsc.ieee.org/xsd/imsccv1p1/LOM/resource" xmlns:lomimscc="http://ltsc.ieee.org/xsd/imsccv1p1/LOM/manifest" '
                'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.imsglobal.org/xsd/imsccv1p1/imscp_v1p1 http://www.imsglobal.org/profile/cc/ccv1p1/ccv1p1_imscp_v1p2_v1p0.xsd">'
                '<metadata><schema>IMS Common Cartridge</schema><schemaversion>1.1.0</schemaversion><lomimscc:lom><lomimscc:general><lomimscc:title>'
                '<lomimscc:string>Venus and Adonis Unit</lomimscc:string></lomimscc:title></lomimscc:general></lomimscc:lom></metadata>'
                f'<organizations><organization identifier="org_1" structure="rooted-hierarchy"><item identifier="LearningModules">{org}</item></organization></organizations>'
                f'<resources>{"".join(res)}</resources></manifest>')
    w(PKG / "imsmanifest.xml", manifest)

    # validate: every XML parses; every referenced file exists; every identifierref resolves
    for f in PKG.rglob("*"):
        if f.suffix in (".xml", ".qti"):
            etree.parse(str(f))
    m = etree.parse(str(PKG / "imsmanifest.xml"))
    ns = {"m": "http://www.imsglobal.org/xsd/imsccv1p1/imscp_v1p1"}
    ids = {r.get("identifier") for r in m.findall(".//m:resource", ns)}
    for f in m.findall(".//m:file", ns):
        assert (PKG / f.get("href")).exists(), f.get("href")
    for d in m.findall(".//m:dependency", ns):
        assert d.get("identifierref") in ids, d.get("identifierref")
    modref = re.findall(r"<identifierref>(\w+)</identifierref>", mods)
    assert all(r in ids for r in modref), "module item points to missing resource"
    for q in quizzes:
        total = sum(float(x) for x in re.findall(r"<fieldlabel>points_possible</fieldlabel><fieldentry>([\d.]+)", "".join(q["items"])))
        assert abs(total - q["points"]) < 0.01, (q["title"], total)

    with zipfile.ZipFile(OUT / "venus-and-adonis-unit.imscc", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(PKG.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(PKG).as_posix())

    # standalone QTI zip (quizzes only)
    qres = [r for r in res if any(q["id"] in r for q in quizzes)]
    qman = manifest.split("<organizations>")[0] + f"<organizations/><resources>{''.join(qres)}</resources></manifest>"
    with zipfile.ZipFile(OUT / "venus-and-adonis-quizzes-qti.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("imsmanifest.xml", qman)
        for q in quizzes:
            for rel in (f"{q['id']}/assessment_qti.xml", f"{q['id']}/assessment_meta.xml", f"non_cc_assessments/{q['id']}.xml.qti"):
                z.write(PKG / rel, rel)

    # instructor key (markdown)
    md = ["# Venus and Adonis: Exam Answer Keys", "", "Line numbers follow the Folger edition (Mowat and Werstine). Each sitting: 4 of 8 passages (5 pts each) + 1 essay (30 pts).", ""]
    for title, order, labels, prompts in EXAM_KEYS:
        md += [f"## {title}", ""]
        for pid in order:
            _, a, b, spk, sit, sig = ALLP[pid]
            md += [f"### {labels[pid]} ({pid}) · lines {a}–{b} · {spk}", "", "> " + "  \n> ".join(POEM[a - 1:b]), "", f"*Situation:* {sit}", "", sig, ""]
        md += ["**Essay prompts:**", ""] + [f"{i}. **{t}.** {txt}" for i, (t, txt) in enumerate(prompts, 1)] + [""]
    w(OUT / "instructor" / "answer-key.md", "\n".join(md))
    shutil.rmtree(PKG)

    print(f"pages {len(pages)} · assignments {len(assignments)} · quizzes {len(quizzes)} · discussions {len(discussions)} · rubrics {len(rubrics)} · modules {len(modules)}")
    for q in quizzes:
        print(f"  {q['title']}: {q['points']} pts, {sum(1 for i in q['items'] if 'essay_question' in i or 'multiple_choice' in i)} graded items")


if __name__ == "__main__":
    build()
