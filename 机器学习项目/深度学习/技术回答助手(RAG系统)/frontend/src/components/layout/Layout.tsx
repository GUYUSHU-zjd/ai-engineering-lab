import type { ReactNode } from "react";

interface Props {
  sidebar?: ReactNode;
  header?: ReactNode;
  children: ReactNode;
}

export function Layout({ sidebar, header, children }: Props) {
  return (
    <div className="h-screen flex flex-col">
      {header}
      <div className="flex-1 flex overflow-hidden">
        {sidebar}
        <main className="flex-1 overflow-hidden">{children}</main>
      </div>
    </div>
  );
}
