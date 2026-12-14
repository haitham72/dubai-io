import type {
  ActionCard,
  ChatMessage,
  LifeDrawerItem,
  RepairPing,
} from "./types";

/** Synthetic Karim Haddad. Every rendered fixture carries a Demo data pill. */
export const DEMO_OWNER_ID = "karim";
export const DEMO_AS_OF = "2026-11-23";

// R3.1(c): the Today screen has no static demo branch anymore. Demo mode runs the
// live feed against the isolated synthetic demo owner (see demoSession.ts), so the
// former karimToday/todayRails fixtures were deleted. The fixtures below still back
// the other demo-mode screens (chat thread, repair ping, action card), each labelled.

export const demoThread: ChatMessage[] = [
  {
    id: "u-format",
    role: "user",
    text: "Can you improve the formatting in the last report? The sections felt a bit dense.",
    at: "10:24 AM",
    ingested: false,
    demo: true,
  },
  {
    id: "a-format",
    role: "assistant",
    text: "Got it. I've logged your feedback and updated my report style to be more structured and scannable.",
    at: "10:25 AM",
    ingested: false,
    demo: true,
  },
];

export const demoRepair: RepairPing = {
  id: "repair-gaming",
  title: "Proactive Ping · Memory Repair",
  body: "I'm sorry I missed your gaming interests earlier. I've updated your permanent memory profile to include gaming (GTA, hardware, and releases).",
  demo: true,
  provenance: "demo_fixture",
  asOf: DEMO_AS_OF,
};

export const demoAction: ActionCard = {
  id: "gta-news",
  title: "GTA 6 PC timeline update",
  subtitle: "Shared News DB · 2h ago",
  demo: true,
  provenance: "demo_fixture",
  asOf: DEMO_AS_OF,
};

export const lifeThemes: LifeDrawerItem[] = [
  { id: "today", label: "Today", detail: "6 active items" },
  { id: "career", label: "Career & Projects", detail: "12 verified items" },
  { id: "people", label: "People & Family", detail: "8 verified contacts" },
  { id: "gaming", label: "Gaming & Hardware", detail: "4 active tracks" },
  { id: "travel", label: "Travel & Places", detail: "3 itineraries" },
  { id: "home", label: "Home & Money", detail: "5 financial anchors" },
];

export const threadHistory: LifeDrawerItem[] = [
  { id: "h1", label: "Report formatting feedback", detail: "Today" },
  { id: "h2", label: "GTA 6 PC timeline", detail: "Today" },
  { id: "h3", label: "Istanbul trip planning", detail: "Mon" },
  { id: "h4", label: "Job application update", detail: "Sun" },
  { id: "h5", label: "Gaming setup recommendation", detail: "Fri" },
];

export const OFFLINE_ASSISTANT_REPLY =
  "I can't reach the memory service from this phone. This reply is demo data and was not written to Temporal Memory.";
