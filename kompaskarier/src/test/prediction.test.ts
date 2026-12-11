import { describe, expect, it } from "vitest";
import { compositeProfile, likertToScores, matchScore, rankProfessions, skillGap } from "@/services/prediction";

const p = { id: 1, name: "X", description: "", targets: { a: 80, b: 60 }, weights: { a: 3, b: 1 } };

describe("prediksi KompasKarier", () => {
  it("komposit memakai bobot 20% akademik dan 80% asesmen", () => {
    expect(compositeProfile({ a: 100 }, { a: 50 }, ["a"])).toEqual({ a: 60 });
  });
  it("Likert 1 = 0 dan 5 = 100", () => {
    expect(likertToScores({ 1: 1, 2: 5 }, [{ id: 1, skill: "a" }, { id: 2, skill: "b" }])).toEqual({ a: 0, b: 100 });
  });
  it("kecocokan 100 bila semua target terpenuhi, turun sesuai gap tertimbang", () => {
    expect(matchScore({ a: 90, b: 70 }, p)).toBe(100);
    expect(matchScore({ a: 40, b: 60 }, p)).toBe(70);
  });
  it("mengembalikan 3 profesi teratas", () => {
    const ps = [1, 2, 3, 4, 5].map((id) => ({ ...p, id, targets: { a: id * 20, b: 0 } }));
    expect(rankProfessions({ a: 50 }, ps).map((r) => r.professionId)).toEqual([1, 2, 3]);
  });
  it("skill gap diurutkan dari yang terbesar", () => {
    expect(skillGap({ a: 70, b: 0 }, p)[0]?.skill).toBe("b");
  });
});
