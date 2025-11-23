import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { useState } from 'react';

// Pages
import Home from './pages/Home';
import Chat from './pages/Chat';
import Planning from './pages/Planning';
import Funding from './pages/Funding';
import PlanResult from './pages/PlanResult';
import About from './pages/About';

function App() {
  const [language, setLanguage] = useState('en');

  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Routes>
          <Route path="/" element={<Home language={language} setLanguage={setLanguage} />} />
          <Route path="/chat" element={<Chat language={language} setLanguage={setLanguage} />} />
          <Route path="/planning" element={<Planning language={language} setLanguage={setLanguage} />} />
          <Route path="/funding" element={<Funding language={language} setLanguage={setLanguage} />} />
          <Route path="/plan/:planId" element={<PlanResult language={language} setLanguage={setLanguage} />} />
          <Route path="/about" element={<About language={language} setLanguage={setLanguage} />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
