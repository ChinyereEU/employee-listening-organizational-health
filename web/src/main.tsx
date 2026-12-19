import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  UsersRound,
  ChartPie,
  HeartHandshake,
  ThumbsUp,
  Building2,
  ChevronRight,
  Lightbulb,
  ArrowUpRight,
} from "lucide-react";
import {
  pages,
  readPage,
  dates,
  waves,
  pct,
  number,
  signed,
  uncertain,
  ci,
  type Wave,
} from "./data";
import { Nav, Switch, Footer, type Open, type Panel } from "./ui";
import { Details } from "./details";
import { Experience, Participation } from "./charts";
import { People, Trends, Retention } from "./quantitative";
import { Feedback, Measurement, Governance } from "./research";
import "./style.css";
import "./reports.css";

function Summary({ wave, open }: { wave: Wave; open: Open }) {
  const { total, intent } = wave;
  const start = waves[0].total;
  const metrics = [
    {
      name: "Response rate",
      icon: ChartPie,
      value: pct(total.rate, 2),
      note: number(total.invited) + " invitations",
      delta: signed(total.rate - start.rate) + " pp",
      target: "Response rate" as const,
    },
    {
      name: "Usable responses",
      icon: UsersRound,
      value: number(total.usable),
      note: "Survey submissions",
      delta: signed(total.usable - start.usable, 0),
      target: "Usable responses" as const,
    },
    {
      name: "Intent to stay",
      icon: HeartHandshake,
      value: (
        <>
          {intent.mean.value.toFixed(2)}
          <em> / 5</em>
        </>
      ),
      note: number(intent.n) + " valid scores",
      delta: intent.change && signed(intent.change.mean.value, 3),
      target: intent,
    },
    {
      name: "Favorable intent",
      icon: ThumbsUp,
      value: pct(intent.favorable.value),
      note: "Score of 4 or higher",
      delta: intent.change && signed(intent.change.favorable.value, 1) + " pp",
      target: intent,
    },
  ];
  return (
    <section
      aria-label="Survey summary"
      className="summary grid grid-cols-2 lg:grid-cols-4"
    >
      {metrics.map(({ name, icon: Icon, value, note, delta, target }) => (
        <button key={name} onClick={() => open(target)}>
          <span className="metricLabel">
            <Icon />
            {name}
            <ArrowUpRight className="more" />
          </span>
          <span className="metricValue">
            {value}
            {intent.change && <small>{delta}</small>}
          </span>
          <span className="note">{note}</span>
        </button>
      ))}
    </section>
  );
}

function Findings({ wave, open }: { wave: Wave; open: Open }) {
  const sorted = [...wave.departments].sort((a, b) => a.rate - b.rate);
  const low = sorted[0],
    high = sorted.at(-1)!;
  const { intent } = wave;
  const diff = intent.change?.mean;
  return (
    <section className="insights">
      <div className="flex items-center gap-2">
        <Lightbulb />
        <h2>Key findings</h2>
      </div>
      <div className="findings grid md:grid-cols-2">
        <button onClick={() => open("Participation details")}>
          <b>
            Department response rates span {(high.rate - low.rate).toFixed(1)}{" "}
            percentage points <ChevronRight />
          </b>
          <span>
            {high.label} had the highest response rate ({pct(high.rate)}), and{" "}
            {low.label} had the lowest ({pct(low.rate)}).
          </span>
        </button>
        <button onClick={() => open(intent)}>
          <b>
            {diff && uncertain(diff)
              ? "Change in intent to stay remains uncertain"
              : "Intent to stay in " + wave.wave}{" "}
            <ChevronRight />
          </b>
          <span>
            {diff
              ? "Mean intent to stay changed by " +
                signed(diff.value, 3) +
                " points. The 95% interval (" +
                signed(diff.lower, 3) +
                " to " +
                signed(diff.upper, 3) +
                ") " +
                (uncertain(diff) ? "includes" : "excludes") +
                " zero."
              : "Mean intent was " +
                intent.mean.value.toFixed(2) +
                " out of 5 (95% CI " +
                ci(intent.mean) +
                "). This wave establishes the baseline."}
          </span>
        </button>
      </div>
    </section>
  );
}
function App() {
  const [index, select] = useState(1);
  const [panel, setPanel] = useState<Panel | null>(null);
  const wave = waves[index];
  const [page, go] = useState(readPage);
  useEffect(() => {
    function follow() {
      go(readPage());
      setPanel(null);
      window.scrollTo(0, 0);
      document.querySelector("main")?.focus({ preventScroll: true });
    }
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, []);
  useEffect(() => {
    document.title = pages[page] + " · Meridian Employee Listening";
  }, [page]);
  const single = ["overview", "experience", "measurement"].includes(page);

  return (
    <div id="overview">
      <Nav page={page} open={setPanel} />
      <main className="wrap" tabIndex={-1}>
        <div className="pageHead flex justify-between gap-4">
          <div>
            <h1>{pages[page]}</h1>
            <div className="context flex items-center gap-2">
              <Building2 />
              {single ? "Organization-wide" : "Two survey waves"}
              <span>·</span>Synthetic survey data
            </div>
          </div>
          {single ? (
            <div className="period">
              <Switch
                label="Survey wave"
                value={index}
                items={waves.map((w, i) => w.wave + " · " + dates[i])}
                onChange={select}
              />
              <div aria-live="polite">
                {index
                  ? page === "overview"
                    ? "Changes vs Wave 1"
                    : "Second survey wave"
                  : "Wave 1 · Baseline"}
              </div>
            </div>
          ) : (
            <div className="bothDates">
              {dates.map((date, i) => (
                <span key={date}>
                  {waves[i].wave} · {date}
                </span>
              ))}
            </div>
          )}
        </div>
        {page === "overview" && (
          <>
            <Summary wave={wave} open={setPanel} />
            <div className="workspace grid">
              <Experience key={index} wave={wave} open={setPanel} />
              <Participation wave={wave} open={setPanel} />
            </div>
            <Findings wave={wave} open={setPanel} />
            <div className="qualification">
              pp = percentage points. Intent measures willingness to stay.
              Actual turnover was not tracked.{" "}
              <button onClick={() => setPanel("Methodology")}>
                How to read these results <ChevronRight />
              </button>
            </div>
          </>
        )}
        {page === "experience" && <People wave={wave} open={setPanel} />}
        {page === "trends" && <Trends />}
        {page === "retention" && <Retention />}
        {page === "feedback" && <Feedback />}
        {page === "measurement" && <Measurement wave={wave} />}
        {page === "governance" && <Governance />}
      </main>
      <Footer open={setPanel} />
      {panel && (
        <Details panel={panel} wave={wave} close={() => setPanel(null)} />
      )}
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
