
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate
} from "react-router-dom";

import Landing from "./pages/Landing";
import Dashboard from "./pages/Dashboard";
import TextAnalyzer from "./pages/TextAnalyzer";
import DocumentAnalyzer from "./pages/DocumentAnalyzer";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />

        <Route path="/dashboard" element={<Dashboard />} />

        <Route path="/analyze/text" element={<TextAnalyzer />} />

        <Route
          path="/analyze/document"
          element={<DocumentAnalyzer />}
        />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
