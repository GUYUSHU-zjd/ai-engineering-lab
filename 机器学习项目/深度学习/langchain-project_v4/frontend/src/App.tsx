import { Routes, Route } from 'react-router-dom';
import { Header } from '@/components/Header';
import { ThemeToggle } from '@/components/ThemeToggle';
import { ChatPage } from '@/components/chat/ChatPage';
import { SettingsPage } from '@/components/settings/SettingsPage';
import { ModelsPage } from '@/components/models/ModelsPage';

export default function App() {
  return (
    <div className="relative z-10 min-h-screen">
      <Header />
      <main className="max-w-[1000px] mx-auto px-4">
        <Routes>
          <Route path="/" element={<ChatPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/models" element={<ModelsPage />} />
        </Routes>
      </main>
      <ThemeToggle />
    </div>
  );
}
