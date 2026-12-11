import { createFileRoute } from "@tanstack/react-router";
import { ProfilePage } from "@/components/pages/ProfilePage";

export const Route = createFileRoute("/profil")({
  head: () => ({
    meta: [
      { title: "Profil Mahasiswa — KompasKarier" },
      { name: "description", content: "Profil Mahasiswa di KompasKarier, sistem prediksi karier mahasiswa Sains Data." },
      { property: "og:title", content: "Profil Mahasiswa — KompasKarier" },
      { property: "og:description", content: "Profil Mahasiswa di KompasKarier." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: Page,
});
function Page() { return <ProfilePage />; }
