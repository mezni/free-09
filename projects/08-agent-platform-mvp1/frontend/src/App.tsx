import { useEffect, useState } from "react";

import { getApiHealth, type HealthResponse } from "./lib/api";
import "./App.css";

function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    getApiHealth()
      .then((result) => {
        if (active) {
          setHealth(result);
          setError(null);
        }
      })
      .catch((reason: unknown) => {
        if (active) {
          setError(
            reason instanceof Error ? reason.message : "Unable to reach API",
          );
        }
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">A</div>
          <span>Agent Platform</span>
        </div>
        <span className="environment-label">LOCAL DEVELOPMENT</span>
      </header>

      <section className="content">
        <p className="eyebrow">ENTERPRISE AGENT PLATFORM</p>
        <h1>Platform foundation</h1>
        <p className="description">
          A centralized platform to develop, discover, execute, and govern
          enterprise agents.
        </p>

        <section className="status-card" aria-live="polite">
          <h2>Backend connectivity</h2>

          {health && (
            <div className="status-value">
              <span className="status-indicator healthy" />
              <div>
                <strong>Connected</strong>
                <p>
                  {health.service} · v{health.version}
                </p>
              </div>
            </div>
          )}

          {!health && !error && <p>Connecting to the platform API...</p>}

          {error && (
            <div className="status-value">
              <span className="status-indicator error" />
              <div>
                <strong>Connection unavailable</strong>
                <p>{error}</p>
              </div>
            </div>
          )}
        </section>
      </section>
    </main>
  );
}

export default App;
