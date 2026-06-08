import type { ReactNode } from "react";

interface Props {
  sidebar: ReactNode;
  header: ReactNode;
  rightPanel?: ReactNode;
  children: ReactNode;
}

export function Layout({ sidebar, header, children, rightPanel }: Props) {
  return (
    <div className="h-full flex flex-col bg-surface-base">
      {header}
      <div className="flex-1 flex overflow-hidden">
        {sidebar}
        <main className="flex-1 flex flex-col overflow-hidden min-w-0">
          {children}
        </main>
        {rightPanel && (
          <aside className="w-80 shrink-0 border-l border-border-subtle bg-surface-raised overflow-y-auto">
            {rightPanel}
          </aside>
        )}
      </div>
    </div>
  );
}
