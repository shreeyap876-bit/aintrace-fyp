"use client";

import { useEffect, useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type Status = "checking" | "ok" | "database-down" | "offline";

const MESSAGES: Record<Status, string> = {
  checking: "Checking the API…",
  ok: "API and database are running",
  "database-down": "API is running, but the database is not available",
  offline: "API is not reachable",
};

async function checkHealth(signal: AbortSignal): Promise<Status> {
  const response = await fetch(`${API_URL}/health`, { cache: "no-store", signal });
  if (response.ok) return "ok";
  // The API answers 503 when it is up but cannot reach the database
  return response.status === 503 ? "database-down" : "offline";
}

export default function ApiStatus() {
  const [status, setStatus] = useState<Status>("checking");

  useEffect(() => {
    const controller = new AbortController();
    checkHealth(controller.signal)
      .then(setStatus)
      .catch(() => {
        if (!controller.signal.aborted) setStatus("offline");
      });
    return () => controller.abort();
  }, []);

  return (
    <p className={`status ${status}`} role="status">
      {MESSAGES[status]}
    </p>
  );
}
