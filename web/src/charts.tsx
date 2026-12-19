import { useState } from "react";
import { ArrowDownWideNarrow, Table2, ScanLine, ZoomIn } from "lucide-react";
import {
  BarChart,
  Bar,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Cell,
} from "recharts";
import { number, ci, pct, signed, waves, uncertain, type Wave } from "./data";
import { Switch, type Open } from "./ui";

type Props = { wave: Wave; open: Open };
export function Experience({ wave, open }: Props) {
  const [mode, setMode] = useState(0);
  const [full, setFull] = useState(false);
  const changing = mode === 2;
  const options = ["Mean", "Favorable"];
  if (wave.intent.change) options.push("Change");
  const [lo, hi] = changing
    ? full
      ? [-4, 4]
      : [-0.16, 0.16]
    : mode
      ? full
        ? [0, 100]
        : [15, 35]
      : full
        ? [1, 5]
        : [2.8, 3.2];
  const pos = (n: number) => (100 * (n - lo)) / (hi - lo) + "%";
  return (
    <section className="panel experience" aria-label="Employee experience">
      <div className="panelHead">
        <h2>Employee experience</h2>
        <Switch
          label="Experience measure"
          items={options}
          value={mode}
          onChange={setMode}
        />
      </div>
      <div className="legend flex items-center gap-4">
        <span>
          <i className="point" />
          {changing
            ? "Mean change · Wave 2 − Wave 1"
            : mode
              ? "Score ≥ 4"
              : "Mean on 1–5 scale"}
        </span>
        <span>
          <i className="interval" />
          95% CI
        </span>
      </div>
      <div className="expGrid axis" aria-hidden="true">
        <span>{full ? "Full scale" : "Zoomed scale"}</span>
        <div className="relative">
          {[0, 1, 2, 3, 4].map((i) => (
            <span key={i} style={{ left: i * 25 + "%" }}>
              {changing
                ? i === 2
                  ? "0"
                  : signed(lo + ((hi - lo) * i) / 4)
                : (lo + ((hi - lo) * i) / 4).toFixed(mode || full ? 0 : 1)}
              {mode === 1 ? "%" : ""}
            </span>
          ))}
        </div>
        <span>{options[mode]}</span>
      </div>
      {wave.dimensions.map((r, j) => {
        const m = changing ? r.change!.mean : mode ? r.favorable : r.mean;
        return (
          <button
            key={r.label}
            className="expGrid measure chartRow"
            onClick={() => open(r)}
          >
            <span>
              {r.label}
              <small>
                n = {changing ? number(waves[0].dimensions[j].n) + " / " : ""}
                {number(r.n)}
              </small>
            </span>
            <span
              className={changing ? "scale changes" : "scale"}
              aria-hidden="true"
            >
              <span
                className="interval"
                style={{
                  left: pos(m.lower),
                  width: (100 * (m.upper - m.lower)) / (hi - lo) + "%",
                }}
              />
              <span className="point" style={{ left: pos(m.value) }} />
            </span>
            <strong>
              {changing
                ? signed(m.value, 3)
                : mode
                  ? pct(m.value)
                  : m.value.toFixed(2)}
            </strong>
            <span className="tip">
              {r.label} · 95% CI {ci(m, changing ? 3 : mode ? 1 : 2)}
              {mode === 1 ? "%" : ""}
            </span>
          </button>
        );
      })}
      <div className="panelFoot">
        <span>All fully reportable</span>
        {changing && (
          <span>
            {wave.dimensions.every((r) => uncertain(r.change!.mean))
              ? "All intervals include zero"
              : "Zero = no change"}
          </span>
        )}
        <button onClick={() => setFull(!full)}>
          {full ? <ZoomIn /> : <ScanLine />}
          {full ? "Zoom to results" : "Show full scale"}
        </button>
      </div>
    </section>
  );
}
export function Participation({ wave, open }: Props) {
  const [sort, setSort] = useState("Highest rate");
  const [active, setActive] = useState("");
  const rows = [...wave.departments].sort((a, b) =>
    sort === "Department A–Z"
      ? a.label.localeCompare(b.label)
      : sort === "Highest rate"
        ? b.rate - a.rate
        : a.rate - b.rate,
  );
  return (
    <section
      className="panel participation"
      aria-label="Department participation"
    >
      <div className="panelHead">
        <h2>Department participation</h2>
        <label className="sort">
          <ArrowDownWideNarrow />
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            aria-label="Sort departments"
          >
            {["Highest rate", "Lowest rate", "Department A–Z"].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        </label>
      </div>
      <div className="legend flex gap-4">
        <span>
          <i className="barKey" />
          Response rate
        </span>
        <span>
          <i className="refKey" />
          Meridian {pct(wave.total.rate, 2)}
        </span>
      </div>
      <div className="percentAxis" aria-hidden="true">
        {[0, 25, 50, 75, 100].map((n) => (
          <span key={n}>{n}%</span>
        ))}
      </div>
      <div className="bars">
        <div className="plot" aria-hidden="true">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              layout="vertical"
              data={rows.map(({ label, rate }) => ({ label, rate }))}
              margin={{ top: 0, bottom: 0, left: 0, right: 0 }}
              accessibilityLayer={false}
            >
              <XAxis type="number" domain={[0, 100]} hide />
              <YAxis type="category" dataKey="label" hide />
              <Bar
                dataKey="rate"
                barSize={10}
                fill="var(--series)"
                radius={3}
                background={{ fill: "var(--track)", radius: 3 }}
                isAnimationActive={false}
              >
                {rows.map((r) => (
                  <Cell
                    key={r.label}
                    fill={active === r.label ? "var(--brand)" : "var(--series)"}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          <div className="benchmark" style={{ left: wave.total.rate + "%" }} />
        </div>
        {rows.map((r) => (
          <button
            className="dept chartRow"
            key={r.label}
            onClick={() => open(r)}
            onMouseEnter={() => setActive(r.label)}
            onMouseLeave={() => setActive("")}
            onFocus={() => setActive(r.label)}
            onBlur={() => setActive("")}
          >
            <span>{r.label}</span>
            <strong>{pct(r.rate)}</strong>
            <span className="tip">
              {number(r.usable)} usable of {number(r.invited)} invited ·{" "}
              {pct(r.rate, 2)}
            </span>
          </button>
        ))}
      </div>
      <div className="panelFoot">
        <span>All fully reportable</span>
        <button onClick={() => open("Participation details")}>
          <Table2 />
          View counts
        </button>
      </div>
    </section>
  );
}
