import { Routes, Route } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import QuestionnaireSkin from "./pages/QuestionnaireSkin";
import QuestionnaireHair from "./pages/QuestionnaireHair";
import ImageAnalysis from "./pages/ImageAnalysis";
import Results from "./pages/Results";

function App() {
  return (
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="/questionnaire/skin" element={<QuestionnaireSkin />} />
      <Route path="/questionnaire/hair" element={<QuestionnaireHair />} />
      <Route path="/image-analysis" element={<ImageAnalysis />} />
      <Route path="/results" element={<Results />} />
    </Routes>
  );
}

export default App;
