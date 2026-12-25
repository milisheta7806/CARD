"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { CreditCard, ScanLine, User } from "lucide-react";

import LogoutButton from "@/components/pages/LogoutButton";
import { cn } from "@/lib/utils";

const links = [
  { href: "/scan", label: "Scan", icon: ScanLine },
  { href: "/cards", label: "My cards", icon: CreditCard },
  { href: "/profile", label: "Profile", icon: User },
];

export default function Header() {
  const pathname = usePathname();

  return (
    <>
      <header className="sticky top-0 z-40 bg-primary-900 text-white safe-pt">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link href="/scan" className="flex items-center gap-2.5">
            <span className="w-9 h-9 rounded-lg bg-accent-400 text-primary-950 flex items-center justify-center">
              <ScanLine className="h-5 w-5" />
            </span>
            <span className="font-display text-lg font-bold">Card Scanner</span>
          </Link>

          <div className="flex items-center gap-1">
            <nav className="hidden md:flex items-center gap-1 mr-3">
              {links.map(({ href, label }) => (
                <Link
                  key={href}
                  href={href}
                  aria-current={pathname === href ? "page" : undefined}
                  className={cn(
                    "rounded-lg px-4 py-2 text-sm font-medium transition-colors",
                    pathname === href
                      ? "bg-white text-primary-900"
                      : "text-primary-100 hover:bg-white/10"
                  )}
                >
                  {label}
                </Link>
              ))}
            </nav>
            <LogoutButton />
          </div>
        </div>
      </header>

      {/* Mobile: thumb-reach tab bar */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 z-40 grid grid-cols-3 border-t border-gray-200 bg-white safe-pb">
        {links.map(({ href, label, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            aria-current={pathname === href ? "page" : undefined}
            className={cn(
              "flex flex-col items-center gap-1 py-2.5 text-xs font-medium",
              pathname === href ? "text-primary-700" : "text-gray-500"
            )}
          >
            <span
              className={cn(
                "rounded-full px-4 py-1",
                pathname === href && "bg-primary-100"
              )}
            >
              <Icon className="h-5 w-5" />
            </span>
            {label}
          </Link>
        ))}
      </nav>
    </>
  );
}
