import { createFileRoute } from "@tanstack/react-router";
import { DashboardPage } from "@/components/pages/DashboardPage";

export const Route = createFileRoute("/dashboard")({
  head: () => ({
    meta: [
      { title: "Dashboard — KompasKarier" },
      { name: "description", content: "Dashboard di KompasKarier, sistem prediksi karier mahasiswa Sains Data." },
      { property: "og:title", content: "Dashboard — KompasKarier" },
      { property: "og:description", content: "Dashboard di KompasKarier." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: Page,
});
function Page() { return <DashboardPage />; }
