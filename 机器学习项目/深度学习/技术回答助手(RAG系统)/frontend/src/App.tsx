import { useState, useEffect } from "react";
import { Layout } from "./components/layout/Layout";
import { Header } from "./components/layout/Header";
import { Sidebar } from "./components/layout/Sidebar";
import { ChatPage } from "./pages/ChatPage";
import { AdminPage } from "./pages/AdminPage";
import { Citations } from "./components/chat/Citations";
import { useChatStore } from "./stores/chatStore";
import { useDomains } from "./api/useDomains";
import type { SourceInfo } from "./types";

export default function App() {
  const store = useChatStore();
  const { domains } = useDomains();
  const [showAdmin, setShowAdmin] = useState(false);
  const [sidebarVisible, setSidebarVisible] = useState(true);
  const [sources, setSources] = useState<SourceInfo[]>([]);
  const [sourcesVisible, setSourcesVisible] = useState(false);

  // ── 键盘快捷键 ──
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const mod = e.metaKey || e.ctrlKey;
      if (mod && e.key === "k") {
        e.preventDefault();
        setSidebarVisible((v) => !v);
      } else if (mod && e.key === "n") {
        e.preventDefault();
        store.newConversation(store.domain);
      } else if (e.key === "Escape") {
        setSourcesVisible(false);
        setShowAdmin(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [store.domain]);

  return (
    <Layout
      header={
        <Header
          domains={domains}
          activeDomain={store.domain}
          agentic={store.agentic}
          onDomainChange={store.setDomain}
          onAgenticChange={store.setAgentic}
          onAdminClick={() => setShowAdmin(!showAdmin)}
          onToggleSidebar={() => setSidebarVisible(!sidebarVisible)}
        />
      }
      sidebar={
        <Sidebar
          conversations={store.conversations}
          activeId={store.activeId}
          visible={sidebarVisible && !showAdmin}
          onSelect={store.setActive}
          onNew={() => store.newConversation(store.domain)}
          onDelete={store.deleteConversation}
        />
      }
      rightPanel={
        !showAdmin ? (
          <Citations
            sources={sources}
            visible={sourcesVisible}
            onClose={() => setSourcesVisible(false)}
          />
        ) : undefined
      }
    >
      {showAdmin ? (
        <AdminPage onBack={() => setShowAdmin(false)} />
      ) : (
        <ChatPage
          onSourcesChange={(srcs) => {
            setSources(srcs);
            setSourcesVisible(true);
          }}
        />
      )}
    </Layout>
  );
}
