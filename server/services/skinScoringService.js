function calculateSkinScore(answers) {
  const scores = {
    oily: 0,
    dry: 0,
    combination: 0,
    normal: 0,
    sensitive: 0,
    acne: 0,
    pigmentation: 0,
  };

  // Q1
  if (answers.q1 === "very_oily") scores.oily += 3;
  if (answers.q1 === "tight_dry") scores.dry += 3;
  if (answers.q1 === "tzone_oily") scores.combination += 3;
  if (answers.q1 === "balanced") scores.normal += 3;

  // Q2
  if (answers.q2 === "occasionally") scores.acne += 1;
  if (answers.q2 === "frequent") scores.acne += 3;
  if (answers.q2 === "severe") scores.acne += 5;

  // Q3
  if (answers.q3 === "tzone_only") scores.combination += 2;
  if (answers.q3 === "large_all") scores.oily += 3;
  if (answers.q3 === "no") scores.normal += 1;

  // Q4
  if (answers.q4 === "sometimes") scores.sensitive += 2;
  if (answers.q4 === "often") scores.sensitive += 4;

  // Q5
  if (answers.q5 === "occasionally") scores.dry += 2;
  if (answers.q5 === "regularly") scores.dry += 4;

  // Q6
  if (answers.q6 === "mild") scores.pigmentation += 2;
  if (answers.q6 === "visible") scores.pigmentation += 4;

  // Q7
  if (answers.q7 === "very_shiny") scores.oily += 4;
  if (answers.q7 === "slight_shine") scores.combination += 2;
  if (answers.q7 === "matte") scores.normal += 2;
  if (answers.q7 === "dry_patches") scores.dry += 3;

  // Q8
  if (answers.q8 === "tzone") scores.acne += 2;
  if (answers.q8 === "jawline") scores.acne += 3;
  if (answers.q8 === "all_over") scores.acne += 4;

  // Q9
  if (answers.q9 === "always") scores.dry += 3;
  if (answers.q9 === "sometimes") scores.combination += 1;
  if (answers.q9 === "never") scores.oily += 1;

  // Q10
  if (answers.q10 === "never") scores.normal += 2;
  if (answers.q10 === "sometimes") scores.combination += 2;
  if (answers.q10 === "daily") scores.oily += 4;

  // Final Classification
  const skinType = Object.keys(scores)
    .slice(0, 4)
    .reduce((a, b) => (scores[a] > scores[b] ? a : b));

  const acneLevel =
    scores.acne <= 1
      ? "None"
      : scores.acne <= 4
        ? "Mild"
        : scores.acne <= 8
          ? "Moderate"
          : "Severe";

  const sensitivity =
    scores.sensitive <= 1 ? "Low" : scores.sensitive <= 3 ? "Moderate" : "High";

  const pigmentation =
    scores.pigmentation <= 1
      ? "Low"
      : scores.pigmentation <= 3
        ? "Medium"
        : "High";

  return {
    skinType,
    acneLevel,
    sensitivity,
    pigmentation,
    rawScores: scores,
  };
}

module.exports = calculateSkinScore;
