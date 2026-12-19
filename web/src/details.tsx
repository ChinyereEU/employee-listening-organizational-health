import {
  waves,
  dates,
  ci,
  number,
  pct,
  signed,
  author,
  type Wave,
  type Score,
  type Rate,
} from "./data";
import { Modal, Links, type Panel } from "./ui";

function ScoreDetails({ score, wave }: { score: Score; wave: Wave }) {
  const change = score.change;
  return (
    <>
      <p>
        {wave.wave} · {dates[waves.indexOf(wave)]} · {number(score.n)} valid
        scores · Fully reportable
      </p>
      <table>
        <thead>
          <tr>
            <th>Measure</th>
            <th>Estimate</th>
            <th>95% CI</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Mean out of 5</td>
            <td>{score.mean.value.toFixed(3)}</td>
            <td>{ci(score.mean, 3)}</td>
          </tr>
          <tr>
            <td>Favorable</td>
            <td>{pct(score.favorable.value)}</td>
            <td>{ci(score.favorable, 1)}%</td>
          </tr>
        </tbody>
      </table>
      {change ? (
        <>
          <h3>Wave 2 compared with Wave 1</h3>
          <p>
            Mean change of {signed(change.mean.value, 3)} points (95% CI{" "}
            {ci(change.mean, 3)}). Favorability changed by{" "}
            {signed(change.favorable.value)} percentage points (95% CI{" "}
            {ci(change.favorable)}).
          </p>
          <p>
            These comparisons cover the overall wave populations. Intervals
            account for people who responded twice.
          </p>
        </>
      ) : (
        <p>Wave 1 is the baseline. No previous wave is available.</p>
      )}
      <p>
        {score.label === wave.intent.label
          ? "Both intent items are required. Intent is self-reported and does not measure actual turnover."
          : "At least three of four items must be complete."}{" "}
        A composite of at least 4 out of 5 is favorable.
      </p>
    </>
  );
}
function RateDetails({ row, wave }: { row: Rate; wave: Wave }) {
  const previous =
    waves[0].departments.find((r) => r.label === row.label) ?? waves[0].total;
  return (
    <>
      <p>Usable responses as a share of invitations · Fully reportable</p>
      <table>
        <thead>
          <tr>
            <th>Survey</th>
            <th>Invited</th>
            <th>Usable</th>
            <th>Rate</th>
          </tr>
        </thead>
        <tbody>
          {(wave === waves[0] ? [row] : [previous, row]).map((r, i) => (
            <tr key={i}>
              <td>
                {waves[i].wave}
                <br />
                {dates[i]}
              </td>
              <td>{number(r.invited)}</td>
              <td>{number(r.usable)}</td>
              <td>{pct(r.rate, 2)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {wave !== waves[0] && (
        <p>
          Change from Wave 1 was {signed(row.rate - previous.rate)} percentage
          points, with {signed(row.usable - previous.usable, 0)} usable
          responses relative to baseline.
        </p>
      )}
      {row !== wave.total && (
        <p>
          The department’s rate was{" "}
          {Math.abs(row.rate - wave.total.rate).toFixed(2)} percentage points{" "}
          {row.rate > wave.total.rate ? "above" : "below"} Meridian’s{" "}
          {pct(wave.total.rate, 2)} rate.
        </p>
      )}
      <p>
        Participation is descriptive. Changes in who responds may affect the
        composition of the sample.
      </p>
    </>
  );
}
export function Details({
  panel,
  wave,
  close,
}: {
  panel: Panel;
  wave: Wave;
  close: () => void;
}) {
  function body() {
    switch (panel) {
      case "About the project":
        return (
          <>
            <h3>Independent analytics portfolio by {author}</h3>
            <p>
              Meridian Workforce Solutions is a fictional organization. All
              employee records, survey responses and comments are synthetic.
            </p>
            <p>
              This project demonstrates employee listening, survey measurement
              and privacy-conscious organizational reporting. The findings
              illustrate research methods and do not describe an actual
              workforce.
            </p>
            <Links />
          </>
        );
      case "Methodology":
        return (
          <>
            <h3>Participation and scoring</h3>
            <p>
              Usable submissions contain at least 22 of 27 Likert items.
              Experience scores average at least three of four items. Intent to
              stay requires both items. Scores range from 1 to 5. Favorable
              means a composite of 4 or higher.
            </p>
            <h3>Comparisons and uncertainty</h3>
            <p>
              Wave 2 changes compare all valid respondents in each wave. They
              account for repeat respondents and differ from matched-employee
              changes. Differences use unrounded estimates. “pp” means
              percentage points.
            </p>
            <p>
              Mean intervals use t critical values. Favorable shares use Wilson
              intervals. Intervals for changes account for within-employee
              covariance. All are pointwise 95% intervals without adjustment for
              multiple comparisons or nonresponse. An interval spanning zero
              leaves the direction of change uncertain.
            </p>
            <h3>Reporting safeguards</h3>
            <p>
              Fewer than 10 valid respondents requires suppression. Counts of
              10–19 require caution. Related estimates can also be withheld to
              prevent reconstruction. Only approved overall scores and
              participation totals are shown. Departmental experience means are
              withheld.
            </p>
            <h3>Interpretation</h3>
            <p>
              These synthetic waves use revised completion rules. The simulation
              links experience and intent by design, without persistent
              individual traits. Results cannot establish causality or predict
              actual departures.
            </p>
          </>
        );
      case "Participation details":
        return (
          <>
            <p>
              {wave.wave} · {dates[waves.indexOf(wave)]} · All counts fully
              reportable
            </p>
            <table>
              <thead>
                <tr>
                  <th>Department</th>
                  <th>Invited</th>
                  <th>Usable</th>
                  <th>Rate</th>
                </tr>
              </thead>
              <tbody>
                {[...wave.departments, wave.total].map((r) => (
                  <tr key={r.label}>
                    <td>{r.label}</td>
                    <td>{number(r.invited)}</td>
                    <td>{number(r.usable)}</td>
                    <td>{pct(r.rate, 2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        );
      case "Response rate":
      case "Usable responses":
        return <RateDetails row={wave.total} wave={wave} />;
      default:
        return "mean" in panel ? (
          <ScoreDetails score={panel} wave={wave} />
        ) : (
          <RateDetails row={panel} wave={wave} />
        );
    }
  }
  return (
    <Modal
      title={typeof panel === "string" ? panel : panel.label}
      close={close}
    >
      {body()}
    </Modal>
  );
}
