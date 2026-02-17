export interface HairOption {
  label: string;
  value: string;
}

export interface HairQuestion {
  id: string;
  question: string;
  options: HairOption[];
}

export const hairQuestions: HairQuestion[] = [
  {
    id: "q1",
    question: "How soon does your scalp get oily after wash?",
    options: [
      { label: "Same day", value: "oily" },
      { label: "2 days", value: "oily" },
      { label: "3+ days", value: "normal" },
      { label: "Feels dry", value: "dry" },
    ],
  },
  {
    id: "q2",
    question: "How much hair do you lose per day?",
    options: [
      { label: "Less than 50 strands", value: "hairfall" },
      { label: "50–100 strands", value: "hairfall" },
      { label: "More than 100 strands", value: "hairfall" },
    ],
  },
  {
    id: "q3",
    question: "Do you see dandruff?",
    options: [
      { label: "No", value: "dandruff" },
      { label: "Mild flakes", value: "dandruff" },
      { label: "Heavy flakes", value: "dandruff" },
    ],
  },
  {
    id: "q4",
    question: "Do you use heat styling?",
    options: [
      { label: "Never", value: "damage" },
      { label: "Occasionally", value: "damage" },
      { label: "Frequently", value: "damage" },
    ],
  },
  {
    id: "q5",
    question: "How does your hair texture feel?",
    options: [
      { label: "Smooth", value: "normal" },
      { label: "Rough/dry", value: "dry" },
      { label: "Greasy", value: "oily" },
    ],
  },
  {
    id: "q6",
    question: "Do you have split ends?",
    options: [
      { label: "No", value: "damage" },
      { label: "A few", value: "damage" },
      { label: "Many", value: "damage" },
    ],
  },
  {
    id: "q7",
    question: "Do you experience scalp itching?",
    options: [
      { label: "Never", value: "dandruff" },
      { label: "Sometimes", value: "dandruff" },
      { label: "Frequently", value: "dandruff" },
    ],
  },
  {
    id: "q8",
    question: "Have you had chemical treatments?",
    options: [
      { label: "Never", value: "damage" },
      { label: "Once", value: "damage" },
      { label: "Regular", value: "damage" },
    ],
  },
  {
    id: "q9",
    question: "How is your hair volume?",
    options: [
      { label: "Good", value: "normal" },
      { label: "Flat", value: "oily" },
      { label: "Brittle", value: "dry" },
    ],
  },
  {
    id: "q10",
    question: "Do you experience hair breakage?",
    options: [
      { label: "No", value: "damage" },
      { label: "Moderate", value: "damage" },
      { label: "Severe", value: "damage" },
    ],
  },
];
