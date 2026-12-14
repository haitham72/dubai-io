"""Single source of the daily feed's display name (R3.5 / D30).

Interim value until the Dubai Daybook checks (trademark, app stores, domain)
complete. "Today" stays the navigation label; this names the feed itself.
TypeScript twin: packages/design-tokens FEED_NAME — tests fail if the two
drift apart, so the final rename stays a value swap on both sides.
"""

FEED_NAME = "Daily feed"
