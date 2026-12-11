import { createFileRoute } from "@tanstack/react-router";
import { ResultPage } from "@/components/pages/ResultPage";

export const Route = createFileRoute("/hasil/$id")({
  head: () => ({
    meta: [
      { title: "Hasil Rekomendasi — KompasKarier" },
      { name: "description", content: "Rekomendasi profesi, analisis skill gap, dan kegiatan pengembangan." },
      { property: "og:title", content: "Hasil Rekomendasi — KompasKarier" },
      { property: "og:description", content: "Rekomendasi profesi data untukmu." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
      { name: "robots", content: "noindex" },
    ],
  }),
  component: Page,
});

function Page() {
  const { id } = Route.useParams();
  return <ResultPage id={Number(id)} />;
}
