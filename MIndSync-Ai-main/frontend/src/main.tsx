import { createRoot } from "react-dom/client";
import App from "./App";
import "./index.css";

// Global error handlers to capture uncaught exceptions and promise rejections.
window.addEventListener("error", (event: ErrorEvent) => {
  // eslint-disable-next-line no-console
  console.error("Global error:", event.error, event);
});

window.addEventListener("unhandledrejection", (ev: PromiseRejectionEvent) => {
  // eslint-disable-next-line no-console
  console.error("Unhandled rejection:", ev.reason, ev);
});

createRoot(document.getElementById("root")!).render(<App />);
