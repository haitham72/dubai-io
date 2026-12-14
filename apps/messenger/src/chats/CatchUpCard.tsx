import type { CatchUpResult } from "../api";
import s from "./messenger.module.css";

export function CatchUpCard({
  result,
  onSelectMessage,
}: {
  result: CatchUpResult;
  onSelectMessage?: (messageId: string) => void;
}) {
  return (
    <div className={`${s.ai} ${s.wide}`} data-testid="thread-catchup-card">
      <span className={s.mark}>Thread Catch-Up</span>
      {result.notice && !result.lines.length && <p>{result.notice}</p>}
      {result.lines.length > 0 && (
        <ul style={{ margin: 0, paddingLeft: 18 }}>
          {result.lines.map((line, i) => (
            <li key={line.message_id ?? `no-ev-${i}`} style={{ marginBottom: 4 }}>
              <span>{line.has_evidence ? line.text : "No evidence"}</span>{" "}
              {line.has_evidence && line.message_id ? (
                onSelectMessage ? (
                  <button
                    type="button"
                    className={s.link}
                    onClick={() => onSelectMessage(line.message_id!)}
                  >
                    #{line.seq ?? line.message_id.slice(0, 6)}
                  </button>
                ) : (
                  <a href={`#msg-${line.message_id}`} className={s.link}>
                    #{line.seq ?? line.message_id.slice(0, 6)}
                  </a>
                )
              ) : (
                <span className={s.muted}>(No evidence)</span>
              )}
            </li>
          ))}
        </ul>
      )}
      <span className={s.foot}>
        <span>{result.message_count} messages · no auto-decisions</span>
        <span className={s.time}>{result.as_of.slice(0, 10)}</span>
      </span>
    </div>
  );
}
