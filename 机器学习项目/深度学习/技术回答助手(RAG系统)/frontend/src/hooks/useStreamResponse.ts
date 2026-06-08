import { useCallback } from "react";
import type { ChatRequest, StreamEvent, Message } from "../types";

export function useStreamResponse() {
  const send = useCallback(
    async (
      request: ChatRequest,
      onToken: (token: string) => void,
      onStage: (stage: string, msg: string) => void,
      onDone: (fullText: string) => void,
      onError: (err: string) => void
    ) => {
      let fullText = "";
      try {
        const resp = await fetch("/chat/stream", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(request),
        });

        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);

        const reader = resp.body?.getReader();
        if (!reader) throw new Error("No response body");

        const decoder = new TextDecoder();
        let buf = "";
        let eventType = "";

        while (true) {
          const { value, done } = await reader.read();
          if (done) break;

          buf += decoder.decode(value, { stream: true });
          const lines = buf.split("\n");
          buf = lines.pop() || "";

          for (const line of lines) {
            if (line.startsWith("event: ")) {
              eventType = line.slice(7).trim();
            } else if (line.startsWith("data: ")) {
              const data = line.slice(6);
              if (eventType === "stage") {
                try {
                  const stageData = JSON.parse(data);
                  onStage(stageData.stage, stageData.msg);
                } catch {}
              } else if (eventType === "done" || data === "[DONE]") {
                // will handle below
              } else if (eventType === "error") {
                onError(data);
                return;
              } else {
                // plain text token
                fullText += data;
                onToken(data);
              }
              eventType = "";
            }
            // empty line = end of event, reset
            else if (line.trim() === "") {
              eventType = "";
            }
          }
        }
        onDone(fullText);
      } catch (e: any) {
        onError(e.message || "Network error");
      }
    },
    []
  );

  return { send };
}
