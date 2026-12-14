import * as fs from "fs";
import * as path from "path";
import React from "react";
import { render, waitFor } from "@testing-library/react-native";
import { FEED_NAME } from "@dubai-io/design-tokens";
import { TodayView } from "../src/components/TodayView";
import { getTodayFeed } from "../src/lib/api";
import { DEMO_BASE } from "./demoFixtures";

/** R3.5 / D30: one feed-name constant, no literal "Dots" in user-visible UI. */

function feedNamePattern(): RegExp {
  return new RegExp(FEED_NAME.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
}

describe("feed name (FEED_NAME)", () => {
  it("is a non-empty display name with no retired Dots wording", () => {
    expect(typeof FEED_NAME).toBe("string");
    expect(FEED_NAME.length).toBeGreaterThan(0);
    expect(/\bdots\b/i.test(FEED_NAME)).toBe(false);
  });

  it("names the feed in the unauthenticated empty reason (constant used)", async () => {
    const res = await getTodayFeed(DEMO_BASE, { sessionToken: null });
    expect(res.status).toBe("unauthenticated");
    expect(res.emptyReason).toContain(FEED_NAME);
    expect(/\bDots\b/.test(res.emptyReason ?? "")).toBe(false);
  });

  it("renders the constant in the Today empty state with no literal Dots", async () => {
    const view = await render(
      <TodayView onOpenSettings={() => undefined} demo={false} apiBaseUrl={DEMO_BASE} sessionToken={null} />,
    );
    await waitFor(() => expect(view.getByText(feedNamePattern())).toBeTruthy());
    expect(view.getByTestId("today-feed-not-ready")).toBeTruthy();
    expect(view.queryByText(/\bDots\b/)).toBeNull();
    await view.unmount();
  });

  it("fails on a stray literal Dots in mobile app sources", () => {
    const appRoot = path.join(__dirname, "..");
    const roots = [path.join(appRoot, "src"), path.join(appRoot, "app")];
    const listSourceFiles = (dir: string): string[] => {
      const out: string[] = [];
      for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        const full = path.join(dir, entry.name);
        if (entry.isDirectory()) out.push(...listSourceFiles(full));
        else if (/\.(ts|tsx)$/.test(entry.name)) out.push(full);
      }
      return out;
    };
    const offenders: string[] = [];
    for (const root of roots) {
      for (const file of listSourceFiles(root)) {
        if (/\bDots\b/.test(fs.readFileSync(file, "utf8"))) {
          offenders.push(path.relative(appRoot, file));
        }
      }
    }
    expect(offenders).toEqual([]);
  });
});
