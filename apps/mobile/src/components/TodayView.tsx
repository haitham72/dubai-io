import React, { useEffect, useRef, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, useWindowDimensions, View } from "react-native";
import { FEED_NAME, cardViewportWidth, colors, noShadow, radii, spacing, typography } from "@dubai-io/design-tokens";
import { getTodayFeed, type TodayFeedResponse } from "../lib/api";
import { useApiSettingsOptional } from "../lib/api-settings";
import { useAuthOptional } from "../lib/auth";
import { clearDemoSession, getDemoSession, type DemoSessionStorage } from "../lib/demoSession";
import { DemoPill } from "./DemoPill";
import { TodayCarouselCard } from "./TodayCarouselCard";

const DEMO_UNAVAILABLE = "The demo feed is unavailable. Check the API server in Connect and try again.";

/**
 * R3.1(c): no static demo branch. Demo mode runs the same live fetch as normal
 * mode, but against the isolated synthetic demo owner (via a demo session).
 * The real session token is never used or sent while demo mode is on.
 * The Demo data pill is server-driven (feed.demo) plus a screen-level pill in
 * demo mode, so the label survives every screen and every reopen.
 */
export function TodayView({
  onOpenSettings,
  apiBaseUrl: propApiBaseUrl,
  sessionToken: propSessionToken,
  displayName: propDisplayName,
  demo: propDemo,
  fetchImpl,
  demoStorage,
}: {
  onOpenSettings: () => void;
  apiBaseUrl?: string;
  sessionToken?: string | null;
  displayName?: string | null;
  demo?: boolean;
  fetchImpl?: typeof fetch;
  demoStorage?: DemoSessionStorage;
}) {
  const { width } = useWindowDimensions();
  const cardWidth = Math.round(width * cardViewportWidth);
  const auth = useAuthOptional();
  const apiSettings = useApiSettingsOptional();

  const demo = propDemo ?? auth?.demoMode ?? false;
  const apiBaseUrl = propApiBaseUrl ?? apiSettings?.apiBaseUrl ?? "";
  const sessionToken = propSessionToken !== undefined ? propSessionToken : auth?.session?.sessionToken ?? null;
  const displayName = propDisplayName !== undefined ? propDisplayName : auth?.session?.displayName ?? null;

  const [feed, setFeed] = useState<TodayFeedResponse | null>(null);
  const [demoDisplayName, setDemoDisplayName] = useState<string | null>(null);
  // Cache handle: read through a ref so its identity never retriggers the fetch.
  const demoStorageRef = useRef(demoStorage);
  demoStorageRef.current = demoStorage;

  useEffect(() => {
    let cancelled = false;

    async function loadDemo(): Promise<void> {
      const first = await getDemoSession(apiBaseUrl, { fetchImpl, storage: demoStorageRef.current });
      if (cancelled) return;
      if (!first) {
        setDemoDisplayName(null);
        setFeed({ cards: [], emptyReason: DEMO_UNAVAILABLE, asOf: null, status: "offline", demo: true });
        return;
      }
      setDemoDisplayName(first.displayName);
      let res = await getTodayFeed(apiBaseUrl, { sessionToken: first.sessionToken }, { fetchImpl });
      if (!cancelled && res.status === "unauthenticated") {
        // Demo token expired server-side: drop the cache, mint once more, retry once.
        await clearDemoSession(apiBaseUrl, demoStorageRef.current);
        const second = await getDemoSession(apiBaseUrl, { fetchImpl, storage: demoStorageRef.current });
        if (cancelled) return;
        if (!second) {
          setFeed({ cards: [], emptyReason: DEMO_UNAVAILABLE, asOf: null, status: "offline", demo: true });
          return;
        }
        setDemoDisplayName(second.displayName);
        res = await getTodayFeed(apiBaseUrl, { sessionToken: second.sessionToken }, { fetchImpl });
      }
      if (!cancelled) setFeed(res);
    }

    async function load(): Promise<void> {
      if (demo) {
        await loadDemo();
        return;
      }
      setDemoDisplayName(null);
      const res = await getTodayFeed(apiBaseUrl, { sessionToken }, { fetchImpl });
      if (!cancelled) setFeed(res);
    }

    setFeed(null);
    void load();
    return () => {
      cancelled = true;
    };
    // sessionToken is intentionally read only on the non-demo path; demoStorage is
    // read through a ref so its identity never retriggers the fetch.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [demo, apiBaseUrl, sessionToken, fetchImpl]);

  const greetingName = demo ? demoDisplayName : displayName;
  const greetingText = greetingName ? `Good morning, ${greetingName}` : "Good morning";

  return (
    <ScrollView contentContainerStyle={styles.page} testID="today-screen">
      <View style={styles.header}>
        <Text style={styles.brand}>Dubai-io</Text>
        <View style={styles.headerActions}>
          <View style={styles.vip}>
            <Text style={styles.vipText}>{demo ? "Demo" : "Quest"}</Text>
          </View>
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Connect and settings"
            onPress={onOpenSettings}
            testID="open-settings"
          >
            <Text style={styles.gear}>⚙</Text>
          </Pressable>
        </View>
      </View>

      <Text style={styles.greeting}>{greetingText}</Text>
      {demo ? <DemoPill /> : null}

      {feed && feed.status === "ok" && feed.cards.length > 0 ? (
        <View style={styles.rail} testID="today-live-feed">
          <Text style={styles.railTitle}>For you today</Text>
          {feed.asOf ? <Text style={styles.note}>Updated {feed.asOf}</Text> : null}
          <ScrollView
            horizontal
            decelerationRate="fast"
            showsHorizontalScrollIndicator={false}
            snapToInterval={cardWidth + spacing.md}
            contentContainerStyle={styles.railRow}
          >
            {feed.cards.map((card) => (
              <TodayCarouselCard key={card.id} card={card} width={cardWidth} />
            ))}
          </ScrollView>
        </View>
      ) : (
        <View style={styles.hero} testID="today-feed-not-ready">
          <Text style={styles.heroTitle}>Feed not ready</Text>
          <Text style={styles.heroBody}>
            {feed?.emptyReason || `Your personalized ${FEED_NAME} will appear here once your memory and feed generator are ready.`}
          </Text>
          <Pressable accessibilityRole="button" onPress={onOpenSettings} style={styles.watch} testID="today-open-connect">
            <Text style={styles.watchText}>Open Connect</Text>
          </Pressable>
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  page: {
    ...noShadow,
    backgroundColor: colors.canvas,
    gap: spacing.lg,
    padding: spacing.lg,
    paddingBottom: 120,
  },
  header: {
    alignItems: "center",
    flexDirection: "row",
    justifyContent: "space-between",
  },
  brand: {
    color: colors.ink,
    fontFamily: typography.serif,
    fontSize: typography.brand,
  },
  headerActions: {
    alignItems: "center",
    flexDirection: "row",
    gap: spacing.sm,
  },
  vip: {
    ...noShadow,
    backgroundColor: colors.gold.surface,
    borderColor: colors.gold.border,
    borderRadius: radii.pill,
    borderWidth: 1,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.xs,
  },
  vipText: {
    color: colors.gold.primary,
    fontSize: typography.caption,
    fontWeight: "700",
  },
  gear: {
    color: colors.ink,
    fontSize: 20,
  },
  greeting: {
    color: colors.ink,
    fontFamily: typography.serif,
    fontSize: typography.display,
  },
  hero: {
    ...noShadow,
    backgroundColor: colors.surface,
    borderColor: colors.gold.border,
    borderRadius: radii.card,
    borderWidth: 1,
    gap: spacing.sm,
    padding: spacing.lg,
  },
  heroTitle: {
    color: colors.ink,
    fontFamily: typography.serif,
    fontSize: typography.title,
  },
  heroBody: {
    color: colors.ink,
    fontSize: typography.body,
    lineHeight: 22,
  },
  watch: {
    ...noShadow,
    alignSelf: "flex-start",
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderRadius: radii.pill,
    borderWidth: 1,
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.sm,
  },
  watchText: {
    color: colors.ink,
    fontWeight: "600",
  },
  note: {
    color: colors.muted,
    fontSize: typography.caption,
  },
  rail: {
    gap: spacing.sm,
  },
  railTitle: {
    color: colors.ink,
    fontFamily: typography.serif,
    fontSize: typography.title,
  },
  railRow: {
    gap: spacing.md,
    paddingRight: spacing.xl,
  },
});
