exports.analyzeSkin = (answers) => {
  let score = { acne: 0, dry: 0, oily: 0 };

  if (answers.oiliness === "high") score.oily += 2;
  if (answers.pimples === "yes") score.acne += 3;
  if (answers.flaky === "yes") score.dry += 2;

  const maxScore = Math.max(...Object.values(score));

  if (maxScore === 0) return "normal";

  return Object.keys(score).find((key) => score[key] === maxScore);
};
