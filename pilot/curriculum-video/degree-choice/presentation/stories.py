"""Stable, presenter-controlled layouts for the UCR student examples."""

from student_stories import (
    BUSINESS, COGNITION, MEDIA, NEUTRAL, align_shared_courses, card, case_heading,
    course_code, flatten, grid, legend, plans,
)


# Use UCR track names, including tracks supported by the gateway courses.
# The research-methods gateway and Personal & Professional Development stay neutral.
INVESTIGATE_ROWS = (
    (
        ("Environmental Studies", "#26776A", ("ENSENVI112", "ENSENVI211"), 1),
        ("Sustainability", "#387F8F", ("ENSGATE101", "ENSSUST111"), 1),
        ("Delta Challenges", "#5D7542", ("ENSDELT111", "ENSDELT211"), 1),
        ("Economics", BUSINESS, ("BENECON111", "BENECON314", "BENECON311", "BENECON211", "BENECON312"), 2),
        ("Mathematics", "#555E91", ("DISGATE102", "DISMATH314"), 2),
        ("Psychology", COGNITION, ("HCBPSYC211",), 2),
    ),
    (
        ("Philosophy", "#82609A", ("GOSPHIL111", "GOSPHIL212", "GOSPHIL313"), 3),
        ("Law", "#784056", ("GOSGATE102",), 3),
        ("Political Science", "#A64E3D", ("GOSPOLI111", "GOSPOLI312"), 3),
        ("Sociology", "#927624", ("GOSSOCI215",), 4),
        ("Communication", "#A14F76", ("MCCCOMM212",), 4),
    ),
)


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
    styles = {
        code: (color, stage == reveal)
        for row in INVESTIGATE_ROWS
        for _, color, codes, reveal in row if stage >= reveal
        for code in codes
    }
    courses = flatten([semester["courses"] for semester in plan["schedule"]["semesters"]])
    for i, course in enumerate(courses):
        accent, emphasis = styles.get(course_code(course), (NEUTRAL, 0))
        card(R, i, course, accent, emphasis=emphasis)

    for baseline, row in zip((620, 652), INVESTIGATE_ROWS, strict=True):
        x = 152
        for label, color, _, reveal in row:
            R.font(18, 0, True)
            width = R.ctx.text_extents(label)[4]
            if stage >= reveal:
                if stage == reveal:
                    R.rect(x-5, baseline-18, width+28, 25, R.mix(R.paper, color, .22))
                R.rect(x, baseline-13, 13, 13, color)
                R.label(x+19, baseline, label, 18, R.ink, b=True)
            x += width + 35
        assert x - 16 <= 1228, (baseline, x)
