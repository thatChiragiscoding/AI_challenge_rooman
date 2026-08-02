/**
 * App.jsx — Root React component with routing configuration.
 */

import { Routes, Route } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import LeadsList from './pages/LeadsList';
import LeadDetail from './pages/LeadDetail';
import Qualification from './pages/Qualification';
import Chat from './pages/Chat';
import Escalations from './pages/Escalations';

export default function App() {
  return (
    <div className="app-layout">
      <Sidebar />
      <main className="app-main">
        <div className="page-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/leads" element={<LeadsList />} />
            <Route path="/leads/:id" element={<LeadDetail />} />
            <Route path="/leads/:id/qualify" element={<Qualification />} />
            <Route path="/leads/:id/chat" element={<Chat />} />
            <Route path="/escalations" element={<Escalations />} />
          </Routes>
        </div>
      </main>
    </div>
  );
}
