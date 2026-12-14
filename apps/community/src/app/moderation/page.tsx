"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import ModeratorQueuePanel from "@/components/ModeratorQueuePanel";
import * as api from "@/lib/api";
import { isSignedIn } from "@/lib/session";

export default function ModerationPage() {
  const [signedIn, setSignedIn] = useState<boolean | null>(null);
  const [viewerOwner, setViewerOwner] = useState<string | null>(null);
  const [releasedBanner, setReleasedBanner] = useState<string | null>(null);

  useEffect(() => {
    if (!isSignedIn()) {
      setSignedIn(false);
      return;
    }
    setSignedIn(true);
    api
      .getMyProfile()
      .then((p) => setViewerOwner(p?.owner ?? null))
      .catch(() => setViewerOwner(null));
  }, []);

  if (signedIn === false) {
    return (
      <section>
        <h1>Moderation Queue</h1>
        <div className="notice" role="status">
          Sign in to review held posts or track your appeals. <Link href="/signin">Sign in</Link>
        </div>
      </section>
    );
  }

  return (
    <section>
      <p>
        <Link href="/">← Feed</Link>
      </p>
      <h1>Moderation Queue</h1>
      <p className="sub">Every held post shows its rule, reason text, and author appeal. Humans decide.</p>
      {releasedBanner && (
        <div className="notice" role="status">
          {releasedBanner} <Link href="/">View live in Feed</Link>
        </div>
      )}
      <ModeratorQueuePanel
        viewerOwner={viewerOwner}
        onResolved={(_id, decision) => {
          if (decision === "release") {
            setReleasedBanner("Post released — it is now live in the feed.");
          } else if (decision === "uphold") {
            setReleasedBanner("Hold upheld — the post remains hidden from public surfaces.");
          } else {
            setReleasedBanner("Clarification requested from the author.");
          }
        }}
      />
    </section>
  );
}
