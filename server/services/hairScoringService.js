function calculateHairScore(answers) {
  const scores = {
    oily: 0,
    dry: 0,
    normal: 0,
    damage: 0,
    hairfall: 0,
    dandruff: 0,
  };

  if (answers.q1 === "same_day") scores.oily += 4;
  if (answers.q1 === "two_days") scores.oily += 2;
  if (answers.q1 === "three_plus") scores.normal += 2;
  if (answers.q1 === "dry_scalp") scores.dry += 3;

  if (answers.q2 === "50_100") scores.hairfall += 2;
  if (answers.q2 === "100_plus") scores.hairfall += 4;

  if (answers.q3 === "mild") scores.dandruff += 2;
  if (answers.q3 === "heavy") scores.dandruff += 4;

  if (answers.q4 === "occasionally") scores.damage += 2;
  if (answers.q4 === "frequent") scores.damage += 4;

  if (answers.q5 === "rough") scores.dry += 3;
  if (answers.q5 === "greasy") scores.oily += 3;
  if (answers.q5 === "smooth") scores.normal += 2;

  if (answers.q6 === "few") scores.damage += 2;
  if (answers.q6 === "many") scores.damage += 4;

  if (answers.q7 === "sometimes") scores.dandruff += 2;
  if (answers.q7 === "frequent") scores.dandruff += 4;

  if (answers.q8 === "once") scores.damage += 2;
  if (answers.q8 === "regular") scores.damage += 4;

  if (answers.q9 === "flat") scores.oily += 2;
  if (answers.q9 === "brittle") scores.dry += 2;
  if (answers.q9 === "good") scores.normal += 2;

  if (answers.q10 === "moderate") scores.damage += 2;
  if (answers.q10 === "severe") scores.damage += 4;

  const hairType = ["oily", "dry", "normal"].reduce((a, b) =>
    scores[a] > scores[b] ? a : b,
  );

  const hairFall =
    scores.hairfall <= 1 ? "Low" : scores.hairfall <= 4 ? "Moderate" : "Severe";

  const damage =
    scores.damage <= 2 ? "Low" : scores.damage <= 6 ? "Moderate" : "High";

  const dandruff =
    scores.dandruff === 0 ? "None" : scores.dandruff <= 3 ? "Mild" : "Severe";

  return {
    hairType,
    hairFall,
    damage,
    dandruff,
    rawScores: scores,
  };
}

module.exports = calculateHairScore;
