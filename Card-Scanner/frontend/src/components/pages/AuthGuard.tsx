"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";

import Header from "@/components/header/header";
import Button from "@/components/ui/Button";
import LoadingSpinner from "@/components/ui/LoadingSpinner";
import { getToken, hasAccountOnDevice } from "@/lib/session";
import { getMe } from "@/services/api";

const PUBLIC_PAGES = ["/", "/landing", "/login", "/signup"];

export default function AuthGuard({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const isPublic = PUBLIC_PAGES.includes(pathname);

  // The token the server has confirmed, so we only ask once per session.
  const [verified, setVerified] = useState<string | null>(null);
  const [ready, setReady] = useState<string | null>(null);
  const [offline, setOffline] = useState(false);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;
    const token = getToken();
    setOffline(false);
    const isMarketingPage = pathname === "/" || pathname === "/landing";

    if (!token) {
      if (isPublic) setReady(pathname);
      else router.replace(hasAccountOnDevice() ? "/login" : "/signup");
      return;
    }

    if (isPublic && (pathname === "/login" || pathname === "/signup")) {
      router.replace("/scan");
      return;
    }

    if (isMarketingPage) return;

    if (token === verified) return;

    getMe()
      .then(() => {
        if (!cancelled) setVerified(token);
      })
      .catch(() => {
        // A 401 has already cleared the session and redirected.
        // Anything else means the server could not be reached.
        if (!cancelled && getToken()) setOffline(true);
      });

    return () => {
      cancelled = true;
    };
  }, [pathname, isPublic, verified, attempt, router]);

  const isMarketingPage = pathname === "/" || pathname === "/landing";
  const allowed = isPublic
    ? isMarketingPage || (ready === pathname && !getToken())
    : verified !== null && verified === getToken();

  if (offline) {
    return (
      <div className="min-h-dvh flex flex-col items-center justify-center gap-4 px-6 text-center">
        <h1 className="font-display text-2xl font-bold">
          Can&apos;t reach the server
        </h1>
        <p className="text-gray-600">
          Check your connection, then try again.
        </p>
        <Button onClick={() => setAttempt((n) => n + 1)}>Try again</Button>
      </div>
    );
  }

  if (!allowed) {
    return (
      <div className="min-h-dvh flex items-center justify-center">
        <LoadingSpinner size="lg" text="Loading..." />
      </div>
    );
  }

  if (isPublic) return <>{children}</>;

  return (
    <>
      <Header />
      <main className="max-w-6xl mx-auto px-3 sm:px-6 pt-5 sm:pt-8 pb-28 md:pb-12">
        {children}
      </main>
    </>
  );
}
