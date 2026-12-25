import { ScanLine } from "lucide-react";

// Shared layout for the two signed-out screens.
export default function AuthShell({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle: string;
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-2">
      <aside className="bg-primary-900 text-white px-6 py-5 lg:p-12 flex flex-col lg:justify-between">
        <div className="flex items-center gap-2.5">
          <span className="w-9 h-9 rounded-lg bg-accent-400 text-primary-950 flex items-center justify-center">
            <ScanLine className="h-5 w-5" />
          </span>
          <span className="font-display text-lg font-bold">Card Scanner</span>
        </div>

        {/* Illustration: a sample card being scanned */}
        <div aria-hidden="true" className="hidden lg:block mx-auto w-full max-w-sm">
          <div className="relative h-52 rounded-2xl bg-white text-gray-900 p-6 shadow-2xl -rotate-3 flex flex-col justify-between">
            <div>
              <p className="font-display text-2xl font-bold">Asha Rao</p>
              <p className="text-sm text-gray-500">Product Designer</p>
            </div>
            <div className="text-sm text-gray-600 leading-6">
              <p className="font-semibold text-primary-700">Example Studio</p>
              <p>asha@example.com</p>
              <p>www.example.com</p>
            </div>
            <div className="absolute -left-4 -right-4 top-4 h-0.5 rounded bg-accent-400 shadow-[0_0_18px_4px_rgba(247,188,47,0.55)] animate-scan" />
          </div>
        </div>

        <p className="hidden lg:block font-display text-3xl font-semibold leading-tight max-w-md">
          Point, scan, saved. Every contact you meet, in one place.
        </p>
      </aside>

      <main className="flex items-center justify-center px-5 py-10">
        <div className="w-full max-w-sm">
          <h1 className="text-3xl font-bold text-gray-900">{title}</h1>
          <p className="text-gray-600 mt-2 mb-8">{subtitle}</p>
          {children}
        </div>
      </main>
    </div>
  );
}
