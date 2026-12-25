"use client";

import Link from "next/link";
import {
  ArrowRight,
  Camera,
  Check,
  FileDown,
  FileText,
  LockKeyhole,
  Mail,
  Phone,
  QrCode,
  ScanLine,
  Search,
  ShieldCheck,
  Sparkles,
  Upload,
  UserRound,
} from "lucide-react";

const features = [
  {
    icon: Camera,
    title: "Scan with your camera",
    description: "Capture both sides of a business card using your phone or desktop camera.",
  },
  {
    icon: FileText,
    title: "Upload a PDF",
    description: "Import cards from PDF documents without manually entering each detail.",
  },
  {
    icon: Sparkles,
    title: "Automatic extraction",
    description: "Get names, companies, email addresses, phone numbers and websites extracted.",
  },
  {
    icon: Search,
    title: "Find cards quickly",
    description: "Search your saved contacts by name, company, email, phone or address.",
  },
  {
    icon: QrCode,
    title: "Capture QR links",
    description: "QR codes found on cards are stored alongside the extracted contact details.",
  },
  {
    icon: FileDown,
    title: "Export your contacts",
    description: "Download your cards as PDF or spreadsheet files when you need to share them.",
  },
];

const steps = [
  {
    number: "01",
    title: "Upload or scan",
    description: "Take a photo or choose a PDF containing one or more business cards.",
  },
  {
    number: "02",
    title: "Review details",
    description: "Check the extracted information and correct any details before saving.",
  },
  {
    number: "03",
    title: "Save and organize",
    description: "Keep every contact in your account and find it whenever you need it.",
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-dvh overflow-hidden bg-white text-gray-900">
      <header className="absolute inset-x-0 top-0 z-50">
        <div className="mx-auto flex h-20 max-w-7xl items-center justify-between px-5 sm:px-8">
          <Link href="/" className="flex items-center gap-2.5 text-white">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-accent-400 text-primary-950">
              <ScanLine className="h-5 w-5" />
            </span>
            <span className="font-display text-xl font-bold">Card Scanner</span>
          </Link>

          <nav className="hidden items-center gap-8 text-sm font-medium text-primary-100 md:flex">
            <a href="#features" className="transition-colors hover:text-white">Features</a>
            <a href="#how-it-works" className="transition-colors hover:text-white">How it works</a>
            <a href="#security" className="transition-colors hover:text-white">Security</a>
          </nav>

          <div className="flex items-center gap-2">
            <Link
              href="/login"
              className="hidden rounded-lg px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-white/10 sm:block"
            >
              Sign in
            </Link>
            <Link
              href="/signup"
              className="rounded-lg bg-accent-400 px-4 py-2.5 text-sm font-bold text-primary-950 transition-colors hover:bg-accent-300"
            >
              Get started
            </Link>
          </div>
        </div>
      </header>

      <main>
        <section className="relative overflow-hidden bg-primary-900 px-5 pb-16 pt-32 text-white sm:px-8 sm:pb-24 sm:pt-36">
          <div className="absolute -left-28 top-20 h-72 w-72 animate-soft-pulse rounded-full bg-primary-700/40 blur-3xl" />
          <div className="absolute -right-20 top-32 h-80 w-80 animate-soft-pulse rounded-full bg-accent-400/10 blur-3xl" />

          <div className="relative mx-auto grid max-w-7xl items-center gap-14 lg:grid-cols-[1fr_0.9fr]">
            <div className="animate-fade-up">
              <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-primary-700 bg-primary-800/70 px-3 py-1.5 text-xs font-semibold text-primary-100">
                <Sparkles className="h-3.5 w-3.5 text-accent-400" />
                Fast, organized and always within reach
              </div>
              <h1 className="max-w-3xl font-display text-5xl font-bold leading-[0.98] sm:text-6xl lg:text-[72px]">
                Every business card,{" "}
                <span className="text-accent-400">saved smartly.</span>
              </h1>
              <p className="mt-6 max-w-xl text-lg leading-8 text-primary-100">
                Scan or upload a card, review the extracted details and keep every
                contact organized in one secure dashboard.
              </p>
              <div className="mt-8 flex flex-col gap-3 sm:flex-row">
                <Link
                  href="/signup"
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-accent-400 px-6 py-3.5 font-bold text-primary-950 shadow-lg shadow-black/10 transition-transform hover:-translate-y-0.5"
                >
                  Start scanning free
                  <ArrowRight className="h-5 w-5" />
                </Link>
                <a
                  href="#how-it-works"
                  className="inline-flex items-center justify-center rounded-xl border border-primary-600 px-6 py-3.5 font-semibold text-white transition-colors hover:bg-white/10"
                >
                  See how it works
                </a>
              </div>
              <div className="mt-7 flex flex-wrap gap-x-6 gap-y-2 text-sm text-primary-200">
                {["No manual typing", "Camera & PDF support", "Secure account"].map((item) => (
                  <span key={item} className="flex items-center gap-1.5">
                    <Check className="h-4 w-4 text-accent-400" />
                    {item}
                  </span>
                ))}
              </div>
            </div>

            <div className="relative mx-auto w-full max-w-lg animate-fade-in lg:max-w-none">
              <div className="absolute -inset-5 rotate-3 animate-soft-pulse rounded-[2rem] bg-accent-400/10" />
              <div className="relative animate-float rounded-[1.75rem] border border-white/10 bg-white p-3 shadow-2xl sm:p-4">
                <div className="rounded-[1.25rem] bg-gray-50 p-4 sm:p-6">
                  <div className="mb-5 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary-900 text-white">
                        <ScanLine className="h-4 w-4" />
                      </span>
                      <div>
                        <p className="text-sm font-bold text-gray-900">New business card</p>
                        <p className="text-xs text-gray-500">Review extracted details</p>
                      </div>
                    </div>
                    <span className="rounded-full bg-green-100 px-2.5 py-1 text-xs font-bold text-green-700">Ready</span>
                  </div>

                  <div className="relative mb-5 rounded-2xl bg-primary-950 p-5 text-white shadow-lg">
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="font-display text-xl font-bold">Asha Rao</p>
                        <p className="mt-1 text-xs text-primary-200">Product Designer</p>
                      </div>
                      <div className="h-10 w-10 rounded-lg bg-accent-400/90" />
                    </div>
                    <div className="mt-7 space-y-1 text-xs text-primary-100">
                      <p>Example Studio</p>
                      <p>asha@example.com · +91 98765 43210</p>
                    </div>
                    <div className="absolute left-0 right-0 top-[38%] h-0.5 animate-scan-product bg-accent-400 shadow-[0_0_16px_3px_rgba(247,188,47,0.65)]" />
                  </div>

                  <div className="grid grid-cols-2 gap-3">
                    {[
                      [UserRound, "Asha Rao"],
                      [Phone, "+91 98765 43210"],
                      [Mail, "asha@example.com"],
                      [FileText, "Example Studio"],
                    ].map(([Icon, text]) => (
                      <div key={String(text)} className="flex min-w-0 items-center gap-2 rounded-xl border border-gray-200 bg-white px-3 py-3 text-xs text-gray-700">
                        <Icon className="h-4 w-4 shrink-0 text-primary-600" />
                        <span className="truncate">{String(text)}</span>
                      </div>
                    ))}
                  </div>
                  <button className="mt-4 flex w-full items-center justify-center gap-2 rounded-xl bg-primary-700 py-3 text-sm font-bold text-white">
                    <Check className="h-4 w-4" />
                    Save card
                  </button>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section id="features" className="px-5 py-20 sm:px-8 sm:py-24">
          <div className="mx-auto max-w-7xl">
            <div className="mx-auto max-w-2xl text-center">
              <p className="text-sm font-bold uppercase tracking-[0.18em] text-primary-600">Everything you need</p>
              <h2 className="mt-3 font-display text-4xl font-bold sm:text-5xl">From card to contact in seconds</h2>
              <p className="mt-5 text-lg leading-8 text-gray-600">
                Replace manual entry and scattered notes with one organized digital card library.
              </p>
            </div>

            <div className="mt-12 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
              {features.map(({ icon: Icon, title, description }, index) => (
                <article
                  key={title}
                  className="animate-fade-up rounded-2xl border border-gray-200 bg-white p-6 transition-all duration-300 hover:-translate-y-1 hover:border-primary-200 hover:shadow-xl hover:shadow-primary-900/5"
                  style={{ animationDelay: `${index * 90}ms` }}
                >
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-primary-100 text-primary-700">
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="mt-5 font-display text-xl font-bold">{title}</h3>
                  <p className="mt-2 leading-7 text-gray-600">{description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section id="how-it-works" className="bg-gray-50 px-5 py-20 sm:px-8 sm:py-24">
          <div className="mx-auto max-w-7xl">
            <div className="grid items-end gap-6 lg:grid-cols-2">
              <div>
                <p className="text-sm font-bold uppercase tracking-[0.18em] text-primary-600">How it works</p>
                <h2 className="mt-3 max-w-xl font-display text-4xl font-bold sm:text-5xl">Three simple steps. No spreadsheet required.</h2>
              </div>
              <p className="max-w-xl text-lg leading-8 text-gray-600 lg:justify-self-end">
                From first capture to searchable contact, Card Scanner keeps the workflow quick and simple.
              </p>
            </div>

            <div className="mt-12 grid gap-5 lg:grid-cols-3">
              {steps.map((step, index) => (
                <article
                  key={step.number}
                  className="relative animate-fade-up rounded-2xl border border-gray-200 bg-white p-7"
                  style={{ animationDelay: `${index * 120}ms` }}
                >
                  {index < steps.length - 1 && (
                    <div className="absolute right-[-21px] top-10 z-10 hidden h-px w-10 bg-primary-200 lg:block" />
                  )}
                  <span className="font-display text-4xl font-bold text-primary-200">{step.number}</span>
                  <h3 className="mt-5 font-display text-2xl font-bold">{step.title}</h3>
                  <p className="mt-3 leading-7 text-gray-600">{step.description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section id="security" className="px-5 py-20 sm:px-8 sm:py-24">
          <div className="mx-auto grid max-w-7xl items-center gap-10 rounded-[2rem] bg-primary-900 px-6 py-10 text-white sm:px-10 lg:grid-cols-[0.85fr_1.15fr] lg:px-14 lg:py-14">
            <div>
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-accent-400 text-primary-950">
                <ShieldCheck className="h-6 w-6" />
              </div>
              <h2 className="mt-6 font-display text-4xl font-bold">Your contacts stay yours.</h2>
              <p className="mt-4 max-w-lg leading-8 text-primary-100">
                Every card is connected to your account, so your saved contacts remain private and accessible when you sign in.
              </p>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              {[
                [LockKeyhole, "Account-based access", "Cards are available only to your signed-in account."],
                [Upload, "Easy upload flow", "Choose a clear photo or PDF and start saving immediately."],
              ].map(([Icon, title, text]) => (
                <div key={String(title)} className="rounded-2xl border border-primary-700 bg-primary-800/60 p-5">
                  <Icon className="h-5 w-5 text-accent-400" />
                  <h3 className="mt-4 font-display text-lg font-bold">{String(title)}</h3>
                  <p className="mt-2 text-sm leading-6 text-primary-100">{String(text)}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="px-5 pb-20 sm:px-8 sm:pb-24">
          <div className="mx-auto max-w-4xl text-center">
            <h2 className="font-display text-4xl font-bold sm:text-5xl">Ready to clean up your card pile?</h2>
            <p className="mx-auto mt-5 max-w-2xl text-lg leading-8 text-gray-600">
              Create an account and turn the next business card you receive into an organized digital contact.
            </p>
            <Link
              href="/signup"
              className="mt-8 inline-flex items-center gap-2 rounded-xl bg-primary-700 px-7 py-4 font-bold text-white shadow-lg shadow-primary-900/15 transition-colors hover:bg-primary-800"
            >
              Create your account
              <ArrowRight className="h-5 w-5" />
            </Link>
          </div>
        </section>
      </main>

      <footer className="border-t border-gray-200 px-5 py-8 sm:px-8">
        <div className="mx-auto flex max-w-7xl flex-col gap-5 sm:flex-row sm:items-center sm:justify-between">
          <Link href="/" className="flex items-center gap-2.5 text-primary-900">
            <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary-900 text-accent-400">
              <ScanLine className="h-4 w-4" />
            </span>
            <span className="font-display font-bold">Card Scanner</span>
          </Link>
          <p className="text-sm text-gray-500">Scan, save and organize business cards.</p>
          <div className="flex gap-5 text-sm font-semibold text-gray-600">
            <Link href="/login" className="hover:text-primary-700">Sign in</Link>
            <Link href="/signup" className="hover:text-primary-700">Create account</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
