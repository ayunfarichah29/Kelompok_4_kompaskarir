import { createFileRoute } from "@tanstack/react-router";
import { AdminPage } from "@/components/pages/AdminPage";

export const Route = createFileRoute("/admin")({
  head: () => ({
    meta: [
      { title: "Panel Admin — KompasKarier" },
      { name: "description", content: "Panel Admin di KompasKarier, sistem prediksi karier mahasiswa Sains Data." },
      { property: "og:title", content: "Panel Admin — KompasKarier" },
      { property: "og:description", content: "Panel Admin di KompasKarier." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: Page,
});
function Page() { return <AdminPage />; }
