import type { ContextEnvelope, Group, Notification, Post, Profile } from "./types";
import type { FeedSort } from "./feed";
import { authHeaders, getSessionToken, rewriteLoopbackForLanHost } from "./session";

const LOCAL_HOSTS = new Set(["localhost", "127.0.0.1", "::1", "[::1]"]);

/** Testable LAN rewrite; production `getApiBase` uses shared `rewriteLoopbackForLanHost`. */
export function resolveApiBase(
  configured: string | undefined = process.env.NEXT_PUBLIC_CM_API,
  browserHostname?: string,
  browserProtocol?: string,
): string {
  const trimmed = configured?.trim();
  const base = (trimmed || "http://localhost:8060").replace(/\/+$/, "");
  if (browserHostname === undefined && browserProtocol === undefined) {
    return rewriteLoopbackForLanHost(base);
  }
  const host = browserHostname;
  if (!host || LOCAL_HOSTS.has(host.toLowerCase())) {
    return base;
  }
  const proto = browserProtocol;
  try {
    const parsed = new URL(base);
    if (LOCAL_HOSTS.has(parsed.hostname.toLowerCase())) {
      const port = parsed.port || "8060";
      const useProto = proto === "https:" ? "https:" : parsed.protocol || "http:";
      return `${useProto}//${host}:${port}`;
    }
  } catch {
    const useProto = proto === "https:" ? "https:" : "http:";
    return `${useProto}//${host}:8060`;
  }
  return base;
}

export function getApiBase(): string {
  const envBase = process.env.NEXT_PUBLIC_CM_API?.trim();
  return rewriteLoopbackForLanHost(envBase || "http://localhost:8060");
}

export const API_BASE = getApiBase();

export class ApiError extends Error {
  status: number;
  constructor(message: string, status = 0) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  const base = getApiBase();
  try {
    res = await fetch(`${base}${path}`, {
      credentials: "include",
      headers: {
        "content-type": "application/json",
        ...authHeaders(typeof window === "undefined" ? null : getSessionToken()),
      },
      ...init,
    });
  } catch {
    throw new ApiError("Community service unavailable", 0);
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) {
        detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
      }
    } catch {
      /* keep default */
    }
    throw new ApiError(detail, res.status);
  }
  return (await res.json()) as T;
}

// ---------------------------------------------------------------- types
export interface Comment {
  id: string;
  post_id: string;
  owner: string;
  parent_id: string | null;
  text: string;
  author: { owner?: string; handle: string; display_name?: string };
  provenance?: string;
  created_at?: string;
  mine?: boolean;
  score?: number;
  upvotes?: number;
  downvotes?: number;
  my_vote?: number;
}

export interface VoteResult {
  target_type?: string;
  target_id?: string;
  score: number;
  upvotes?: number;
  downvotes?: number;
  my_vote: number;
  value?: number;
}

export interface TrendingTag {
  tag: string;
  count: number;
  score?: number;
}

export interface DiscoveryItem {
  kind: "post" | "group" | string;
  id: string;
  post_id?: string;
  group_id?: string | null;
  name?: string;
  handle?: string;
  description?: string;
  text?: string;
  score?: number;
  features_used?: string[];
  why_this?: string;
  why_chip?: string;
  provenance?: string;
  as_of?: string;
  members?: number;
  origin?: string;
  demo_data?: boolean;
}

export interface DiscoveryResult {
  items: DiscoveryItem[];
  candidates?: DiscoveryItem[];
  reason?: string | null;
  empty?: boolean;
  source?: string;
  why_chip?: string;
  context_applied?: boolean;
  driving_mode?: boolean;
  context?: ContextEnvelope;
}

export interface SearchResults {
  groups: Group[];
  profiles: Profile[];
  posts: Post[];
  q: string;
}

export interface FollowEntry {
  owner: string;
  handle: string | null;
}

export interface ReactionResult {
  post_id: string;
  kind: string;
  reacted: boolean;
  active: boolean;
  count: number;
  reactions: number;
}

export interface ProfileIn {
  handle: string;
  display_name?: string;
  bio?: string;
  area?: string;
  interests?: string[];
  age_band: string;
  privacy?: "public" | "private" | "followers";
}

export interface GroupIn {
  name: string;
  handle?: string;
  description?: string;
  visibility?: "public" | "private";
}

export type MuteKind = "owner" | "group" | "tag";

export interface SafetyBlockEntry {
  owner?: string;
  handle: string;
  display_name?: string;
  created_at?: string;
}

export interface SafetyMuteEntry {
  kind: MuteKind | string;
  target: string;
  created_at?: string;
}

export interface SafetyState {
  blocked: SafetyBlockEntry[];
  mutes: SafetyMuteEntry[];
}

export interface ModerationDecisionLog {
  id: string;
  event_id: string;
  post_id: string;
  decision: string;
  actor: string;
  note?: string;
  decided_at: string;
  provenance?: string;
}

export interface ModerationEvent {
  id: string;
  event_id?: string;
  report_id?: string | null;
  source?: string;
  label?: string;
  rule_name?: string;
  evidence?: string;
  reason?: string;
  categories?: string[];
  target_type: string;
  target_id: string;
  target_owner?: string | null;
  group_id?: string | null;
  status: string;
  target_state?: string;
  resolved_by?: string | null;
  resolution?: string | null;
  appeal_text?: string;
  appealed_at?: string | null;
  ask_author_note?: string;
  post_text?: string;
  decisions?: ModerationDecisionLog[];
  provenance?: string;
  as_of?: string;
  is_minor?: boolean;
  priority?: number;
  created_at?: string;
  resolved_at?: string | null;
}

export interface CreatePostResult {
  post: Post;
  held?: boolean;
  moderation_event?: ModerationEvent | null;
  rule_name?: string | null;
  reason?: string | null;
}

export interface InteractionEventIn {
  event_type: string;
  post_id?: string;
  group_id?: string;
  topic_slug?: string;
  tags?: string[];
  dwell_ms?: number;
  context?: ContextEnvelope;
}

export interface UsageBucket {
  topic_key: string;
  topic_label?: string;
  time_bucket?: string;
  area_coarse?: string;
  device_class?: string;
  user_state?: string;
  format?: string;
  weight: number;
  effective_weight?: number;
  raw_count?: number;
  session_count?: number;
  status?: string;
  lowered_at?: string | null;
  last_seen_at?: string | null;
}

export interface UsageProfileResult {
  context_aware_enabled: boolean;
  buckets: UsageBucket[];
  as_of?: string;
}

const j = (body: unknown) => JSON.stringify(body);

// ---------------------------------------------------------------- feed / posts / voting / tags / repost
export const getFeed = async (
  limit = 50,
  sort?: FeedSort,
  tag?: string | null,
): Promise<Post[]> => {
  const qs = new URLSearchParams({ limit: String(limit) });
  if (sort) qs.set("sort", sort);
  const cleanTag = tag?.trim().replace(/^#+/, "").toLowerCase();
  if (cleanTag) qs.set("tag", cleanTag);
  return (await request<{ posts: Post[] }>(`/api/community/feed?${qs.toString()}`)).posts ?? [];
};

export const getPost = async (id: string): Promise<Post> =>
  (await request<{ post: Post }>(`/api/community/posts/${encodeURIComponent(id)}`)).post;

export const createPostWithModeration = async (
  text: string,
  groupId?: string | null,
  opts?: { flair?: string | null; tags?: string[] },
): Promise<CreatePostResult> =>
  request<CreatePostResult>("/api/community/posts", {
    method: "POST",
    body: j({
      text,
      ...(groupId ? { group_id: groupId } : {}),
      ...(opts?.flair ? { flair: opts.flair } : {}),
      ...(opts?.tags && opts.tags.length > 0 ? { tags: opts.tags } : {}),
    }),
  });

export const createPost = async (
  text: string,
  groupId?: string | null,
  opts?: { flair?: string | null; tags?: string[] },
): Promise<Post> => (await createPostWithModeration(text, groupId, opts)).post;

export const updatePost = async (id: string, text: string): Promise<Post> =>
  (
    await request<{ post: Post }>(`/api/community/posts/${encodeURIComponent(id)}`, {
      method: "PUT",
      body: j({ text }),
    })
  ).post;

export const deletePost = async (id: string): Promise<void> => {
  await request(`/api/community/posts/${encodeURIComponent(id)}`, { method: "DELETE" });
};

export const votePost = async (id: string, value: 1 | -1 | 0): Promise<VoteResult> =>
  request<VoteResult>(`/api/community/posts/${encodeURIComponent(id)}/vote`, {
    method: "POST",
    body: j({ value }),
  });

export const voteComment = async (id: string, value: 1 | -1 | 0): Promise<VoteResult> =>
  request<VoteResult>(`/api/community/comments/${encodeURIComponent(id)}/vote`, {
    method: "POST",
    body: j({ value }),
  });

export const getTrendingTags = async (limit = 12): Promise<TrendingTag[]> => {
  const r = await request<{ tags?: TrendingTag[]; items?: TrendingTag[] }>(
    `/api/community/tags/trending?limit=${limit}`,
  );
  return r.tags ?? r.items ?? [];
};

export const repostPost = async (
  id: string,
  text?: string,
  groupId?: string | null,
): Promise<Post> => {
  const r = await request<{ post?: Post } & Post>(
    `/api/community/posts/${encodeURIComponent(id)}/repost`,
    {
      method: "POST",
      body: j({
        ...(text?.trim() ? { text: text.trim() } : {}),
        ...(groupId ? { group_id: groupId } : {}),
      }),
    },
  );
  return r.post ?? r;
};

// ---------------------------------------------------------------- comments
export const getComments = async (postId: string): Promise<Comment[]> =>
  (await request<{ comments: Comment[] }>(`/api/community/posts/${encodeURIComponent(postId)}/comments`))
    .comments ?? [];

export const addComment = async (
  postId: string,
  text: string,
  parentId?: string | null,
): Promise<Comment> =>
  (
    await request<{ comment: Comment }>(
      `/api/community/posts/${encodeURIComponent(postId)}/comments`,
      {
        method: "POST",
        body: j({ text, ...(parentId ? { parent_id: parentId } : {}) }),
      },
    )
  ).comment;

// ---------------------------------------------------------------- reactions / bookmarks
export const toggleReaction = async (postId: string, kind = "like"): Promise<ReactionResult> =>
  request<ReactionResult>(`/api/community/posts/${encodeURIComponent(postId)}/reactions`, {
    method: "POST",
    body: j({ kind }),
  });

export const addBookmark = async (postId: string): Promise<void> => {
  await request(`/api/community/posts/${encodeURIComponent(postId)}/bookmarks`, {
    method: "POST",
  });
};

export const removeBookmark = async (postId: string): Promise<void> => {
  await request(`/api/community/posts/${encodeURIComponent(postId)}/bookmarks`, {
    method: "DELETE",
  });
};

// ---------------------------------------------------------------- follows / profiles
export const getFollows = async (): Promise<FollowEntry[]> => {
  const r = await request<{ follows?: FollowEntry[]; following?: FollowEntry[] }>(
    "/api/community/follows",
  );
  return r.follows ?? r.following ?? [];
};

export const follow = async (handle: string): Promise<void> => {
  await request(`/api/community/follows/${encodeURIComponent(handle)}`, { method: "POST" });
};

export const unfollow = async (handle: string): Promise<void> => {
  await request(`/api/community/follows/${encodeURIComponent(handle)}`, { method: "DELETE" });
};

export const getMyProfile = async (): Promise<Profile | null> => {
  const r = await request<{ profile?: Profile | null }>("/api/community/profiles/me");
  return r.profile ?? null;
};

export const getProfile = async (handle: string): Promise<Profile> =>
  (await request<{ profile: Profile }>(`/api/community/profiles/${encodeURIComponent(handle)}`))
    .profile;

export const upsertProfile = async (p: ProfileIn): Promise<Profile> =>
  (await request<{ profile: Profile }>("/api/community/profiles/me", { method: "PUT", body: j(p) }))
    .profile;

// ---------------------------------------------------------------- groups
export const getGroups = async (): Promise<Group[]> =>
  (await request<{ groups: Group[] }>("/api/community/groups")).groups ?? [];

export const getGroup = async (id: string): Promise<Group> =>
  (await request<{ group: Group }>(`/api/community/groups/${encodeURIComponent(id)}`)).group;

export const createGroup = async (g: GroupIn): Promise<Group> =>
  (await request<{ group: Group }>("/api/community/groups", { method: "POST", body: j(g) })).group;

export const joinGroup = async (id: string): Promise<Group> =>
  (
    await request<{ group: Group }>(`/api/community/groups/${encodeURIComponent(id)}/join`, {
      method: "POST",
    })
  ).group;

export const leaveGroup = async (id: string): Promise<void> => {
  await request(`/api/community/groups/${encodeURIComponent(id)}/leave`, { method: "POST" });
};

export const getGroupPosts = async (id: string, limit = 50): Promise<Post[]> =>
  (
    await request<{ posts: Post[] }>(
      `/api/community/groups/${encodeURIComponent(id)}/posts?limit=${limit}`,
    )
  ).posts ?? [];

export const createGroupPost = async (
  id: string,
  text: string,
  opts?: { flair?: string | null; tags?: string[] },
): Promise<Post> =>
  (
    await request<{ post: Post }>(`/api/community/groups/${encodeURIComponent(id)}/posts`, {
      method: "POST",
      body: j({
        text,
        ...(opts?.flair ? { flair: opts.flair } : {}),
        ...(opts?.tags && opts.tags.length > 0 ? { tags: opts.tags } : {}),
      }),
    })
  ).post;

// ---------------------------------------------------------------- safety / block / mute / moderation
export const blockUser = async (handle: string): Promise<void> => {
  await request(`/api/community/blocks/${encodeURIComponent(handle)}`, { method: "POST" });
};

export const unblockUser = async (handle: string): Promise<void> => {
  await request(`/api/community/blocks/${encodeURIComponent(handle)}`, { method: "DELETE" });
};

export const muteTarget = async (kind: MuteKind, target: string): Promise<void> => {
  await request("/api/community/mutes", { method: "POST", body: j({ kind, target }) });
};

export const unmuteTarget = async (kind: MuteKind, target: string): Promise<void> => {
  const qs = new URLSearchParams({ kind, target });
  await request(`/api/community/mutes?${qs.toString()}`, { method: "DELETE" });
};

export const getSafety = async (): Promise<SafetyState> => {
  const r = await request<{
    blocked?: SafetyBlockEntry[];
    blocks?: SafetyBlockEntry[];
    mutes?: SafetyMuteEntry[];
    muted?: SafetyMuteEntry[];
  }>("/api/community/safety");
  return {
    blocked: r.blocked ?? r.blocks ?? [],
    mutes: r.mutes ?? r.muted ?? [],
  };
};

export const reportTarget = async (
  targetType: "post" | "comment" | "profile",
  targetId: string,
  reason: string,
  detail?: string,
): Promise<{ report?: unknown; event?: ModerationEvent }> =>
  request("/api/community/reports", {
    method: "POST",
    body: j({
      target_type: targetType,
      target_id: targetId,
      reason,
      ...(detail?.trim() ? { detail: detail.trim() } : {}),
    }),
  });

export const getModerationQueue = async (groupId?: string): Promise<ModerationEvent[]> => {
  const qs = new URLSearchParams();
  if (groupId) qs.set("group_id", groupId);
  const suffix = qs.toString() ? `?${qs.toString()}` : "";
  const r = await request<{ events?: ModerationEvent[]; queue?: ModerationEvent[] }>(
    `/api/community/moderation/queue${suffix}`,
  );
  return r.events ?? r.queue ?? [];
};

export const resolveModeration = async (
  eventId: string,
  decision: "keep" | "remove" | "restore" | "uphold" | "release" | "ask_author",
  note?: string,
): Promise<{ event?: ModerationEvent; target_state?: string; decision_id?: string }> =>
  request(`/api/community/moderation/${encodeURIComponent(eventId)}/resolve`, {
    method: "POST",
    body: j({ decision, ...(note?.trim() ? { note: note.trim() } : {}) }),
  });

export const submitModerationAppeal = async (
  eventId: string,
  appealText: string,
): Promise<{ event?: ModerationEvent }> =>
  request(`/api/community/moderation/${encodeURIComponent(eventId)}/appeal`, {
    method: "POST",
    body: j({ appeal_text: appealText }),
  });

// ---------------------------------------------------------------- discovery / search / inbox
export const getDiscovery = async (
  limit = 20,
  context?: ContextEnvelope | null,
  sort?: FeedSort,
): Promise<DiscoveryResult> => {
  const qs = new URLSearchParams({ limit: String(limit) });
  if (sort) qs.set("sort", sort);
  if (context && !context.paused) {
    if (context.area_coarse) qs.set("area_coarse", context.area_coarse);
    if (context.device_class) qs.set("device_class", context.device_class);
    if (context.time_bucket) qs.set("time_bucket", context.time_bucket);
    if (context.user_state) qs.set("user_state", context.user_state);
  }
  return request<DiscoveryResult>(`/api/community/discovery?${qs.toString()}`);
};

export const searchCommunity = async (q: string): Promise<SearchResults> =>
  request<SearchResults>(`/api/community/search?q=${encodeURIComponent(q)}`);

export const getNotifications = async (): Promise<{
  notifications: Notification[];
  unread_count: number;
}> => {
  const r = await request<{
    notifications: Notification[];
    unread_count?: number;
    unread?: number;
  }>("/api/community/inbox");
  return { notifications: r.notifications ?? [], unread_count: r.unread_count ?? r.unread ?? 0 };
};

export const markNotificationRead = async (id: string): Promise<void> => {
  await request(`/api/community/notifications/${id}/read`, { method: "POST" });
};

export const markAllNotificationsRead = async (): Promise<void> => {
  await request("/api/community/notifications/read-all", { method: "POST" });
};

// ---------------------------------------------------------------- memory consent (split + D19 lower)
export interface MemoryConsent {
  read_enabled: boolean;
  write_enabled?: boolean;
  remember_saved_discussions?: boolean;
  remember_public_posts?: boolean;
  allow_interest_export: boolean;
  default_off: boolean;
  as_of?: string;
  provenance?: string;
}

export type MemoryConsentInput = {
  read_enabled: boolean;
  write_enabled?: boolean;
  remember_saved_discussions?: boolean;
  remember_public_posts?: boolean;
  allow_interest_export: boolean;
};

export interface ForgetResult {
  records_forgotten: number;
  facts_erased: number;
  as_of?: string;
}

export interface LowerMemoryResult {
  lowered?: boolean;
  weights_lowered?: number;
  w_min?: number;
  as_of?: string;
}

export const getMemoryConsent = (): Promise<MemoryConsent> =>
  request<MemoryConsent>("/api/community/memory/consent");

export const setMemoryConsent = (c: MemoryConsentInput): Promise<MemoryConsent> =>
  request<MemoryConsent>("/api/community/memory/consent", {
    method: "POST",
    body: JSON.stringify(c),
  });

export const forgetMemory = (): Promise<ForgetResult> =>
  request<ForgetResult>("/api/community/memory/forget", { method: "POST" });

export const lowerCommunityMemory = (): Promise<LowerMemoryResult> =>
  request<LowerMemoryResult>("/api/community/memory/lower", { method: "POST" });

// ---------------------------------------------------------------- context & usage profile (E14b + D19/D19b)
export const sendContextHeartbeat = async (ctx: ContextEnvelope): Promise<ContextEnvelope> => {
  const r = await request<{ context?: ContextEnvelope } & ContextEnvelope>(
    "/api/community/context/heartbeat",
    {
      method: "POST",
      body: j(ctx),
    },
  );
  return r.context ?? r;
};

export const getCurrentContext = async (): Promise<ContextEnvelope | null> => {
  const r = await request<{ context?: ContextEnvelope | null }>("/api/community/context/current");
  return r.context ?? null;
};

export const logInteractionEvent = async (ev: InteractionEventIn): Promise<void> => {
  await request("/api/community/events", { method: "POST", body: j(ev) });
};

export const getUsageProfile = async (includeLowered = true): Promise<UsageProfileResult> => {
  const r = await request<{
    context_aware_enabled?: boolean;
    buckets?: UsageBucket[];
    items?: UsageBucket[];
    as_of?: string;
  }>(`/api/community/usage/profile?include_lowered=${includeLowered}`);
  return {
    context_aware_enabled: r.context_aware_enabled ?? true,
    buckets: r.buckets ?? r.items ?? [],
    as_of: r.as_of,
  };
};

export const lowerUsageTopic = async (
  topicKey: string,
): Promise<{ bucket?: UsageBucket; weight?: number }> =>
  request("/api/community/usage/lower", {
    method: "POST",
    body: j({ topic_key: topicKey }),
  });

export const restoreUsageTopic = async (
  topicKey: string,
): Promise<{ bucket?: UsageBucket; weight?: number }> =>
  request("/api/community/usage/restore", {
    method: "POST",
    body: j({ topic_key: topicKey }),
  });

export const recallUsageTopic = async (
  topicKey?: string,
  query?: string,
): Promise<{ recalled?: UsageBucket[]; matched?: UsageBucket[]; buckets?: UsageBucket[] }> =>
  request("/api/community/usage/recall", {
    method: "POST",
    body: j({
      ...(topicKey?.trim() ? { topic_key: topicKey.trim() } : {}),
      ...(query?.trim() ? { query: query.trim() } : {}),
    }),
  });

export const setUsageSettings = async (
  contextAwareEnabled: boolean,
): Promise<{ context_aware_enabled: boolean }> =>
  request("/api/community/usage/settings", {
    method: "PUT",
    body: j({ context_aware_enabled: contextAwareEnabled }),
  });

// ---------------------------------------------------------------- Impact Strip (Majlis)
export interface ImpactMetric {
  key: string;
  label: string;
  category: "win" | "honesty" | string;
  count: number;
  live_count: number;
  demo_count: number;
  has_demo_data: boolean;
  provenance: string;
  as_of: string;
}

export interface ImpactSummary {
  metrics: ImpactMetric[];
  as_of: string;
  source?: string;
}

export interface ImpactEventItem {
  id: string;
  metric_key: string;
  entity_type: string;
  entity_id: string;
  actor: string;
  summary: string;
  provenance: string;
  as_of: string;
}

export const getImpactSummary = async (): Promise<ImpactSummary> =>
  request<ImpactSummary>("/api/community/impact/summary");

export const getImpactEvents = async (metric: string, limit = 50): Promise<ImpactEventItem[]> =>
  (
    await request<{ events?: ImpactEventItem[] }>(
      `/api/community/impact/events?metric=${encodeURIComponent(metric)}&limit=${limit}`,
    )
  ).events ?? [];

// ---------------------------------------------------------------- Newcomer Starter Path (Job 1)
export interface ResidentCitation {
  post_id: string;
  author_owner: string;
  author_handle: string;
  group_id?: string | null;
  excerpt: string;
  provenance: string;
  as_of: string;
}

export interface StarterAnswer {
  answered: boolean;
  summary: string | null;
  citations: ResidentCitation[];
  honest_notice: string | null;
  provenance: string;
}

export interface StarterSuggestedGroup {
  id: string;
  name: string;
  handle: string;
  description: string;
  member_count: number;
  is_member: boolean;
  why_this: string;
  provenance: string;
  as_of: string;
}

export interface StarterPlanResult {
  draft_id: string;
  revision: number;
  snapshot_hash: string;
  district: string;
  languages: string[];
  weekly_need: string;
  question: string;
  answer: StarterAnswer;
  suggested_groups: StarterSuggestedGroup[];
  posted: boolean;
  auto_joined: boolean;
  provenance: string;
  as_of: string;
}

export interface StarterPostResult {
  post: Post;
  held: boolean;
  moderation_event?: ModerationEvent | null;
  rule_name?: string | null;
  reason?: string | null;
  answer: StarterAnswer;
  suggested_groups: StarterSuggestedGroup[];
  idempotent: boolean;
}

export const planStarter = async (input: {
  district: string;
  languages: string[];
  weekly_need: string;
  question: string;
}): Promise<StarterPlanResult> =>
  request<StarterPlanResult>("/api/community/starter/plan", {
    method: "POST",
    body: j(input),
  });

export const postStarter = async (input: {
  draft_id: string;
  snapshot_hash: string;
  group_id?: string | null;
  approved: boolean;
}): Promise<StarterPostResult> =>
  request<StarterPostResult>("/api/community/starter/post", {
    method: "POST",
    body: j(input),
  });

// ---------------------------------------------------------------- Helper Record (Stretch 4a)
export interface HelperRecord {
  handle: string;
  owner?: string;
  answers_cited: number;
  questions_resolved: number;
  thanks_received: number;
  has_demo_data: boolean;
  provenance: string;
  as_of: string;
}

export const getHelperRecord = async (handle: string): Promise<HelperRecord> =>
  (
    await request<{ record: HelperRecord }>(
      `/api/community/profiles/${encodeURIComponent(handle)}/helper-record`,
    )
  ).record;

export const thankHelper = async (
  handle: string,
  postId?: string,
  note?: string,
): Promise<{ thanked: boolean; helper_handle: string; thanks_received: number; record?: HelperRecord }> =>
  request(`/api/community/helpers/${encodeURIComponent(handle)}/thanks`, {
    method: "POST",
    body: j({
      ...(postId ? { post_id: postId } : {}),
      ...(note?.trim() ? { note: note.trim() } : {}),
    }),
  });

export const resolveQuestionHelper = async (
  postId: string,
  helperHandle: string,
): Promise<{ resolved: boolean; post_id: string; helper_handle: string; questions_resolved: number }> =>
  request(`/api/community/posts/${encodeURIComponent(postId)}/resolve-question`, {
    method: "POST",
    body: j({ helper_handle: helperHandle }),
  });

// ---------------------------------------------------------------- Maker Shop & Order Inbox (Stretch 4c)
export interface MakerItem {
  id: string;
  title: string;
  price_aed: number;
  unit_label: string;
  available: boolean;
  provenance?: string;
}

export interface MakerShop {
  id: string;
  owner: string;
  maker_handle: string;
  name: string;
  district: string;
  description: string;
  template_id: string;
  photo_url: string;
  campaign_posts: { template_id: string; photo_url: string; caption: string }[];
  licence_confirmed: boolean;
  licence_confirmed_at?: string | null;
  licence_badge: string;
  status: string;
  provenance: string;
  as_of: string;
  items: MakerItem[];
}

export interface MakerOrderLine {
  item_id: string;
  title: string;
  quantity: number;
  unit_price_aed: number;
  subtotal_aed: number;
}

export interface MakerOrder {
  id: string;
  shop_id: string;
  shop_name: string;
  district: string;
  buyer_owner: string;
  buyer_handle: string;
  maker_owner: string;
  maker_handle: string;
  items: MakerOrderLine[];
  total_aed: number;
  note: string;
  status: string;
  decline_reason: string;
  confirmed_by?: string | null;
  decided_at?: string | null;
  payment_status: null;
  status_note: string;
  provenance: string;
  as_of: string;
}

export const listMakerShops = async (): Promise<MakerShop[]> =>
  (await request<{ shops: MakerShop[] }>("/api/community/makers/shops")).shops ?? [];

export const confirmMakerLicence = async (shopId: string): Promise<MakerShop> =>
  (
    await request<{ shop: MakerShop }>(
      `/api/community/makers/shops/${encodeURIComponent(shopId)}/confirm-licence`,
      { method: "POST", body: j({ confirmed: true }) },
    )
  ).shop;

export const createMakerOrder = async (
  shopId: string,
  input: {
    items: { item_id: string; quantity: number }[];
    note?: string;
    approved: boolean;
    approved_total_aed: number;
  },
): Promise<MakerOrder> =>
  (
    await request<{ order: MakerOrder }>(
      `/api/community/makers/shops/${encodeURIComponent(shopId)}/orders`,
      { method: "POST", body: j(input) },
    )
  ).order;

export const listMakerOrders = async (): Promise<{
  inbox_orders: MakerOrder[];
  placed_orders: MakerOrder[];
}> =>
  request<{ inbox_orders: MakerOrder[]; placed_orders: MakerOrder[] }>(
    "/api/community/makers/orders",
  );

export const decideMakerOrder = async (
  orderId: string,
  decision: "confirm" | "decline",
  reason?: string,
): Promise<MakerOrder> =>
  (
    await request<{ order: MakerOrder }>(
      `/api/community/makers/orders/${encodeURIComponent(orderId)}/decide`,
      {
        method: "POST",
        body: j({ decision, ...(reason?.trim() ? { reason: reason.trim() } : {}) }),
      },
    )
  ).order;

// ---------------------------------------------------------------- Volunteer On-Call Board (Stretch 4d)
export interface VolunteerMatch {
  owner: string;
  handle: string;
  district: string;
  skills: string[];
  matched_skills: string[];
  provenance?: string;
}

export interface HelpRequestItem {
  id: string;
  requester_owner: string;
  requester_handle: string;
  district: string;
  need_text: string;
  skills: string[];
  needed_by: string;
  expires_at: string;
  status: string;
  proposed_volunteers: VolunteerMatch[];
  approved_volunteers: string[];
  accepted_by?: string | null;
  accepted_by_handle?: string | null;
  resolved_at?: string | null;
  provenance: string;
  as_of: string;
}

export const upsertVolunteer = async (input: {
  district: string;
  skills: string[];
  available: boolean;
}): Promise<{ volunteer: unknown }> =>
  request("/api/community/volunteers/me", { method: "PUT", body: j(input) });

export const listHelpRequests = async (): Promise<HelpRequestItem[]> =>
  (await request<{ help_requests: HelpRequestItem[] }>("/api/community/help-requests"))
    .help_requests ?? [];

export const createHelpRequest = async (input: {
  district: string;
  need_text: string;
  skills: string[];
  needed_by: string;
  expires_at: string;
}): Promise<HelpRequestItem> =>
  (
    await request<{ help_request: HelpRequestItem }>("/api/community/help-requests", {
      method: "POST",
      body: j(input),
    })
  ).help_request;

export const approveVolunteerContact = async (
  reqId: string,
  volunteerOwners: string[],
): Promise<HelpRequestItem> =>
  (
    await request<{ help_request: HelpRequestItem }>(
      `/api/community/help-requests/${encodeURIComponent(reqId)}/approve-contact`,
      { method: "POST", body: j({ volunteer_owners: volunteerOwners }) },
    )
  ).help_request;

export const respondHelpRequest = async (
  reqId: string,
  decision: "accept" | "decline",
): Promise<HelpRequestItem> =>
  (
    await request<{ help_request: HelpRequestItem }>(
      `/api/community/help-requests/${encodeURIComponent(reqId)}/respond`,
      { method: "POST", body: j({ decision }) },
    )
  ).help_request;

export const resolveHelpRequest = async (reqId: string): Promise<HelpRequestItem> =>
  (
    await request<{ help_request: HelpRequestItem }>(
      `/api/community/help-requests/${encodeURIComponent(reqId)}/resolve`,
      { method: "POST" },
    )
  ).help_request;
