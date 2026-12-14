"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import VolunteerBoard from "@/components/VolunteerBoard";
import * as api from "@/lib/api";
import { isSignedIn } from "@/lib/session";

export default function VolunteersPage() {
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
        <h1>Volunteer On-Call Board</h1>
        <div className="notice" role="status">
          Sign in to request neighbour help or volunteer in your district.{" "}
          <Link href="/signin">Sign in</Link>
        </div>
      </section>
    );
  }

  return (
    <section>
      <p>
        <Link href="/">← Feed</Link>
      </p>
      <h1>Volunteer On-Call Board</h1>
      <p className="sub">Opt-in neighbourhood helpers matched by district and skills.</p>
      <VolunteerBoard viewerOwner={viewerOwner} />
    </section>
  );
}
