import { createFileRoute } from "@tanstack/react-router";
import { AuthForm } from "@/components/AuthForm";

export const Route = createFileRoute("/login")({
  head: () => ({
    meta: [
      { title: "Masuk — KompasKarier" },
      { name: "description", content: "Masuk di KompasKarier, sistem prediksi karier mahasiswa Sains Data." },
      { property: "og:title", content: "Masuk — KompasKarier" },
      { property: "og:description", content: "Masuk di KompasKarier." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: Page,
});
function Page() { return <AuthForm mode="login" />; }
