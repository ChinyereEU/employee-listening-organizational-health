import release from "./generated/overview.json";
export const waves = release;
export type Wave = (typeof waves)[number];
export type Score = Wave["intent"];
export type Interval = Score["mean"];
export type Rate = Wave["total"];
export const number = (x: number) => x.toLocaleString("en-US");
export const pct = (x: number, d = 1) => x.toFixed(d) + "%";
export const signed = (x: number, d = 2) =>
  (x > 0 ? "+" : x < 0 ? "−" : "") + Math.abs(x).toFixed(d);
export const ci = (i: Interval, d = 2) =>
  i.lower.toFixed(d) + " – " + i.upper.toFixed(d);
export const uncertain = (i: Interval) => i.lower <= 0 && i.upper >= 0;
export const author = "Chinyere E. Ugwuanyi";
export const github =
  "https://github.com/ChinyereEU/employee-listening-organizational-health";
export const linkedin = "https://www.linkedin.com/in/chinyere-ugwuanyi";

// Survey dates from scripts/02_generate_survey_population.R, checked at test time.
export const dates = ["Oct 15, 2025", "Apr 15, 2026"];
export const pages = {
  overview: "Executive overview",
  experience: "Employee experience",
  trends: "Longitudinal trends",
  retention: "Retention insights",
  feedback: "AI feedback analysis",
  measurement: "Research & measurement",
  governance: "Data privacy & governance",
};
export type Page = keyof typeof pages;
export const routes = Object.keys(pages) as Page[];
export const readPage = () =>
  routes.find((k) => location.hash === "#" + k) ?? "overview";
