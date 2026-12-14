import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { DEMO_SESSIONS, demoBridge, type DesktopBridge, type SendSessionsReceipt } from "../../renderer/src/ipc/bridge";
import { SessionHistoryPanel } from "../../renderer/src/panels/SessionHistoryPanel";

/**
 * Ingest receipt fixture. Mirrors the server's POST /api/ingest/desktop/agent_sessions
 * commit ({records_added, records_already_seen} measured values) after the main
 * process unwraps it. Synthetic ids only; nothing here touches real sessions.
 */
const RECEIPT: SendSessionsReceipt = { sent: 1, records_added: 1 };

function bridge(receipt: SendSessionsReceipt | Error = RECEIPT): DesktopBridge {
  const base = demoBridge();
  const sendSessions =
    receipt instanceof Error ? vi.fn(async () => { throw receipt; }) : vi.fn(async () => receipt);
  return {
    ...base,
    scanSessions: vi.fn(base.scanSessions),
    resumeCommand: vi.fn(base.resumeCommand),
    sendSessions,
  };
}

function selectTypography() {
  fireEvent.click(screen.getByLabelText(/Interface typography notes/));
}

function consentAndConfirm() {
  fireEvent.click(screen.getByTestId("session-consent"));
  fireEvent.click(screen.getByTestId("send-confirm"));
}

describe("Session history", () => {
  beforeEach(() => {
    Object.assign(navigator, { clipboard: { writeText: vi.fn(async () => undefined) } });
  });

  it("filters, searches, and pages without scanning before opt-in", async () => {
    const api = bridge();
    render(<SessionHistoryPanel bridge={api} sessions={DEMO_SESSIONS} pageSize={1} />);
    expect(api.scanSessions).not.toHaveBeenCalled();
    expect(screen.getByTestId("scan-sessions")).toBeDisabled();

    fireEvent.change(screen.getByTestId("session-search"), { target: { value: "shorebirds" } });
    expect(screen.getByText("Coastal birds reading list")).toBeTruthy();
    expect(screen.queryByText("Interface typography notes")).toBeNull();

    fireEvent.change(screen.getByTestId("session-search"), { target: { value: "" } });
    fireEvent.change(screen.getByTestId("agent-filter"), { target: { value: "codex" } });
    expect(screen.getByText("Coastal birds reading list")).toBeTruthy();
    expect(screen.queryByText("Morning layout pass")).toBeNull();

    fireEvent.change(screen.getByTestId("agent-filter"), { target: { value: "all" } });
    fireEvent.click(screen.getByTestId("page-next"));
    expect(screen.getByTestId("page-label").textContent).toMatch(/Page 2/);
    expect(screen.getAllByRole("listitem")).toHaveLength(1);

    fireEvent.click(screen.getByTestId("session-consent"));
    fireEvent.click(screen.getByTestId("scan-sessions"));
    expect(api.scanSessions).toHaveBeenCalledTimes(1);
  });

  it("copies a safe resume command", async () => {
    const api = bridge();
    render(<SessionHistoryPanel bridge={api} sessions={DEMO_SESSIONS} pageSize={10} />);
    fireEvent.click(screen.getByTestId("copy-sess-typography"));
    expect(api.resumeCommand).toHaveBeenCalledWith({
      agentTool: "claude-code",
      sessionId: "sess-typography",
      cwd: "C:\\demo\\raseef",
    });
    expect(await screen.findByTestId("copied-command")).toHaveTextContent("claude --resume sess-typography");
    expect(api.sendSessions).not.toHaveBeenCalled();
  });

  it("submits the selected ids and shows Sent only after the ingest receipt", async () => {
    let resolveReceipt!: (value: SendSessionsReceipt) => void;
    const pending = new Promise<SendSessionsReceipt>((resolve) => { resolveReceipt = resolve; });
    const base = demoBridge();
    const api: DesktopBridge = {
      ...base,
      scanSessions: vi.fn(base.scanSessions),
      resumeCommand: vi.fn(base.resumeCommand),
      sendSessions: vi.fn(() => pending),
    };
    render(<SessionHistoryPanel bridge={api} sessions={DEMO_SESSIONS} pageSize={10} />);
    selectTypography();
    expect(screen.getByTestId("send-selected")).toBeDisabled();
    consentAndConfirm();
    fireEvent.click(screen.getByTestId("send-selected"));

    expect(api.sendSessions).toHaveBeenCalledTimes(1);
    expect(api.sendSessions).toHaveBeenCalledWith({ ids: ["sess-typography"] });
    expect(api.scanSessions).not.toHaveBeenCalled();
    expect(screen.queryByTestId("session-notice")).toBeNull();

    resolveReceipt({ sent: 1, records_added: 1 });
    expect(await screen.findByTestId("session-notice")).toHaveTextContent("Sent 1 selected sessions");
  });

  it("shows no Sent when the ingest receipt never arrives", async () => {
    const api = bridge(new Error("Server error. Nothing was imported."));
    render(<SessionHistoryPanel bridge={api} sessions={DEMO_SESSIONS} pageSize={10} />);
    selectTypography();
    consentAndConfirm();
    fireEvent.click(screen.getByTestId("send-selected"));

    expect(api.sendSessions).toHaveBeenCalledWith({ ids: ["sess-typography"] });
    const notice = await screen.findByTestId("session-notice");
    expect(notice.textContent).not.toMatch(/Sent \d+ selected/);
    expect(notice).toHaveTextContent("Nothing was stored");
  });

  it("keeps Send off with an empty selection and submits nothing", async () => {
    const api = bridge();
    render(<SessionHistoryPanel bridge={api} sessions={DEMO_SESSIONS} pageSize={10} />);
    consentAndConfirm();
    expect(screen.getByTestId("send-selected")).toBeDisabled();
    expect(api.sendSessions).not.toHaveBeenCalled();
    expect(screen.queryByTestId("session-notice")).toBeNull();
  });
});
