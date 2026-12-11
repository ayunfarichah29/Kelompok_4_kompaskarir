import { createFileRoute } from "@tanstack/react-router";
import { AuthForm } from "@/components/AuthForm";

export const Route = createFileRoute("/register")({
  head: () => ({
    meta: [
      { title: "Daftar — KompasKarier" },
      { name: "description", content: "Daftar di KompasKarier, sistem prediksi karier mahasiswa Sains Data." },
      { property: "og:title", content: "Daftar — KompasKarier" },
      { property: "og:description", content: "Daftar di KompasKarier." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: Page,
});
function Page() { return <AuthForm mode="register" />; }
