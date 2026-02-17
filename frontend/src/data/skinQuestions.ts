export interface SkinOption {
  label: string;
  value: string;
}

export interface SkinQuestion {
  id: string;
  question: string;
  options: SkinOption[];
}

export const skinQuestions: SkinQuestion[] = [
  {
    id: "q1",
    question: "How does your skin feel 2–3 hours after washing?",
    options: [
      { label: "Very oily", value: "very_oily" },
      { label: "Tight/dry", value: "tight_dry" },
      { label: "Oily T-zone only", value: "tzone_oily" },
      { label: "Balanced", value: "balanced" },
    ],
  },
  {
    id: "q2",
    question: "How often do you get pimples?",
    options: [
      { label: "Never", value: "never" },
      { label: "Occasionally", value: "occasionally" },
      { label: "Frequently", value: "frequent" },
      { label: "Severe recurring", value: "severe" },
    ],
  },
  {
    id: "q3",
    question: "Are your pores visible?",
    options: [
      { label: "No", value: "no" },
      { label: "Only T-zone", value: "tzone_only" },
      { label: "Large pores overall", value: "large_all" },
    ],
  },
  {
    id: "q4",
    question: "Does your skin react to new products?",
    options: [
      { label: "Never", value: "never" },
      { label: "Sometimes", value: "sometimes" },
      { label: "Often burns/itchy", value: "often" },
    ],
  },
  {
    id: "q5",
    question: "Do you experience flaking?",
    options: [
      { label: "Never", value: "never" },
      { label: "Occasionally", value: "occasionally" },
      { label: "Regularly", value: "regularly" },
    ],
  },
  {
    id: "q6",
    question: "Do you have dark spots or pigmentation?",
    options: [
      { label: "No", value: "no" },
      { label: "Mild", value: "mild" },
      { label: "Visible patches", value: "visible" },
    ],
  },
  {
    id: "q7",
    question: "How shiny is your face by noon?",
    options: [
      { label: "Very shiny", value: "very_shiny" },
      { label: "Slight shine", value: "slight_shine" },
      { label: "Matte", value: "matte" },
      { label: "Dry patches", value: "dry_patches" },
    ],
  },
  {
    id: "q8",
    question: "Breakouts location?",
    options: [
      { label: "None", value: "none" },
      { label: "T-zone", value: "tzone" },
      { label: "Jawline/cheeks", value: "jawline" },
      { label: "All over", value: "all_over" },
    ],
  },
  {
    id: "q9",
    question: "Does your skin feel tight after cleansing?",
    options: [
      { label: "Yes always", value: "always" },
      { label: "Sometimes", value: "sometimes" },
      { label: "Never", value: "never" },
    ],
  },
  {
    id: "q10",
    question: "Do you use oil-blotting paper?",
    options: [
      { label: "Never needed", value: "never" },
      { label: "Sometimes", value: "sometimes" },
      { label: "Daily", value: "daily" },
    ],
  },
];
