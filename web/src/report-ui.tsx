import { useState, type ReactNode } from "react";
import { ScanLine, ZoomIn } from "lucide-react";
import { type Interval, ci } from "./data";
export function Section({
  title,
  sub,
  actions,
  children,
}: {
  title: string;
  sub?: ReactNode;
  actions?: ReactNode;
  children: ReactNode;
}) {
  return (
    <section className="panel report">
      <div className="panelHead">
        <h2>{title}</h2>
        {actions}
      </div>
      {sub && <p className="desc">{sub}</p>}
      {children}
    </section>
  );
}
export function Note({
  children,
  warn = false,
}: {
  children: ReactNode;
  warn?: boolean;
}) {
  return <div className={warn ? "explain warn" : "explain"}>{children}</div>;
}
export function Grid({
  name,
  cols,
  rows,
}: {
  name: string;
  cols: string[];
  rows: ReactNode[][];
}) {
  return (
    <div tabIndex={0} className="sheet" role="region" aria-label={name}>
      <table aria-label={name}>
        <thead>
          <tr>
            {cols.map((c) => (
              <th scope="col" key={c}>
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              <th scope="row">{r[0]}</th>
              {r.slice(1).map((v, j) => (
                <td key={j}>
                  {v ?? <span className="missing">Unavailable</span>}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function Select({
  name,
  value,
  choices,
  change,
}: {
  name: string;
  value: string;
  choices: string[];
  change: (v: string) => void;
}) {
  return (
    <label className="select">
      {name}
      <select value={value} onChange={(e) => change(e.target.value)}>
        {choices.map((c) => (
          <option key={c}>{c}</option>
        ))}
      </select>
    </label>
  );
}
export function RangePlot({
  rows,
  domain,
  full,
  unit = "",
  decimals = 3,
  title,
  legend,
}: {
  rows: { label: string; detail: string; points: Interval[] }[];
  domain: [number, number];
  full?: [number, number];
  unit?: string;
  decimals?: number;
  title: string;
  legend?: string[];
}) {
  const [all, set] = useState(false);
  const [min, max] = all && full ? full : domain;
  const pos = (x: number) => (100 * (x - min)) / (max - min) + "%";
  const fmt = (x: number) => x.toFixed(decimals) + unit;
  return (
    <div className="rangePlot">
      <div className="flex flex-wrap items-center justify-between gap-2 plotCaption">
        <div className="flex flex-wrap gap-4">
          {legend?.map((s, i) => (
            <span key={s}>
              <i className={i ? "point alt" : "point"} />
              {s}
            </span>
          ))}
          <span>
            <i className="interval" />
            95% CI
          </span>
        </div>
        {full && (
          <button onClick={() => set(!all)}>
            {all ? <ZoomIn /> : <ScanLine />}
            {all ? "Zoom to results" : "Show full scale"}
          </button>
        )}
      </div>
      <div className="rangeRow axis">
        <span>{full && !all ? "Zoomed scale" : title}</span>
        <div className="relative">
          {[0, 1, 2, 3, 4].map((i) => (
            <span key={i} style={{ left: i * 25 + "%" }}>
              {+(min + (i * (max - min)) / 4).toFixed(3)}
              {unit}
            </span>
          ))}
        </div>
        <span>
          <span className="rangeHeading">{title} · </span>95% CI
        </span>
      </div>
      {rows.map((r) => (
        <div className="rangeRow rangeData" key={r.label}>
          <div>
            {r.label}
            <small>{r.detail}</small>
          </div>
          <div
            className={min < 0 ? "scale changes" : "scale"}
            aria-hidden="true"
          >
            {r.points.map((p, i) => (
              <span
                className={i ? "series alt" : "series"}
                key={i}
                style={{ top: ((i + 1) * 100) / (r.points.length + 1) + "%" }}
              >
                <span
                  className="interval"
                  style={{
                    left: pos(p.lower),
                    width: ((p.upper - p.lower) * 100) / (max - min) + "%",
                  }}
                />
                <span className="point" style={{ left: pos(p.value) }} />
              </span>
            ))}
          </div>
          <div>
            {r.points.map((p, i) => (
              <div key={i} className={i ? "valueLine alt" : "valueLine"}>
                {legend && <span className="sr-only">{legend[i]} </span>}
                <b>{fmt(p.value)}</b>
                <small>
                  {ci(p, decimals)}
                  {unit}
                </small>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
