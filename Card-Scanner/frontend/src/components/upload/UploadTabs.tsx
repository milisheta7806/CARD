"use client";

import React, { useState } from "react";
import { Camera, FileText, Link } from "lucide-react";
import { cn } from "@/lib/utils";
import ScanUploader from "./ScanUploader";
import PdfUploader from "./PdfUploader";


type TabType = "scan" | "pdf";

const tabs = [
  { id: "scan" as TabType, label: "Scan", icon: Camera },
  { id: "pdf" as TabType, label: "PDF", icon: FileText },
];

export default function UploadTabs() {
  const [activeTab, setActiveTab] = useState<TabType>("scan");

  return (
    <div className="w-full max-w-2xl mx-auto">
      {/* Tabs */}
      <div className="flex gap-1 rounded-xl bg-gray-100 p-1 mb-6">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;

          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={cn(
                "flex-1 flex items-center justify-center gap-2 rounded-lg py-2.5 text-sm font-semibold transition-colors",
                isActive
                  ? "bg-white text-primary-700 shadow-sm"
                  : "text-gray-500 hover:text-gray-700"
              )}
            >
              <Icon className="h-4 w-4" />
              {tab.label}
            </button>
          );
        })}
      </div>

      {/* Tab Content */}
      <div className="mt-4">
        {activeTab === "scan" && <ScanUploader />}
        {activeTab === "pdf" && <PdfUploader />}
      </div>
    </div>
  );
}