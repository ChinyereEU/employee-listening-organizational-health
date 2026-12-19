"""Version 2 authoring rules. A row is a distinct scenario family, not a split feature."""
import random

THEMES = ("engagement", "manager_effectiveness", "psychological_safety",
          "growth_development", "workload_sustainability", "belonging", "other")
TONES = ("positive", "negative", "neutral", "mixed")
SEED = 20261218
# Positive, negative, non-evaluative. No sentence IDs are inserted in text.
BANK = [
"""my work feels meaningful|the work feels pointless|could we talk about the purpose of this work
my manager gives me useful feedback|my manager never follows up|can we schedule manager check-ins
I feel safe raising concerns|I'm afraid to speak up|how are concerns raised here
training has helped me grow|I can't see a path to promotion|could we map out career paths
my workload is manageable|the workload is exhausting|what is the plan for balancing workloads
I feel included in the team|I feel left out by the team|could we try a team welcome lunch
the new parking spaces are great|the parking fees are frustrating|where can I renew my parking pass""",
"""I'm proud of the impact I make|I've lost interest in my tasks|can we see how our tasks connect to the mission
my supervisor makes time to listen|my supervisor keeps changing expectations|I'd like a list of my supervisor's priorities
I can admit mistakes without fear|people get blamed for pointing out errors|is there a way to report mistakes privately
I'm learning useful skills|there's no time for learning|which courses count toward development
deadlines leave enough room to breathe|I'm working late to meet deadlines|could we review deadlines on Mondays
colleagues make me feel welcome|everyone has a circle except me|how do new colleagues meet each other
the benefits portal is easy to use|the payroll site is a mess|when does benefits enrollment start""",
"""I enjoy contributing to our goals|I struggle to stay motivated|what motivates people in this role
my lead sets clear expectations|I get conflicting feedback from my lead|could my lead send a written recap
it's easy to challenge decisions here|disagreeing feels risky|can we collect dissenting opinions anonymously
mentoring has opened career options|my development has stalled|how do I find a mentor
I have enough time to finish my work|I barely have time for breaks|how many projects should run at once
I belong here even when I'm different|I'm excluded from social events|could we rotate the hosts for team events
the office shuttle is reliable|the shuttle is always late|could we post the shuttle timetable""",
"""I find real meaning in what I do|my job doesn't hold my attention|could we discuss what makes a job rewarding
my boss is great at explaining priorities|my boss ignores requests for guidance|what should I bring to my one-on-one
I feel heard when I question a decision|I keep quiet for fear of backlash|could we take questions without names
the new courses support my career goals|I see no room for advancement|when are the next training sessions
the pace of work is comfortable|long hours are wearing me out|could we compare hours across shifts
I feel at home with my coworkers|I still feel like an outsider|do we have a buddy program for new hires
the cafeteria has improved|the lunch options are terrible|what time does the cafe open""",
"""seeing the results keeps me motivated|I'm losing enthusiasm for the work|could we hear more about the impact of our projects
my manager's guidance has been helpful|our manager cancels every check-in|would a weekly meeting with my manager be possible
I can flag risks without getting blamed|speaking up about risks scares me|who handles concerns raised in meetings
I've gained skills through coaching|my chances of promotion feel slim|could we publish the criteria for advancement
our workload finally feels reasonable|back-to-back deadlines leave me drained|can we list the work due this week
the team goes out of its way to include me|I'm left out of informal team chats|could we introduce everyone at the next social
I appreciate the new commuter benefit|the printer jams constantly|is there a place to store bikes""",
"""the mission gives my work purpose|my daily tasks feel meaningless|how does my role contribute to our goals
I appreciate the feedback from my supervisor|my team lead offers little support|can I have regular updates from my supervisor
I'm comfortable admitting an error|I worry about retaliation if I disagree|is anonymous feedback an option
the mentoring program helps me develop|I can't get access to training|can we set aside a day to learn new skills
the new schedule gives me time for breaks|overtime is taking over my evenings|how do we estimate capacity before accepting work
I feel welcome at team gatherings|I don't feel I belong in this group|could we host a get-to-know-you session
the new laptops are excellent|the expense system is painful to use|when are travel expenses paid"""
]
BANK = [[line.split("|") for line in block.splitlines()] for block in BANK]
LEADS = [
    ("on this project", "since the last review", "most weeks"),
    ("in my current role", "in the past few months", "from what I've seen"),
    ("in our department", "as things stand", "after the recent changes"),
    ("this quarter", "in my experience", "as far as I can tell"),
    ("lately", "on our side", "looking back on the year"),
    ("for me personally", "since the reorganization", "at the moment"),
]
FAMILIES = {"train": (0, 1, 2), "dev": (3,), "test": (4, 5)}


def sentence(text):
    return text[0].upper() + text[1:] + ("?" if text.startswith(
        ("can ", "could ", "what ", "when ", "how ", "where ", "would ", "do ", "is ", "who ", "which ")) else ".")


def generate(survey):
    rng = random.Random(SEED)
    ids = sorted({r["employee_id"] for r in survey})
    rng.shuffle(ids)
    split = {emp: "train" if i < .60*len(ids) else "dev" if i < .75*len(ids) else "test"
             for i, emp in enumerate(ids)}
    rows = []
    for i, r in enumerate(survey):
        emp = r["employee_id"]
        part = split[emp]
        families = FAMILIES[part]
        t = rng.randrange(7)
        topics = [t]
        if t != 6 and rng.random() < .38:
            topics.append(rng.choice([j for j in range(6) if j != t]))
        # Extreme scale scores tilt valence, never determine the topic.
        clauses, tones, sources = [], [], []
        for topic in topics:
            key = THEMES[topic]
            score = float(r[key]) if key != "other" and r[key] not in ("NA", "") else 3
            tilt = .105*(score-3)
            tone = rng.choices(range(3), weights=(.36+tilt, .34-tilt, .30))[0]
            f = rng.choice(families)
            clauses.append(BANK[f][topic][tone])
            tones.append(tone)
            sources.append(f)
        if len(topics) == 1 and tones[0] != 2 and rng.random() < .24:
            tones.append(1-tones[0])
            choices = [j for j in families if j != sources[0]] or families
            f = rng.choice(choices)
            sources.append(f)
            clauses.append(BANK[f][t][tones[-1]])
        if len(clauses) == 2 and 2 not in tones and rng.random() < .65:
            link = rng.choice([" but ", ", although "]) if len(set(tones)) > 1 else " and "
            text = sentence(link.join(clauses))
        else:
            text = " ".join(map(sentence, clauses))
        if rng.random() < .49:
            lead = rng.choice(LEADS[sources[0]])
            text = lead.capitalize()+", "+(text if text.startswith(("I ", "I'")) else text[0].lower()+text[1:])
        if t == 6 and tones == [2] and rng.random() < .30:
            text = ("Hard to tell.", "It depends.", "Nothing specific.", "Too soon to say.",
                               "Still thinking it over.", "Not sure yet.")[sources[0]]
        sentiment = "mixed" if {0,1} <= set(tones) else TONES[min(tones)]
        rows.append(dict(id=f"v2-{i+1}", employee_id=emp, wave=r["survey_wave"],
                         split=part, families="|".join(map(str,sources)), text=text,
                         themes="|".join(THEMES[j] for j in topics), sentiment=sentiment,
                         clause_tones="|".join(TONES[j] for j in tones),
                         provenance="synthetic-v2", synthetic=True))
    return rows
