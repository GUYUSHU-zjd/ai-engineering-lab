import { useEffect, useState } from "react";
import { fetchJSON } from "./client";
import type { HealthStatus } from "../types";

export function useHealth() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [error, setError] = useState("");

  const refresh = () => {
    fetchJSON<HealthStatus>("/health")
      .then(setHealth)
      .catch((e) => setError(e.message));
  };

  useEffect(() => { refresh(); }, []);

  return { health, error, refresh };
}
