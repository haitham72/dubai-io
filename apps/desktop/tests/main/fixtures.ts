// Synthetic fixtures for desktop main-process tests. No real personal data:
// the bearer token and owner below are fake values for the isolated test owner.
export const SYNTHETIC_HOOK_TOKEN = "synthetic-bearer-token-not-real";

export const SYNTHETIC_HOOK_INPUT = {
  model: "claude-sonnet",
  token: SYNTHETIC_HOOK_TOKEN,
  url: "http://127.0.0.1:8000/mcp",
  owner: "karim",
};
