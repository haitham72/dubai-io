"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import MakerInbox from "@/components/MakerInbox";
import * as api from "@/lib/api";
import { isSignedIn } from "@/lib/session";

export default function MakersPage() {
  const [signedIn, setSignedIn] = useState<boolean | null>(null);
  const [viewerOwner, setViewerOwner] = useState<string | null>(null);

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
        <h1>Local Makers</h1>
        <div className="notice" role="status">
          Sign in to browse local maker shops or manage order requests. <Link href="/signin">Sign in</Link>
        </div>
      </section>
    );
  }

  return (
    <section>
      <p>
        <Link href="/">← Feed</Link>
      </p>
      <h1>Local Makers</h1>
      <p className="sub">Fixed-price neighbourhood maker shops with explicit order requests.</p>
      <MakerInbox viewerOwner={viewerOwner} />
    </section>
  );
}
