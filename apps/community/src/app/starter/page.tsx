"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import NewcomerStarter from "@/components/NewcomerStarter";
import { isSignedIn } from "@/lib/session";

export default function StarterPage() {
  const [signedIn, setSignedIn] = useState<boolean | null>(null);

  useEffect(() => {
    setSignedIn(isSignedIn());
  }, []);

  if (signedIn === false) {
    return (
      <section>
        <h1>Newcomer Starter</h1>
        <div className="notice" role="status">
          Sign in first so your district, languages, and question stay tied to your account.{" "}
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
      <h1>Newcomer Starter</h1>
      <p className="sub">Settle in with resident-cited answers and suggested groups.</p>
      <NewcomerStarter />
    </section>
  );
}
