import UploadTabs from "@/components/upload/UploadTabs";

export default function HomePage() {
  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-6 px-1">
        <h1 className="text-3xl sm:text-4xl font-bold text-gray-900">
          Add a business card
        </h1>
        <p className="mt-2 text-gray-600">
          Scan it with your camera or upload a PDF. The details are filled in
          for you to check.
        </p>
      </div>

      <div className="rounded-2xl border border-gray-200 bg-white p-4 sm:p-8 shadow-sm">
        <UploadTabs />
      </div>
    </div>
  );
}
