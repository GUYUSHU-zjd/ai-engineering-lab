import { useState } from "react";
import { Layout } from "./components/layout/Layout";
import { Header } from "./components/layout/Header";
import { Sidebar } from "./components/layout/Sidebar";
import { ChatPage } from "./pages/ChatPage";
import { AdminPage } from "./pages/AdminPage";
import { useChatStore } from "./stores/chatStore";
import { useDomains } from "./api/useDomains";

export default function App() {
  const store = useChatStore();
  const { domains } = useDomains();
  const [showAdmin, setShowAdmin] = useState(false);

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
        />
      }
      sidebar={
        !showAdmin ? (
          <Sidebar
            conversations={store.conversations}
            activeId={store.activeId}
            onSelect={store.setActive}
            onNew={() => store.newConversation(store.domain)}
            onDelete={store.deleteConversation}
          />
        ) : undefined
      }
    >
      {showAdmin ? <AdminPage onBack={() => setShowAdmin(false)} /> : <ChatPage />}
    </Layout>
  );
}
