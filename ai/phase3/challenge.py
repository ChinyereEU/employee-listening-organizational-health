"""Separate, manually keyed scenario fragments. No access to generator, scores or model."""
# Each row pairs an author-assigned theme with three independent scenarios per tone.
CASES = {
"engagement": [
"seeing a client use my design made my day|I'd choose this line of work again|I look forward to opening my project files",
"I count the minutes until I can log off|it's just a paycheck to me|I go through the motions now",
"what is the bigger picture behind this assignment|could someone share the end user's story|I'm still deciding whether this job suits me",
"I love building things but the rest bores me|I care about the cause yet dread the actual job|launch days excite me and the routine in between feels empty"],
"manager_effectiveness": [
"the person I report to unblocks problems fast|my boss backs up her promises|my supervisor's notes made the next steps obvious",
"my boss takes credit for my work|my supervisor vanishes when things go wrong|my direct lead gives me impossible instructions",
"could whoever supervises us send an agenda|will my boss be doing the reviews|I have two reporting lines now",
"my boss listens then does nothing|my supervisor is kind but indecisive|my lead explains the what well and the why poorly"],
"psychological_safety": [
"I can be the lone no vote without consequences|nobody punished me for owning up|even unpopular opinions get a fair hearing",
"the messenger gets shot around here|I bite my tongue when the room agrees|one wrong word and you're on a blacklist",
"could objections go into a sealed box|what happens after someone reports a near miss|is it okay to push back in public",
"my peers welcome debate but questioning policy feels dangerous|honesty is praised until somebody challenges the plan|I can own a slip safely but dread airing doubts"],
"growth_development": [
"shadowing an expert taught me a ton|I can see my next rung on the ladder|the tuition allowance opened doors",
"I've hit a professional ceiling|nobody gets to move up from here|the apprenticeship was a dead end",
"who qualifies for tuition reimbursement|could we swap roles for a day to learn|is certification part of the next grade",
"the workshops are excellent but lead nowhere|I'm gaining expertise yet stuck at this grade|the new rotation is useful but my advancement is frozen"],
"workload_sustainability": [
"the queue is finally under control|I can switch off at five again|two extra hands made the rush bearable",
"I'm buried in tickets|another midnight finish and I'm running on fumes|three people's jobs landed on my desk",
"could we cap simultaneous assignments|how many cases per shift are expected|can we stagger the release dates",
"mornings are calm but afternoons are relentless|the backlog shrank at the cost of our weekends|I get lunch again but still take work home"],
"belonging": [
"people save me a seat now|I can be myself with this crew|my colleagues draw me into the conversation",
"I'm invisible at the lunch table|the cliques shut me out|remote folks like me are an afterthought socially",
"could we pair newcomers with a familiar face|does the social club invite contractors|how are offsite colleagues included",
"people greet me warmly then leave me out of plans|I fit in locally but feel invisible elsewhere|our gatherings are fun but exclude the night crew"],
"other": [
"the coffee upgrade is a win|the new dental cover is generous|the bike racks are handy",
"the lift keeps breaking down|my pay stub is wrong again|the chairs hurt my back",
"could the lights go on earlier|is there a lost property box|I haven't made up my mind",
"the food is tasty but overpriced|the new building looks good yet leaks|the screens are sharp but the keyboards stick"]
}
LABELS = ("positive","negative","neutral","mixed")


def challenge():
    rows = []
    labels = list(CASES)
    for j, (theme, scenarios) in enumerate(CASES.items()):
        for i, group in enumerate(scenarios):
            for k, phrase in enumerate(group.split("|")):
                tags = [theme]
                # One in three experience items combines two same-valence scenarios.
                if k == 2 and j < 6:
                    second = labels[(j+1+i)%6]
                    tags.append(second)
                    phrase += ". Separately, "+CASES[second][i].split("|")[0]
                text = phrase[0].upper()+phrase[1:]+("?" if i == 2 and phrase.split(". ")[-1].lower().startswith(
                    ("what ", "can ", "could ", "how ", "is ", "who ", "will ", "does ","separately, ")) else ".")
                rows.append(dict(id=f"probe-{len(rows)+1}",employee_id="",wave="",split="challenge",
                                 families="probe",text=text,themes="|".join(tags),sentiment=LABELS[i],
                                 clause_tones="",provenance="synthetic-manually-keyed-v1",synthetic=True))
    return rows
