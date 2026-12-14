/** The one approval screen (R3.1b). Single approval of the exact server snapshot.
 *
 * Rules enforced here:
 * - Rule 1: status only comes from the server response, never from this screen.
 * - Rule 4/6: Draft/Blocked shows the blocker and keeps the draft; Approve is
 *   enabled only for AWAITING_APPROVAL with a live adapter, and lists exactly
 *   which fields get shared.
 * - Changed fields invalidate the approval: a 409 reloads the latest revision
 *   and asks for review before any new approval.
 * - Duplicate taps share one idempotency key per (action, revision), so the
 *   server replays the same result instead of dispatching twice.
 * - UNKNOWN_STATUS never resends on its own; the user must check first.
 */
import React, { useCallback, useEffect, useRef, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { colors, noShadow, radii, spacing, typography } from "@dubai-io/design-tokens";
import { DemoPill } from "../../components/DemoPill";
import { useApiSettingsOptional } from "../../lib/api-settings";
import { useAuthOptional } from "../../lib/auth";
import {
  approveAction,
  loadAction,
  newIdempotencyKey,
  trackActionAsTask,
  type ActionDetail,
  type Fetcher,
} from "./tasksApi";
import { fixtureApprovalAction } from "./tasksFixtures";

export function ApprovalScreen({
  actionId: propActionId,
  apiBaseUrl: propApiBaseUrl,
  sessionToken: propSessionToken,
  demo: propDemo,
  fetchImpl,
  keyFactory,
  onOpenTask,
  onOpenSettings,
}: {
  actionId?: string;
  apiBaseUrl?: string;
  sessionToken?: string | null;
  demo?: boolean;
  fetchImpl?: Fetcher;
  keyFactory?: () => string;
  onOpenTask?: (taskId: string) => void;
  onOpenSettings?: () => void;
}) {
  const auth = useAuthOptional();
  const apiSettings = useApiSettingsOptional();

  const actionId = propActionId ?? "";
  const demo = propDemo ?? auth?.demoMode ?? false;
  const apiBaseUrl = propApiBaseUrl ?? apiSettings?.apiBaseUrl ?? "";
  const sessionToken = propSessionToken !== undefined ? propSessionToken : auth?.session?.sessionToken ?? null;
  const fetcher: Fetcher | undefined = fetchImpl ?? (typeof fetch !== "undefined" ? fetch.bind(globalThis) : undefined);
  const mintKey = keyFactory ?? newIdempotencyKey;

  const [action, setAction] = useState<ActionDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [tracking, setTracking] = useState(false);
  const [trackedTaskId, setTrackedTaskId] = useState<string | null>(null);

  const busyRef = useRef(false);
  const trackingRef = useRef(false);
  const keysRef = useRef<Record<string, string>>({});

  const reload = useCallback(async () => {
    if (!actionId) {
      setLoading(false);
      setError("No request selected.");
      return;
    }
    if (demo) {
      setAction(fixtureApprovalAction);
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
    const res = await loadAction(apiBaseUrl, actionId, { sessionToken, fetcher });
    setLoading(false);
    if (res.ok) {
      setAction(res.action);
    } else {
      setAction(null);
      setError(res.message);
    }
  }, [actionId, demo, sessionToken, apiBaseUrl, fetcher]);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      if (!actionId) {
        if (!cancelled) {
          setLoading(false);
          setError("No request selected.");
        }
        return;
      }
      if (demo) {
        if (!cancelled) {
          setAction(fixtureApprovalAction);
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
      const res = await loadAction(apiBaseUrl, actionId, { sessionToken, fetcher });
      if (cancelled) return;
      setLoading(false);
      if (res.ok) {
        setAction(res.action);
      } else {
        setAction(null);
        setError(res.message);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [actionId, demo, sessionToken, apiBaseUrl, fetcher]);

  async function onApprove() {
    if (!action || busyRef.current) return;
    if (demo) {
      setNotice("Demo data — nothing was sent. Leave demo mode to approve for real.");
      return;
    }
    if (!action.snapshot_hash || !action.revision) {
      setNotice("This decision has no approval snapshot — reload first.");
      return;
    }
    const cacheKey = `${action.id}:rev${action.revision}`;
    const key = keysRef.current[cacheKey] ?? (keysRef.current[cacheKey] = mintKey());
    busyRef.current = true;
    setBusy(true);
    setNotice(null);
    try {
      const res = await approveAction(apiBaseUrl, action.id, {
        snapshot_hash: action.snapshot_hash,
        revision: action.revision,
        idempotencyKey: key,
        sessionToken,
        fetcher,
      });
      if (res.ok) {
        setAction(res.action);
        if (res.action.status === "SUBMITTED") {
          setNotice(
            res.action.evidence
              ? `Sent. Reference ${res.action.evidence.reference} (${res.action.evidence.provenance}).`
              : "Sent. The provider confirmed this request.",
          );
        } else if (res.action.status === "UNKNOWN_STATUS") {
          setNotice("The provider outcome is unknown. Check with them before resending — this screen never resends on its own.");
        } else {
          setNotice(`Status: ${res.action.status}.`);
        }
      } else if (res.changed) {
        setNotice("This request changed since it was shown. Reloaded the latest revision — review it before approving.");
        await reload();
      } else {
        setNotice(res.message);
      }
    } finally {
      busyRef.current = false;
      setBusy(false);
    }
  }

  async function onTrack() {
    if (!action || trackingRef.current) return;
    if (demo) {
      setNotice("Demo data — no task was saved. Leave demo mode to save for real.");
      return;
    }
    trackingRef.current = true;
    setTracking(true);
    setNotice(null);
    try {
      const res = await trackActionAsTask(apiBaseUrl, action.id, { sessionToken, fetcher });
      if (res.ok) {
        setTrackedTaskId(res.task.id);
        setNotice(
          res.replayed
            ? "This request already has a task — duplicate taps return the same one."
            : "Task saved. Duplicate taps return this same task.",
        );
      } else {
        setNotice(res.message);
      }
    } finally {
      trackingRef.current = false;
      setTracking(false);
    }
  }

  const approvable =
    !!action && action.status === "AWAITING_APPROVAL" && action.execution_available && !busy;
  const showDemo = demo || action?.demo === true;

  return (
    <ScrollView contentContainerStyle={styles.page} testID="approval-screen">
      <Text style={styles.brand}>Approval</Text>
      {showDemo ? <DemoPill /> : null}
      <Text style={styles.sub}>
        Approve sends exactly the revision shown below — nothing more. Status only ever comes from an
        authoritative event, never from this screen.
      </Text>

      {!demo && !sessionToken ? (
        <View style={styles.card} testID="approval-signin">
          <Text style={styles.cardTitle}>Sign in required</Text>
          <Text style={styles.body}>Sign in on Connect to review your requests.</Text>
          {onOpenSettings ? (
            <Pressable
              accessibilityRole="button"
              onPress={onOpenSettings}
              style={styles.button}
              testID="approval-open-connect"
            >
              <Text style={styles.buttonText}>Open Connect</Text>
            </Pressable>
          ) : null}
        </View>
      ) : loading ? (
        <Text style={styles.body}>Loading decision…</Text>
      ) : error ? (
        <View style={styles.card}>
          <Text style={styles.cardTitle}>Decision unavailable</Text>
          <Text style={styles.body}>{error}</Text>
          <Pressable accessibilityRole="button" onPress={() => void reload()} style={styles.button} testID="approval-retry">
            <Text style={styles.buttonText}>Retry</Text>
          </Pressable>
        </View>
      ) : action ? (
        <View style={styles.card}>
          <Text style={styles.cardTitle}>
            {action.recipient ? `With ${action.recipient}` : "Decision"}
          </Text>
          <Text style={styles.meta}>
            status: {action.status}
            {action.revision ? ` · revision ${action.revision}` : ""}
            {action.fixed_total_aed !== null && action.fixed_total_aed !== undefined && action.fixed_total_aed !== ""
              ? ` · AED ${action.fixed_total_aed} (fixed)`
              : ""}
          </Text>
          {action.effect ? <Text style={styles.body}>{action.effect}</Text> : null}

          {action.status === "UNKNOWN_STATUS" ? (
            <View style={styles.warn} testID="approval-unknown-banner">
              <Text style={styles.warnText}>
                Outcome unknown — check with {action.recipient ?? "the provider"} before resending.
                This screen never resends on its own.
              </Text>
            </View>
          ) : null}

          {(action.status === "BLOCKED" || action.status === "DRAFT") && action.blocked_reason ? (
            <View style={styles.warn} testID="approval-blocked-banner">
              <Text style={styles.warnText}>{action.blocked_reason}</Text>
            </View>
          ) : null}

          {action.status === "DRAFT" && action.missing.length > 0 ? (
            <Text style={styles.body}>Missing fields: {action.missing.join(", ")}. The draft stays saved.</Text>
          ) : null}

          {action.evidence ? (
            <Text style={styles.body} testID="approval-evidence">
              Reference {action.evidence.reference} ({action.evidence.provenance})
              {action.as_of ? ` · as of ${action.as_of}` : ""}
            </Text>
          ) : null}

          <Text style={styles.sectionTitle}>Exactly these fields get shared</Text>
          {Object.entries(action.fields).map(([name, field]) => (
            <View key={name} style={styles.fieldRow}>
              <Text style={styles.fieldName}>{name}</Text>
              <Text style={styles.body}>{field.value}</Text>
            </View>
          ))}

          <Pressable
            accessibilityRole="button"
            onPress={() => void onApprove()}
            disabled={!approvable && !demo}
            accessibilityState={{ disabled: !approvable && !demo }}
            style={[styles.button, !approvable && !demo ? styles.buttonDisabled : null]}
            testID="approval-approve"
          >
            <Text style={styles.buttonText}>
              {busy ? "Approving…" : `Approve this revision${action.revision ? ` (rev ${action.revision})` : ""}`}
            </Text>
          </Pressable>
          {!action.execution_available ? (
            <Text style={styles.note}>
              Not currently approvable (status: {action.status}). Prepared-but-unsendable items stay
              quietly on the list.
            </Text>
          ) : null}

          {action.status === "SUBMITTED" ? (
            <View style={styles.trackRow}>
              <Pressable
                accessibilityRole="button"
                onPress={() => void onTrack()}
                disabled={tracking}
                style={styles.button}
                testID="approval-track"
              >
                <Text style={styles.buttonText}>{tracking ? "Saving…" : "Track as task"}</Text>
              </Pressable>
              {trackedTaskId && onOpenTask ? (
                <Pressable
                  accessibilityRole="button"
                  onPress={() => onOpenTask(trackedTaskId)}
                  style={styles.button}
                  testID="approval-open-task"
                >
                  <Text style={styles.buttonText}>Open task</Text>
                </Pressable>
              ) : null}
            </View>
          ) : null}

          {notice ? (
            <Text style={styles.note} role="status" testID="approval-notice">
              {notice}
            </Text>
          ) : null}
        </View>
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
  sub: {
    color: colors.muted,
    fontSize: typography.body,
    lineHeight: 22,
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
  sectionTitle: {
    color: colors.ink,
    fontSize: typography.body,
    fontWeight: "600",
    marginTop: spacing.sm,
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
  fieldRow: {
    borderTopColor: colors.border,
    borderTopWidth: 1,
    gap: 2,
    paddingVertical: spacing.sm,
  },
  fieldName: {
    color: colors.muted,
    fontSize: typography.caption,
  },
  warn: {
    ...noShadow,
    backgroundColor: colors.repairSurface,
    borderColor: colors.gold.border,
    borderRadius: radii.card,
    borderWidth: 1,
    padding: spacing.md,
  },
  warnText: {
    color: colors.ink,
    fontSize: typography.body,
    lineHeight: 22,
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
  buttonDisabled: {
    opacity: 0.5,
  },
  buttonText: {
    color: colors.ink,
    fontWeight: "600",
  },
  trackRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: spacing.sm,
  },
  note: {
    color: colors.muted,
    fontSize: typography.caption,
  },
});
