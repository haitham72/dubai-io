/** The one task thread (R3.1b). Read the thread, follow its linked decision, pause/resume/cancel.
 *
 * Rules enforced here:
 * - Rule 1: status, evidence and staged replies only come from the server.
 *   Staged replies (provenance demo_fixture) always render a Demo data pill.
 * - A 409 on any command means the task changed: the thread reloads instead of
 *   overwriting, and the user reviews before retrying.
 * - An ambiguous linked item (UNKNOWN_STATUS) shows "check before resending"
 *   and offers no resend path; this screen never resends on its own.
 */
import React, { useEffect, useRef, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { colors, noShadow, radii, spacing, typography } from "@dubai-io/design-tokens";
import { DemoPill } from "../../components/DemoPill";
import { useApiSettingsOptional } from "../../lib/api-settings";
import { useAuthOptional } from "../../lib/auth";
import {
  loadTaskThread,
  newIdempotencyKey,
  sendTaskCommand,
  type Fetcher,
  type TaskCommandKind,
  type TaskEvent,
  type TaskThread,
} from "./tasksApi";
import { fixtureTaskThread } from "./tasksFixtures";

function eventLabel(event: TaskEvent): string {
  switch (event.kind) {
    case "created":
      return "Created";
    case "edited":
      return event.fields && event.fields.length > 0 ? `Edited ${event.fields.join(", ")}` : "Edited";
    case "paused":
      return "Paused";
    case "resumed":
      return "Resumed";
    case "reopened":
      return "Reopened";
    case "cancelled":
      return "Cancelled";
    case "completed":
      return "Completed";
    case "staged_reply":
      return event.sender ? `Staged reply from ${event.sender}` : "Staged reply";
    case "collection_chosen":
      return "Collection chosen";
    case "check_back_set":
      return "Check-back scheduled";
    case "check_back_cleared":
      return "Check-back cleared";
    default:
      return event.kind;
  }
}

export function TaskThreadScreen({
  taskId: propTaskId,
  apiBaseUrl: propApiBaseUrl,
  sessionToken: propSessionToken,
  demo: propDemo,
  fetchImpl,
  keyFactory,
  onOpenApproval,
  onOpenSettings,
}: {
  taskId?: string;
  apiBaseUrl?: string;
  sessionToken?: string | null;
  demo?: boolean;
  fetchImpl?: Fetcher;
  keyFactory?: () => string;
  onOpenApproval?: (actionId: string) => void;
  onOpenSettings?: () => void;
}) {
  const auth = useAuthOptional();
  const apiSettings = useApiSettingsOptional();

  const taskId = propTaskId ?? "";
  const demo = propDemo ?? auth?.demoMode ?? false;
  const apiBaseUrl = propApiBaseUrl ?? apiSettings?.apiBaseUrl ?? "";
  const sessionToken = propSessionToken !== undefined ? propSessionToken : auth?.session?.sessionToken ?? null;
  const fetcher: Fetcher | undefined = fetchImpl ?? (typeof fetch !== "undefined" ? fetch.bind(globalThis) : undefined);
  const mintKey = keyFactory ?? newIdempotencyKey;

  const [thread, setThread] = useState<TaskThread | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [busyKind, setBusyKind] = useState<TaskCommandKind | null>(null);
  const busyRef = useRef(false);

  async function reload() {
    if (!taskId) {
      setLoading(false);
      setError("No task selected.");
      return;
    }
    if (demo) {
      setThread(fixtureTaskThread);
      setLoading(false);
      setError(null);
      return;
    }
    if (!sessionToken) {
      setLoading(false);
      setError(null);
      return;
    }
    setLoading(true);
    setError(null);
    const res = await loadTaskThread(apiBaseUrl, taskId, { sessionToken, fetcher });
    setLoading(false);
    if (res.ok) {
      setThread(res.thread);
    } else {
      setThread(null);
      setError(res.message);
    }
  }

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      if (!taskId) {
        if (!cancelled) {
          setLoading(false);
          setError("No task selected.");
        }
        return;
      }
      if (demo) {
        if (!cancelled) {
          setThread(fixtureTaskThread);
          setLoading(false);
        }
        return;
      }
      if (!sessionToken) {
        if (!cancelled) setLoading(false);
        return;
      }
      if (!cancelled) {
        setLoading(true);
        setError(null);
      }
      const res = await loadTaskThread(apiBaseUrl, taskId, { sessionToken, fetcher });
      if (cancelled) return;
      setLoading(false);
      if (res.ok) {
        setThread(res.thread);
      } else {
        setThread(null);
        setError(res.message);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [taskId, demo, sessionToken, apiBaseUrl, fetcher]);

  async function onCommand(kind: TaskCommandKind) {
    if (!thread || busyRef.current) return;
    if (demo) {
      setNotice("Demo data — nothing was changed. Leave demo mode to act for real.");
      return;
    }
    busyRef.current = true;
    setBusyKind(kind);
    setNotice(null);
    try {
      const res = await sendTaskCommand(apiBaseUrl, thread.task.id, {
        kind,
        expected_revision: thread.task.revision,
        commandKey: mintKey(),
        sessionToken,
        fetcher,
      });
      if (res.ok) {
        setThread((prev) => (prev ? { ...prev, task: res.task } : prev));
        const reloaded = await loadTaskThread(apiBaseUrl, thread.task.id, { sessionToken, fetcher });
        if (reloaded.ok) setThread(reloaded.thread);
        setNotice(
          kind === "pause" ? "Paused." : kind === "resume" ? "Resumed." : "Cancelled. The history stays readable.",
        );
      } else if (res.changed) {
        setNotice("This task changed since it was shown. Reloaded the latest state — review it before retrying.");
        await reload();
      } else {
        setNotice(res.message);
      }
    } finally {
      busyRef.current = false;
      setBusyKind(null);
    }
  }

  const task = thread?.task ?? null;
  const linked = thread?.linked_item ?? null;
  // Same rule as the server's decision_for(): only a live, approvable source
  // offers Approve; an ambiguous one warns against resending.
  const linkedApprovable = !!linked && linked.status === "AWAITING_APPROVAL" && linked.execution_available;
  const linkedAmbiguous = !!linked && linked.status === "UNKNOWN_STATUS";
  const showDemo = demo || task?.demo === true;

  return (
    <ScrollView contentContainerStyle={styles.page} testID="task-thread-screen">
      <Text style={styles.brand}>Task</Text>
      {showDemo ? <DemoPill /> : null}

      {!demo && !sessionToken ? (
        <View style={styles.card} testID="task-signin">
          <Text style={styles.cardTitle}>Sign in required</Text>
          <Text style={styles.body}>Sign in on Connect to open your tasks.</Text>
          {onOpenSettings ? (
            <Pressable
              accessibilityRole="button"
              onPress={onOpenSettings}
              style={styles.button}
              testID="task-open-connect"
            >
              <Text style={styles.buttonText}>Open Connect</Text>
            </Pressable>
          ) : null}
        </View>
      ) : loading ? (
        <Text style={styles.body}>Loading task…</Text>
      ) : error ? (
        <View style={styles.card}>
          <Text style={styles.cardTitle}>Task unavailable</Text>
          <Text style={styles.body}>{error}</Text>
          <Pressable accessibilityRole="button" onPress={() => void reload()} style={styles.button} testID="task-retry">
            <Text style={styles.buttonText}>Retry</Text>
          </Pressable>
        </View>
      ) : task ? (
        <>
          <View style={styles.card}>
            <Text style={styles.cardTitle}>{task.outcome}</Text>
            <Text style={styles.meta}>
              status: {task.status} · revision {task.revision}
              {task.due_state ? ` · ${task.due_state}` : ""}
              {task.as_of ? ` · as of ${task.as_of}` : ""}
            </Text>
            {task.next_step ? <Text style={styles.body}>Next: {task.next_step}</Text> : null}
            {task.details ? <Text style={styles.body}>{task.details}</Text> : null}
            {task.result ? (
              <Text style={styles.body} testID="task-result">
                Result: {task.result.text} ({task.result.provenance})
              </Text>
            ) : null}

            {task.status === "WAITING_USER" ? (
              <View style={styles.commandRow}>
                <Pressable
                  accessibilityRole="button"
                  onPress={() => void onCommand("pause")}
                  disabled={busyKind !== null}
                  accessibilityState={{ disabled: busyKind !== null }}
                  style={styles.button}
                  testID="task-pause"
                >
                  <Text style={styles.buttonText}>{busyKind === "pause" ? "Pausing…" : "Pause"}</Text>
                </Pressable>
                <Pressable
                  accessibilityRole="button"
                  onPress={() => void onCommand("cancel")}
                  disabled={busyKind !== null}
                  accessibilityState={{ disabled: busyKind !== null }}
                  style={styles.button}
                  testID="task-cancel"
                >
                  <Text style={styles.buttonText}>{busyKind === "cancel" ? "Cancelling…" : "Cancel"}</Text>
                </Pressable>
              </View>
            ) : null}
            {task.status === "PAUSED" ? (
              <View style={styles.commandRow}>
                <Pressable
                  accessibilityRole="button"
                  onPress={() => void onCommand("resume")}
                  disabled={busyKind !== null}
                  accessibilityState={{ disabled: busyKind !== null }}
                  style={styles.button}
                  testID="task-resume"
                >
                  <Text style={styles.buttonText}>{busyKind === "resume" ? "Resuming…" : "Resume"}</Text>
                </Pressable>
                <Pressable
                  accessibilityRole="button"
                  onPress={() => void onCommand("cancel")}
                  disabled={busyKind !== null}
                  accessibilityState={{ disabled: busyKind !== null }}
                  style={styles.button}
                  testID="task-cancel"
                >
                  <Text style={styles.buttonText}>{busyKind === "cancel" ? "Cancelling…" : "Cancel"}</Text>
                </Pressable>
              </View>
            ) : null}
          </View>

          {linked ? (
            <View style={styles.card} testID="task-linked-item">
              <Text style={styles.cardTitle}>
                {linked.recipient ? `Linked: ${linked.recipient}` : "Linked request"}
              </Text>
              <Text style={styles.meta}>
                status: {linked.status}
                {typeof linked.revision === "number" && linked.revision > 0 ? ` · revision ${linked.revision}` : ""}
              </Text>
              {linked.evidence ? (
                <Text style={styles.body}>
                  Reference {linked.evidence.reference} ({linked.evidence.provenance})
                </Text>
              ) : null}
              {linkedApprovable && onOpenApproval ? (
                <Pressable
                  accessibilityRole="button"
                  onPress={() => onOpenApproval(linked.id)}
                  style={styles.button}
                  testID="task-open-approval"
                >
                  <Text style={styles.buttonText}>Approve and send</Text>
                </Pressable>
              ) : null}
              {linkedAmbiguous ? (
                <Text style={styles.body} testID="task-ambiguous-note">
                  Check with {linked.recipient ?? "the provider"} before resending. Resending could
                  duplicate the order — this screen never resends on its own.
                </Text>
              ) : null}
            </View>
          ) : null}

          <View style={styles.card}>
            <Text style={styles.cardTitle}>History</Text>
            {thread?.events.length === 0 ? <Text style={styles.body}>No events yet.</Text> : null}
            {(thread?.events ?? []).map((event) => (
              <View key={event.seq} style={styles.eventRow} testID={`task-event-${event.seq}`}>
                {event.provenance === "demo_fixture" ? <DemoPill /> : null}
                <Text style={styles.meta}>
                  {eventLabel(event)}
                  {event.at ? ` · ${event.at}` : ""}
                </Text>
                {event.text ? <Text style={styles.body}>{event.text}</Text> : null}
              </View>
            ))}
          </View>

          {notice ? (
            <Text style={styles.note} role="status" testID="task-notice">
              {notice}
            </Text>
          ) : null}
        </>
      ) : null}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  page: {
    ...noShadow,
    backgroundColor: colors.canvas,
    gap: spacing.md,
    padding: spacing.lg,
    paddingBottom: 120,
  },
  brand: {
    color: colors.ink,
    fontFamily: typography.serif,
    fontSize: typography.brand,
  },
  card: {
    ...noShadow,
    backgroundColor: colors.actionBox,
    borderColor: colors.border,
    borderRadius: radii.card,
    borderWidth: 1,
    gap: spacing.sm,
    padding: spacing.lg,
  },
  cardTitle: {
    color: colors.ink,
    fontFamily: typography.serif,
    fontSize: typography.title,
  },
  meta: {
    color: colors.muted,
    fontSize: typography.caption,
  },
  body: {
    color: colors.ink,
    fontSize: typography.body,
    lineHeight: 22,
  },
  commandRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: spacing.sm,
  },
  button: {
    ...noShadow,
    alignSelf: "flex-start",
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderRadius: radii.pill,
    borderWidth: 1,
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.sm,
  },
  buttonText: {
    color: colors.ink,
    fontWeight: "600",
  },
  eventRow: {
    borderTopColor: colors.border,
    borderTopWidth: 1,
    gap: 2,
    paddingVertical: spacing.sm,
  },
  note: {
    color: colors.muted,
    fontSize: typography.caption,
  },
});
