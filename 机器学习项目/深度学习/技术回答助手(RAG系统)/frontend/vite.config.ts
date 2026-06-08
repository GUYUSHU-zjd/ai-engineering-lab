import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/chat": "http://localhost:8100",
      "/chat/stream": "http://localhost:8100",
      "/health": "http://localhost:8100",
      "/domains": "http://localhost:8100",
      "/metrics": "http://localhost:8100",
      "/conversations": "http://localhost:8100",
    },
  },
  build: {
    outDir: "dist",
    sourcemap: false,
  },
});
