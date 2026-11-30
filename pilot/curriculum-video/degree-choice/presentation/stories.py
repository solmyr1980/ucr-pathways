"""Stable, presenter-controlled layouts for the UCR student examples."""

from student_stories import (
    BUSINESS, COGNITION, INVESTIGATE_BLOCKS, MEDIA, NEUTRAL, align_shared_courses, card, case_heading,
    course_code, flatten, grid, legend, plans,
)


# The legend follows the narration. The last two clicks each reveal two disciplines.
INVESTIGATE_ROWS = (
    (
        (1, "Environmental Science and Sustainability",
         ("sustainability", "environmental", "climate", "geographic", "ecological", "water")),
        (2, "Economics", ("economics",)),
        (3, "Mathematics and Statistics", ("mathematics", "applied")),
        (4, "Philosophy", ("philosophy",)),
    ),
    (
        (5, "Law", ("law",)),
        (5, "Political Science", ("political",)),
        (6, "Sociology", ("sociology",)),
        (6, "Communication", ("communication",)),
    ),
)


def investigate_groups():
    blocks = {key: (color, codes) for key, _, color, codes in INVESTIGATE_BLOCKS}
    for row, entries in enumerate(INVESTIGATE_ROWS):
        for reveal, label, keys in entries:
            color = blocks[keys[0]][0]
            codes = tuple(code for key in keys for code in blocks[key][1])
            yield row, reveal, label, color, codes


def combine(R, stage):
    R.paint(R.paper)
    case_heading(R, "Combine", "Computing and media")
    grid(R)
    terms = plans()["keep"]
    for i, course in enumerate(flatten(terms[:1] if stage == 0 else terms)):
        accent = {"DIS": R.blue, "MCC": MEDIA}.get(course_code(course)[:3], NEUTRAL)
        card(R, i, course, accent)
    legend(R, [("Computing", R.blue, 1), ("Media", MEDIA, 1)])


def focus(R, stage):
    before = plans()["before"]
    after = align_shared_courses(before, plans()["after"])
    first = stage in ("initial", "discovery")
    title = {
        "initial": "How can businesses become more sustainable?",
        "discovery": "How can businesses become more sustainable?",
        "vacancies": "Room to change focus",
        "revised": "How can we produce cleaner energy and use resources better?",
    }[stage]
    R.paint(R.paper)
    case_heading(R, "Change focus" if stage == "revised" else "Focus", title)
    grid(R, 0 if first else 1)
    colors = {"BEN": BUSINESS, "ENS": R.green}
    openings = 0
    for i, (old, new) in enumerate(zip(flatten(before), flatten(after), strict=True)):
        retained = course_code(old) == course_code(new)
        if stage == "vacancies" and not retained:
            openings += 1
            continue
        course = new if stage == "revised" else old
        code = course_code(course)
        emphasis = stage == "discovery" and code == "ENSGATE101"
        card(R, i, course, colors.get(code[:3], NEUTRAL), emphasis=emphasis)
    if stage == "vacancies":
        R.label(152, 642, f"{openings} open slots", 20, R.ink, b=True)
    else:
        legend(R, [("Business and economics", BUSINESS, 1), ("Environmental science", R.green, 1)])


def explore(R, stage):
    title = ("Try three subjects", "Discover a focus in psychology", "Build around psychology")[stage]
    R.paint(R.paper)
    case_heading(R, "Explore", title)
    grid(R)
    colors = {"DIS": R.blue, "MCC": MEDIA, "HCB": COGNITION}
    for i, course in enumerate(flatten(plans()["find"])):
        if stage < 2 and i >= 4:
            break
        prefix = course_code(course)[:3]
        accent = colors.get(prefix, NEUTRAL) if i < 4 or prefix == "HCB" else NEUTRAL
        card(R, i, course, accent, emphasis=stage == 1 and prefix == "HCB")
    legend(R, [("Data Science", R.blue, 1), ("Communication", MEDIA, 1), ("Psychology", COGNITION, 1)])


def investigate(R, stage):
    R.paint(R.paper)
    plan = R.pathway_plans[3]
    case_heading(R, "Investigate", plan["label"])
    grid(R)
    groups = list(investigate_groups())
    styles = {
        code: (color, stage == reveal)
        for _, reveal, _, color, codes in groups if stage >= reveal
        for code in codes
    }
    courses = flatten([semester["courses"] for semester in plan["schedule"]["semesters"]])
    for i, course in enumerate(courses):
        accent, emphasis = styles.get(course_code(course), (NEUTRAL, 0))
        card(R, i, course, accent, emphasis=emphasis)

    left = [52, 52]
    for row, reveal, label, color, _ in groups:
        baseline = (620, 652)[row]
        x = left[row]
        R.font(20, 0, True)
        width = R.ctx.text_extents(label)[4]
        if stage >= reveal:
            if stage == reveal:
                R.rect(x-5, baseline-18, width+28, 25, R.mix(R.paper, color, .22))
            R.rect(x, baseline-13, 13, 13, color)
            R.label(x+19, baseline, label, 20, R.ink, b=True)
        assert x + 19 + width <= 1228, label
        left[row] += width + 39
