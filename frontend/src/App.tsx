import { Routes, Route, useLocation } from "react-router-dom";
import { AnimatePresence } from "framer-motion";

import Dashboard from "./pages/Dashboard";
import QuestionnaireSkin from "./pages/QuestionnaireSkin";
import QuestionnaireHair from "./pages/QuestionnaireHair";
import ImageAnalysis from "./pages/ImageAnalysis";
import Results from "./pages/Results";
import Login from "./pages/Login";
import Register from "./pages/Register";

import ProtectedRoute from "./components/ProtectedRoute";

function App() {
  const location = useLocation();

  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        {/* Public Routes */}
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Register />} />

        {/* Protected Routes (wrapped individually) */}
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />

        <Route
          path="/questionnaire/skin"
          element={
            <ProtectedRoute>
              <QuestionnaireSkin />
            </ProtectedRoute>
          }
        />

        <Route
          path="/questionnaire/hair"
          element={
            <ProtectedRoute>
              <QuestionnaireHair />
            </ProtectedRoute>
          }
        />

        <Route
          path="/image-analysis"
          element={
            <ProtectedRoute>
              <ImageAnalysis />
            </ProtectedRoute>
          }
        />

        <Route
          path="/results"
          element={
            <ProtectedRoute>
              <Results />
            </ProtectedRoute>
          }
        />
      </Routes>
    </AnimatePresence>
  );
}

export default App;
