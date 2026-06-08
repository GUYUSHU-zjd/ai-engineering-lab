import { useEffect, useState } from "react";
import { fetchJSON } from "./client";
import type { DomainInfo } from "../types";

export function useDomains() {
  const [domains, setDomains] = useState<DomainInfo[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchJSON<DomainInfo[]>("/domains")
      .then(setDomains)
      .catch(() => setDomains([]))
      .finally(() => setLoading(false));
  }, []);

  return { domains, loading };
}
