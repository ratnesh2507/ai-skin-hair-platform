function calculateHairScore(answers) {
  const scores = {
    oily: 0,
    dry: 0,
    normal: 0,
    damage: 0,
    hairfall: 0,
    dandruff: 0,
  };

  // Q1 — scalp oiliness (values: "oily", "normal", "dry")
  if (answers.q1 === "oily") scores.oily += 4; // "Same day" maps oily+4, "2 days" maps oily+2
  if (answers.q1 === "normal") scores.normal += 2;
  if (answers.q1 === "dry") scores.dry += 3;

  // Q2 — hair fall (values: "hairfall" for all, differentiated by label index — not scoreable by value alone)
  // Since all options share value "hairfall", we can't differentiate weight here.
  // Score a flat +2 to flag hairfall concern
  if (answers.q2 === "hairfall") scores.hairfall += 2;

  // Q3 — dandruff (values: "dandruff" for all)
  if (answers.q3 === "dandruff") scores.dandruff += 2;

  // Q4 — heat styling (values: "damage" for all)
  if (answers.q4 === "damage") scores.damage += 2;

  // Q5 — hair texture (values: "normal", "dry", "oily")
  if (answers.q5 === "normal") scores.normal += 2;
  if (answers.q5 === "dry") scores.dry += 3;
  if (answers.q5 === "oily") scores.oily += 3;

  // Q6 — split ends (values: "damage" for all)
  if (answers.q6 === "damage") scores.damage += 2;

  // Q7 — scalp itching (values: "dandruff" for all)
  if (answers.q7 === "dandruff") scores.dandruff += 2;

  // Q8 — chemical treatments (values: "damage" for all)
  if (answers.q8 === "damage") scores.damage += 2;

  // Q9 — volume (values: "normal", "oily", "dry")
  if (answers.q9 === "normal") scores.normal += 2;
  if (answers.q9 === "oily") scores.oily += 2;
  if (answers.q9 === "dry") scores.dry += 2;

  // Q10 — breakage (values: "damage" for all)
  if (answers.q10 === "damage") scores.damage += 2;

  // Final classification — pick highest among oily/dry/normal
  const hairType = ["oily", "dry", "normal"].reduce((a, b) =>
    scores[a] > scores[b] ? a : b,
  );

  const hairFall =
    scores.hairfall === 0
      ? "Low"
      : scores.hairfall <= 2
        ? "Moderate"
        : "Severe";

  const damage =
    scores.damage <= 2 ? "Low" : scores.damage <= 6 ? "Moderate" : "High";

  const dandruff =
    scores.dandruff === 0 ? "None" : scores.dandruff <= 2 ? "Mild" : "Severe";

  return {
    hairType,
    hairFall,
    damage,
    dandruff,
    rawScores: scores,
  };
}

module.exports = calculateHairScore;
