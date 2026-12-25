import type { Metadata, Viewport } from "next";
import "@fontsource-variable/inter";
import "@fontsource-variable/bricolage-grotesque";
import "./globals.css";

import AuthGuard from "@/components/pages/AuthGuard";

export const metadata: Metadata = {
  title: "Card Scanner",
  description: "Scan, upload and manage business cards easily",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
  viewportFit: "cover",
  themeColor: "#0e3936",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="font-sans bg-gray-50 min-h-screen">
        <AuthGuard>{children}</AuthGuard>
      </body>
    </html>
  );
}
