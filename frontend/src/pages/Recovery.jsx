import { useState } from "react";
import { closeIncident, errorText, markRecoveryApplied } from "../services/api";
import { useLive } from "../live/LiveContext";
import IncidentPicker from "../components/IncidentPicker";
import StatusBadge from "../components/StatusBadge";
import { Empty, ErrorNote, formatTime, words } from "../components/ui";

function Commands({ title, blocks }) {
  return (
    <>
      <strong>{title}</strong>
      <div className="command-grid">
        {blocks.map((block) => (
          <pre className="command-box" key={block.device}>
            {`# ${block.device}\n${block.commands.join("\n")}`}
          </pre>
        ))}
      </div>
    </>
  );
}

export default function Recovery() {
  const { bump } = useLive();
  const [error, setError] = useState("");

  async function run(action) {
    try {
      await action();
      setError("");
    } catch (problem) {
      setError(errorText(problem));
    }
    bump();
  }

  function close(id) {
    if (window.confirm("Close this incident? Do this only after the original fault is repaired and the standby link is shut down again.")) {
      run(() => closeIncident(id));
    }
  }

  return (
    <IncidentPicker
      title="Self-Healing and Recovery"
      description="CityPulse recommends and verifies. It does not configure routers: you type the commands in Packet Tracer."
    >
      {({ incident, recovery }) => {
        const current = [...recovery].reverse().find((r) => r.status !== "superseded");
        const active = incident.status !== "Resolved";
        return (
          <>
            <ErrorNote text={error} />
            <p>Incident status: <StatusBadge status={incident.status} /></p>
            {!current && <Empty>No recovery action for this incident.</Empty>}
            {current && (
              <div className="record">
                <strong>{words(current.action)}{current.link ? `: ${current.link}` : ""}</strong>
                <small>Execution: manual (you) · Stage: {current.status}</small>
                <p>{current.plan.explanation}</p>
                {!!current.plan.will_not_help_if_cause_is?.length && current.link && (
                  <p>This will not help if the real cause is {current.plan.will_not_help_if_cause_is.join(", ")}.</p>
                )}
                {!!current.plan.steps.length && active && <Commands title="Recovery commands" blocks={current.plan.steps} />}

                {current.status === "recommended" && current.link && (
                  <>
                    <p>Press this just before you start typing, so CityPulse can check the result.</p>
                    <button className="primary-button" onClick={() => run(() => markRecoveryApplied(current.id))}>
                      I am applying these commands now
                    </button>
                  </>
                )}
                {current.status === "applied" && (
                  <p className="result-box">
                    Started {formatTime(current.applied_at)}. Waiting for the devices to respond.
                    {current.result && `\nLast check: ${current.result.reason} ${current.result.still_unreachable.join(", ")}`}
                  </p>
                )}
                {current.verified_at && (
                  <p className="success-banner">
                    Verified {formatTime(current.verified_at)}: {current.result?.reason}
                  </p>
                )}
                {!!current.plan.rollback.length && current.status !== "recommended" && (
                  <Commands title="After the original fault is repaired, switch the standby off" blocks={current.plan.rollback} />
                )}
              </div>
            )}
            {incident.status === "Mitigated" && (
              <>
                <p>The network runs on the backup path. The original fault still needs repair.</p>
                <button className="secondary-button" onClick={() => close(incident.id)}>Close incident</button>
              </>
            )}
          </>
        );
      }}
    </IncidentPicker>
  );
}
