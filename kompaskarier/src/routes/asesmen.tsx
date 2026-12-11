import { createFileRoute } from "@tanstack/react-router";
import { AssessmentPage } from "@/components/pages/AssessmentPage";

export const Route = createFileRoute("/asesmen")({
  head: () => ({
    meta: [
      { title: "Asesmen Karier — KompasKarier" },
      { name: "description", content: "Asesmen Karier di KompasKarier, sistem prediksi karier mahasiswa Sains Data." },
      { property: "og:title", content: "Asesmen Karier — KompasKarier" },
      { property: "og:description", content: "Asesmen Karier di KompasKarier." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: Page,
});
function Page() { return <AssessmentPage />; }
