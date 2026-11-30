"""Render the student options and graduation comparison."""

from functools import lru_cache
import json
from pathlib import Path


CASE_FILE = Path(__file__).with_name("story-schedules.json")
NEUTRAL = "#969098"
MEDIA = "#94557A"
COGNITION = "#695990"
BUSINESS = "#AA612E"
OPTIONS = ("Focus", "Change focus", "Combine", "Investigate", "Explore")
INVESTIGATE_BLOCKS = (
    ("sustainability", "Sustainability science", "#26776A", ("ENSGATE101",)),
    ("environmental", "Environmental studies", "#56806E", ("ENSENVI112",)),
    ("climate", "Climate science", "#387F8F", ("ENSSUST111",)),
    ("geographic", "Geographic information science", "#356F98", ("ENSENVI211",)),
    ("ecological", "Ecological engineering", "#5D7542", ("ENSDELT111",)),
    ("water", "Water management", "#577A9B", ("ENSDELT211",)),
    ("economics", "Economics", BUSINESS,
     ("BENECON111", "BENECON314", "BENECON311", "BENECON211", "BENECON312")),
    ("mathematics", "Mathematics", "#555E91", ("DISGATE102", "DISMATH314")),
    ("applied", "Applied statistics", "#65699C", ("BENGATE102", "HCBPSYC211")),
    ("philosophy", "Philosophy", "#82609A",
     ("GOSPHIL111", "GOSPHIL212", "GOSPHIL313")),
    ("law", "Law", "#784056", ("GOSGATE102",)),
    ("political", "Political science", "#A64E3D", ("GOSPOLI111", "GOSPOLI312")),
    ("sociology", "Sociology", "#927624", ("GOSSOCI215",)),
    ("communication", "Communication", "#A14F76", ("MCCCOMM212",)),
)


@lru_cache(maxsize=1)
def plans():
    source = json.loads(CASE_FILE.read_text())
    return {name: [term["courses"] for term in data["semesters"]]
            for name, data in source.items()}


def course_code(course):
    return course["code"]


def align_shared_courses(before, after):
    """Give courses present in both plans the same slot if their semester agrees."""
    aligned = []
    for old_term, new_term in zip(before, after, strict=True):
        by_code = {course_code(course): course for course in new_term}
        row = [by_code.pop(course_code(course), None) for course in old_term]
        new_courses = iter(by_code.values())
        aligned.append([course if course is not None else next(new_courses) for course in row])
    return aligned


def flatten(plan):
    return [item for term in plan for item in term]


def grid(R, completed=0):
    for row in range(6):
        x, y = R.slot_position(4 * row)
        R.label(52, y + (27 if row == 0 and completed else 36),
                f"Semester {row + 1}", 15, R.ink, b=True)
        if row == 0 and completed:
            R.label(52, y + 45, "Completed", 14, R.green, b=True, a=completed)
            R.line(x - 9, y + 1, x - 9, y + 59, R.green, 2.8, completed)
        for slot in range(4):
            x, y = R.slot_position(4 * row + slot)
            R.rect(x, y, 260, 60, R.linec)
            R.rect(x + 1, y + 1, 258, 58, R.paper)


def card(R, index, course, accent, alpha=1, emphasis=0):
    if alpha <= 0:
        return
    x, y = R.slot_position(index)
    strength = (.27 if accent != NEUTRAL else .15) + .27 * emphasis
    R.rect(x, y, 260, 60, R.mix(R.paper, accent, strength), alpha)
    R.rect(x, y, 4 + 3 * emphasis, 60, accent, alpha)
    size, lines = R.course_lines(course["name"])
    for j, text in enumerate(lines):
        baseline = y + 30 + size * .34 + (j - (len(lines) - 1) / 2) * (size + 1)
        R.label(x + 13, baseline, text, size, R.ink, a=alpha)


def legend(R, entries):
    x = 152
    for title, colour, alpha in entries:
        R.rect(x, 629, 14, 14, colour, alpha=alpha)
        R.label(x+24, 642, title, 20, R.ink, b=True, a=alpha)
        R.font(20, 0, True)
        x += 63 + R.ctx.text_extents(title)[4]


def cue(R, shot, word, occurrence=0):
    return [start for token, start, _ in R.all_words[shot] if token == word][occurrence]


def final_frame(R, key):
    scene = next(s for s in R.timing if s["key"] == key)
    R.scenes[key](scene["end"] - scene["start"] - 1 / R.FPS, scene)


def start_options(R, t, scene):
    final_frame(R, "butterfly")


def case_heading(R, active, title, subtitle_opacity=1, previous=None, selection=1):
    positions = dict(zip(OPTIONS, (52, 151, 313, 448, 600), strict=True))
    for option, x in positions.items():
        emphasis = {active: selection, previous: 1 - selection}.get(option, 0)
        R.label(x, 52, option, 19, R.mix(R.muted, R.plum, emphasis), b=emphasis >= .5)
    start, end = positions[previous or active], positions[active]
    x = start + (end - start) * selection
    R.line(x, 62, x + 28, 62, R.plum, 2)
    R.label(51, 113, title, 39, R.ink, 1, a=subtitle_opacity, maxw=1170)
    R.rule(52, 1228, 141)


def graduation(R, t, scene):
    build_on = cue(R, scene["key"], "build")
    fade = R.E(t, build_on - .32, build_on + .27)
    if fade < 1:
        final_frame(R, "find_focus")
    R.blendlayer(fade, lambda: R.paint(R.paper))

    graduation_word = cue(R, scene["key"], "graduation")
    message = R.E(t, build_on, build_on + .50) * (1 - R.E(t, graduation_word - .46, graduation_word))
    R.label(640, 370, "Build on what you discover", 56, R.plum, 1, align="center", a=message)

    opacity = R.E(t, graduation_word, graduation_word + .40)
    R.label(640, 187, "Students who graduate within three years", 48, R.ink, 1,
            align="center", a=opacity)
    R.line(640, 250, 640, 493, R.linec, 1, opacity)
    for x, value, name, colour in (
        (350, "65–70%", "University College Roosevelt", R.plum),
        (930, "35%", "Dutch research universities, nationally", R.ink),
    ):
        R.label(x, 388, value, 112, colour, 1, align="center", a=opacity)
        R.label(x, 447, name, 25, R.ink, b=True, align="center", a=opacity, maxw=525)
    underline = R.E(t, graduation_word + .48, graduation_word + .96)
    R.line(304, 412, 304 + 92 * underline, 412, R.plum, 2, opacity * underline)


def keep_interests(R, t, scene):
    R.paint(R.paper)
    case_heading(R, "Combine", "Computing and media")
    grid(R)
    computing = cue(R, scene["key"], "computing")
    media = cue(R, scene["key"], "media")
    grow = cue(R, scene["key"], "keep")
    for i, course in enumerate(flatten(plans()["keep"])):
        code = course_code(course)
        if code.startswith("DIS"):
            colour = R.mix(NEUTRAL, R.blue, R.E(t, computing, computing + .48))
        elif code.startswith("MCC"):
            colour = R.mix(NEUTRAL, MEDIA, R.E(t, media, media + .48))
        else:
            colour = NEUTRAL
        row = i // 4
        start = .17 if row == 0 else grow + .29 * (row - 1)
        card(R, i, course, colour, R.E(t, start, start+.42))
    legend(R, [("Computing", R.blue, R.E(t, computing, computing+.44)),
               ("Media", MEDIA, R.E(t, media, media+.44))])


def find_focus(R, t, scene):
    R.paint(R.paper)
    build = cue(R, scene["key"], "build")
    case_heading(R, "Explore", "Try three subjects", 1 - R.E(t, build - .35, build))
    R.label(51, 113, "Build around psychology", 39, R.ink, 1,
            a=R.E(t, build, build + .46))
    grid(R)
    key = scene["key"]
    psychology = cue(R, key, "psychology")
    exploration = {"DIS": (R.blue, cue(R, key, "data")),
                   "MCC": (MEDIA, cue(R, key, "communication")),
                   "HCB": (COGNITION, psychology)}
    focus = cue(R, key, "discover")
    for i, course in enumerate(flatten(plans()["find"])):
        prefix = course_code(course)[:3]
        row = i // 4
        if row == 0:
            colour, start = exploration.get(prefix, (NEUTRAL, .25))
        else:
            start = focus + .46 + .70 * (row - 1)
            colour = COGNITION if prefix == "HCB" else NEUTRAL
        card(R, i, course, colour, R.E(t, start, start+.46))
    legend(R, [("Data science", R.blue, R.E(t, exploration["DIS"][1], exploration["DIS"][1]+.40)),
               ("Communication", MEDIA, R.E(t, exploration["MCC"][1], exploration["MCC"][1]+.40)),
               ("Psychology and cognition", COGNITION, R.E(t, psychology, psychology+.40))])


def change_direction(R, t, scene):
    R.paint(R.paper)
    key = scene["key"]
    old_plan = plans()["before"]
    new_plan = align_shared_courses(old_plan, plans()["after"])
    turn = cue(R, key, "build")
    transition = R.E(t, turn, turn + .44)
    case_heading(R, "Change focus", "How can businesses become more sustainable?",
                 1 - transition, previous="Focus", selection=transition)
    R.label(51, 113, "How can we produce cleaner energy and use resources better?", 39, R.ink, 1,
            a=transition, maxw=1175)
    science_course = cue(R, key, "course")
    completed = R.E(t, cue(R, key, "keep"), cue(R, key, "keep") + .44)
    grid(R, completed)
    start_reveal = cue(R, key, "new")
    for index, (old, new) in enumerate(zip(flatten(old_plan), flatten(new_plan), strict=True)):
        row = index // 4
        accent = {"BEN": BUSINESS, "ENS": R.green}
        old_colour = accent.get(course_code(old)[:3], NEUTRAL)
        same_slot = course_code(old) == course_code(new)
        lag = (row - 1) * .20 + (index % 4) * .03
        fade = 0 if same_slot else R.E(t, turn + lag*.42, turn + .44 + lag*.42)
        old_on = R.E(t, .11 + row*.13, .56 + row*.13)
        topic = R.E(t, science_course - .40, science_course + .25)
        topic *= 1 - R.E(t, turn, turn+.6)
        selected = topic if course_code(old) == "ENSGATE101" else 0
        card(R, index, old, old_colour, old_on * (1-fade), selected)
        if not same_slot:
            new_colour = accent.get(course_code(new)[:3], NEUTRAL)
            card(R, index, new, new_colour, R.E(t, start_reveal + lag, start_reveal + lag + .40))
    legend(R, [("Business and economics", BUSINESS, 1),
               ("Environmental science", R.green, 1)])


def investigate(R, t, scene):
    transition = R.E(t, 0, .78)
    if transition < 1:
        final_frame(R, "keep_interests")
    R.blendlayer(transition, lambda: investigate_grid(R, t, scene))


def investigate_cues(R, scene):
    starts = [cue(R, scene["key"], word) for word, _, _, _ in INVESTIGATE_BLOCKS]
    stops = [max(start + 1.2, following) for start, following in
             zip(starts, starts[1:] + [scene["cues"][-1][0]], strict=True)]
    # Keep both disciplines highlighted through their shared question.
    stops[-2] = stops[-1]
    return zip(INVESTIGATE_BLOCKS, starts, stops, strict=True)


def investigate_grid(R, t, scene):
    R.paint(R.paper)
    key = scene["key"]
    plan = R.pathway_plans[3]
    question = cue(R, key, "how")
    case_heading(R, "Investigate", plan["label"], R.E(t, question, question + .42))
    grid(R)
    styles = {}
    legend_entries = []
    for (_, title, colour, codes), start, stop in investigate_cues(R, scene):
        reveal = R.E(t, start, start + .32)
        emphasis = reveal * (1 - R.E(t, stop, stop + .30))
        accent = R.mix(NEUTRAL, colour, reveal)
        styles.update({code: (accent, emphasis) for code in codes})
        legend_entries.append((title, colour, reveal, emphasis))

    schedule = [term["courses"] for term in plan["schedule"]["semesters"]]
    for index, course in enumerate(flatten(schedule)):
        accent, emphasis = styles.get(course_code(course), (NEUTRAL, 0))
        delay = question + .35 + .12 * (index // 4)
        card(R, index, course, accent, R.E(t, delay, delay + .48), emphasis)

    legend_rows = (legend_entries[:4], legend_entries[4:9], legend_entries[9:])
    for y, row in zip((617, 647, 677), legend_rows, strict=True):
        x = 152
        for title, colour, reveal, emphasis in row:
            R.font(18, 0, True)
            width = R.ctx.text_extents(title)[4]
            R.rect(x - 6, y - 18, width + 34, 25, R.mix(R.paper, colour, .24), emphasis)
            R.rect(x, y - 13, 13, 13, colour, reveal)
            R.label(x + 20, y, title, 18, R.ink, b=True, a=reveal)
            x += width + 49


def draw_story(R, t, scene):
    {"start_options": start_options,
     "graduation": graduation,
     "keep_interests": keep_interests,
     "investigate": investigate,
     "find_focus": find_focus,
     "change_direction": change_direction}[scene["key"]](R, t, scene)
