"use client";

import { useRouter } from "next/navigation";
import { LogOut } from "lucide-react";

import { clearSession } from "@/lib/session";
import { logoutUser } from "@/services/api";

export default function LogoutButton() {
  const router = useRouter();

  const handleLogout = () => {
    // Tell the server, but never make the user wait for it.
    logoutUser().catch(() => {});
    clearSession();
    router.replace("/login");
  };

  return (
    <button
      type="button"
      onClick={handleLogout}
      className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-primary-100 transition-colors hover:bg-white/10 hover:text-white"
    >
      <LogOut className="h-4 w-4" />
      Log out
    </button>
  );
}
