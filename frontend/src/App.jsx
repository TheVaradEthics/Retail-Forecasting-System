import { useEffect, useMemo, useState } from "react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export default function App() {
  const [status, setStatus] = useState(null);
  const [catalog, setCatalog] = useState({ store_ids: [], item_ids: [] });

  const [selectedStore, setSelectedStore] = useState("");
  const [selectedItem, setSelectedItem] = useState("");
  const [horizonDays, setHorizonDays] = useState(7);

  const [currentStock, setCurrentStock] = useState(120);
  const [leadTimeDays, setLeadTimeDays] = useState(7);
  const [serviceLevel, setServiceLevel] = useState(0.95);
  const [orderingCost, setOrderingCost] = useState(500);
  const [unitCost, setUnitCost] = useState(100);
  const [holdingCostRate, setHoldingCostRate] = useState(0.2);

  const [forecastResult, setForecastResult] = useState(null);
  const [replenishmentResult, setReplenishmentResult] = useState(null);

  const [loadingStatus, setLoadingStatus] = useState(false);
  const [loadingGenerate, setLoadingGenerate] = useState(false);
  const [loadingTrain, setLoadingTrain] = useState(false);
  const [loadingForecast, setLoadingForecast] = useState(false);
  const [loadingReplenishment, setLoadingReplenishment] = useState(false);
  const [loadingPipeline, setLoadingPipeline] = useState(false);

  const [error, setError] = useState("");

  const hasCatalog = useMemo(() => {
    return catalog.store_ids.length > 0 && catalog.item_ids.length > 0;
  }, [catalog]);

  async function safeJson(response) {
    const text = await response.text();
    try {
      return text ? JSON.parse(text) : {};
    } catch {
      return { raw: text };
    }
  }

  async function apiGet(path) {
    const response = await fetch(`${API_BASE_URL}${path}`);
    const data = await safeJson(response);

    if (!response.ok) {
      throw new Error(
        typeof data?.detail === "string"
          ? data.detail
          : JSON.stringify(data, null, 2)
      );
    }

    return data;
  }

  async function apiPost(path, payload = {}) {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const data = await safeJson(response);

    if (!response.ok) {
      throw new Error(
        typeof data?.detail === "string"
          ? data.detail
          : JSON.stringify(data, null, 2)
      );
    }

    return data;
  }

  async function loadStatus() {
    setLoadingStatus(true);
    setError("");
    try {
      const data = await apiGet("/pipeline-status");
      setStatus(data);
    } catch (err) {
      setError(err.message || "Failed to load pipeline status.");
    } finally {
      setLoadingStatus(false);
    }
  }

  async function loadCatalog() {
    setError("");
    try {
      const data = await apiGet("/catalog");
      setCatalog(data);

      if (!selectedStore && data.store_ids?.length) {
        setSelectedStore(data.store_ids[0]);
      }

      if (!selectedItem && data.item_ids?.length) {
        setSelectedItem(data.item_ids[0]);
      }
    } catch (err) {
      setError(err.message || "Failed to load catalog.");
    }
  }

  async function handleGenerateData() {
    setLoadingGenerate(true);
    setError("");
    try {
      await apiPost("/generate-data");
      await loadStatus();
      await loadCatalog();
    } catch (err) {
      setError(err.message || "Failed to generate data.");
    } finally {
      setLoadingGenerate(false);
    }
  }

  async function handleTrain() {
    setLoadingTrain(true);
    setError("");
    try {
      await apiPost("/train");
      await loadStatus();
    } catch (err) {
      setError(err.message || "Failed to train model.");
    } finally {
      setLoadingTrain(false);
    }
  }

  async function handleRunPipeline() {
    setLoadingPipeline(true);
    setError("");
    try {
      await apiPost("/run-full-pipeline");
      await loadStatus();
      await loadCatalog();
    } catch (err) {
      setError(err.message || "Failed to run full pipeline.");
    } finally {
      setLoadingPipeline(false);
    }
  }

  async function handleForecast() {
    setLoadingForecast(true);
    setError("");
    setForecastResult(null);

    try {
      if (!selectedStore || !selectedItem) {
        throw new Error("Please select a valid store and item.");
      }

      const payload = {
        store_id: String(selectedStore).trim(),
        item_id: String(selectedItem).trim(),
        horizon_days: Number(horizonDays || 7),
      };

      const data = await apiPost("/forecast", payload);
      setForecastResult(data);
    } catch (err) {
      setError(err.message || "Failed to generate forecast.");
    } finally {
      setLoadingForecast(false);
    }
  }

  async function handleReplenishment() {
    setLoadingReplenishment(true);
    setError("");
    setReplenishmentResult(null);

    try {
      if (!selectedStore || !selectedItem) {
        throw new Error("Please select a valid store and item.");
      }

      if (Number.isNaN(Number(currentStock))) {
        throw new Error("Current stock must be a valid number.");
      }

      const payload = {
        store_id: String(selectedStore).trim(),
        item_id: String(selectedItem).trim(),
        current_stock: Number(currentStock),
        lead_time_days: Number(leadTimeDays || 7),
        service_level: Number(serviceLevel || 0.95),
        ordering_cost: Number(orderingCost || 500),
        unit_cost: Number(unitCost || 100),
        holding_cost_rate: Number(holdingCostRate || 0.2),
        horizon_days: Number(horizonDays || 7),
      };

      const data = await apiPost("/replenishment", payload);
      setReplenishmentResult(data);
    } catch (err) {
      setError(err.message || "Failed to calculate replenishment.");
    } finally {
      setLoadingReplenishment(false);
    }
  }

  useEffect(() => {
    loadStatus();
    loadCatalog();
  }, []);

  return (
    <div style={styles.page}>
      <div style={styles.backgroundGlowTop} />
      <div style={styles.backgroundGlowBottom} />

      <div style={styles.container}>
        <header style={styles.hero}>
          <div>
            <div style={styles.badge}>Retail Analytics Dashboard</div>
            <h1 style={styles.title}>
              Retail Sales Forecasting & Inventory Optimization
            </h1>
            <p style={styles.subtitle}>
              Run the complete retail planning workflow: generate sample data,
              train the forecasting model, predict item demand, and calculate
              intelligent replenishment recommendations.
            </p>
          </div>

          <div style={styles.heroRight}>
            <div style={styles.heroMiniCard}>
              <div style={styles.heroMiniLabel}>Selected Store</div>
              <div style={styles.heroMiniValue}>{selectedStore || "-"}</div>
            </div>
            <div style={styles.heroMiniCard}>
              <div style={styles.heroMiniLabel}>Selected Item</div>
              <div style={styles.heroMiniValue}>{selectedItem || "-"}</div>
            </div>
          </div>
        </header>

        {error && (
          <div style={styles.errorBox}>
            <div style={styles.errorTitle}>Something needs attention</div>
            <div style={styles.errorText}>{error}</div>
          </div>
        )}

        <section style={styles.statusGrid}>
          <StatusCard
            title="Dataset"
            value={status?.data_exists ? "Available" : "Missing"}
            tone={status?.data_exists ? "success" : "muted"}
          />
          <StatusCard
            title="Model"
            value={status?.model_exists ? "Trained" : "Not Trained"}
            tone={status?.model_exists ? "success" : "muted"}
          />
          <StatusCard
            title="Feature File"
            value={status?.features_exists ? "Saved" : "Missing"}
            tone={status?.features_exists ? "success" : "muted"}
          />
          <StatusCard
            title="Outputs"
            value={status?.outputs_exists ? "Generated" : "Pending"}
            tone={status?.outputs_exists ? "success" : "muted"}
          />
        </section>

        <section style={styles.toolbar}>
          <ToolbarButton
            label={loadingStatus ? "Refreshing..." : "Refresh Status"}
            onClick={loadStatus}
            disabled={loadingStatus}
          />
          <ToolbarButton
            label={loadingGenerate ? "Generating..." : "Generate Data"}
            onClick={handleGenerateData}
            disabled={loadingGenerate}
          />
          <ToolbarButton
            label={loadingTrain ? "Training..." : "Train Model"}
            onClick={handleTrain}
            disabled={loadingTrain}
          />
          <ToolbarButton
            label={loadingPipeline ? "Running..." : "Run Full Pipeline"}
            onClick={handleRunPipeline}
            disabled={loadingPipeline}
            primary
          />
        </section>

        <section style={styles.mainGrid}>
          <div style={styles.leftColumn}>
            <Panel
              title="Forecast Controls"
              subtitle="Choose a store, an item, and the forecast horizon."
            >
              <Label text="Store ID" />
              <select
                value={selectedStore}
                onChange={(e) => setSelectedStore(e.target.value)}
                style={styles.input}
              >
                {!hasCatalog && <option value="">No stores available</option>}
                {catalog.store_ids.map((store) => (
                  <option key={store} value={store}>
                    {store}
                  </option>
                ))}
              </select>

              <Label text="Item ID" />
              <select
                value={selectedItem}
                onChange={(e) => setSelectedItem(e.target.value)}
                style={styles.input}
              >
                {!hasCatalog && <option value="">No items available</option>}
                {catalog.item_ids.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>

              <Label text="Forecast Horizon (days)" />
              <input
                type="number"
                min="1"
                value={horizonDays}
                onChange={(e) => setHorizonDays(e.target.value)}
                style={styles.input}
              />

              <button
                onClick={handleForecast}
                disabled={loadingForecast}
                style={styles.primaryButton}
              >
                {loadingForecast ? "Generating Forecast..." : "Generate Forecast"}
              </button>
            </Panel>

            <Panel
              title="Inventory Inputs"
              subtitle="Tune replenishment settings and inventory assumptions."
            >
              <div style={styles.formGrid}>
                <FormField
                  label="Current Stock"
                  value={currentStock}
                  onChange={setCurrentStock}
                />
                <FormField
                  label="Lead Time Days"
                  value={leadTimeDays}
                  onChange={setLeadTimeDays}
                />
                <FormField
                  label="Service Level"
                  value={serviceLevel}
                  onChange={setServiceLevel}
                  step="0.01"
                />
                <FormField
                  label="Ordering Cost"
                  value={orderingCost}
                  onChange={setOrderingCost}
                />
                <FormField
                  label="Unit Cost"
                  value={unitCost}
                  onChange={setUnitCost}
                />
                <FormField
                  label="Holding Cost Rate"
                  value={holdingCostRate}
                  onChange={setHoldingCostRate}
                  step="0.01"
                />
              </div>

              <button
                onClick={handleReplenishment}
                disabled={loadingReplenishment}
                style={styles.secondaryButton}
              >
                {loadingReplenishment
                  ? "Calculating Recommendation..."
                  : "Calculate Replenishment"}
              </button>
            </Panel>
          </div>

          <div style={styles.rightColumn}>
            <Panel
              title="Forecast Output"
              subtitle="Future demand estimates for the selected store-item pair."
            >
              {!forecastResult && (
                <EmptyState text="No forecast generated yet. Use the controls on the left to start." />
              )}

              {forecastResult?.forecast?.length > 0 && (
                <>
                  <div style={styles.forecastSummaryRow}>
                    <SummaryPill
                      label="Store"
                      value={forecastResult.store_id || selectedStore}
                    />
                    <SummaryPill
                      label="Item"
                      value={forecastResult.item_id || selectedItem}
                    />
                    <SummaryPill
                      label="Days"
                      value={forecastResult.forecast.length}
                    />
                  </div>

                  <div style={styles.tableWrap}>
                    <table style={styles.table}>
                      <thead>
                        <tr>
                          <th style={styles.th}>Date</th>
                          <th style={styles.th}>Forecast Qty</th>
                        </tr>
                      </thead>
                      <tbody>
                        {forecastResult.forecast.map((row, idx) => (
                          <tr key={`${row.date}-${idx}`}>
                            <td style={styles.td}>
                              {String(row.date).slice(0, 10)}
                            </td>
                            <td style={styles.td}>{row.forecast_qty}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </>
              )}

              {forecastResult?.message && !forecastResult?.forecast && (
                <div style={styles.infoBox}>
                  <div style={styles.infoText}>{forecastResult.message}</div>

                  {forecastResult.available_store_ids?.length > 0 && (
                    <div style={styles.infoList}>
                      <strong>Available Store IDs:</strong>{" "}
                      {forecastResult.available_store_ids.join(", ")}
                    </div>
                  )}

                  {forecastResult.available_item_ids?.length > 0 && (
                    <div style={styles.infoList}>
                      <strong>Available Item IDs:</strong>{" "}
                      {forecastResult.available_item_ids.join(", ")}
                    </div>
                  )}
                </div>
              )}
            </Panel>

            <Panel
              title="Replenishment Recommendation"
              subtitle="Operational metrics generated from the forecast and inventory inputs."
            >
              {!replenishmentResult && (
                <EmptyState text="No replenishment result yet. Generate it after forecasting or directly from the inventory panel." />
              )}

              {replenishmentResult && (
                <div style={styles.metricsGrid}>
                  <MetricCard
                    label="Avg Daily Demand"
                    value={replenishmentResult.avg_daily_demand}
                  />
                  <MetricCard
                    label="Forecast Std"
                    value={replenishmentResult.forecast_std}
                  />
                  <MetricCard
                    label="Lead Time Demand"
                    value={replenishmentResult.lead_time_demand}
                  />
                  <MetricCard
                    label="Safety Stock"
                    value={replenishmentResult.safety_stock}
                  />
                  <MetricCard
                    label="Reorder Point"
                    value={replenishmentResult.reorder_point}
                  />
                  <MetricCard
                    label="EOQ"
                    value={replenishmentResult.eoq}
                  />
                  <MetricCard
                    label="Recommended Order Qty"
                    value={replenishmentResult.recommended_order_qty}
                    highlight
                  />
                </div>
              )}
            </Panel>
          </div>
        </section>
      </div>
    </div>
  );
}

function Panel({ title, subtitle, children }) {
  return (
    <div style={styles.panel}>
      <div style={styles.panelHeader}>
        <h2 style={styles.panelTitle}>{title}</h2>
        <p style={styles.panelSubtitle}>{subtitle}</p>
      </div>
      {children}
    </div>
  );
}

function StatusCard({ title, value, tone = "muted" }) {
  const toneStyle =
    tone === "success"
      ? { background: "rgba(34,197,94,0.12)", color: "#86efac", border: "1px solid rgba(34,197,94,0.25)" }
      : { background: "rgba(148,163,184,0.10)", color: "#cbd5e1", border: "1px solid rgba(148,163,184,0.15)" };

  return (
    <div style={styles.statusCard}>
      <div style={styles.statusCardTitle}>{title}</div>
      <div style={{ ...styles.statusChip, ...toneStyle }}>{value}</div>
    </div>
  );
}

function ToolbarButton({ label, onClick, disabled, primary = false }) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      style={primary ? styles.toolbarPrimaryButton : styles.toolbarButton}
    >
      {label}
    </button>
  );
}

function MetricCard({ label, value, highlight = false }) {
  return (
    <div
      style={{
        ...styles.metricCard,
        ...(highlight ? styles.metricCardHighlight : {}),
      }}
    >
      <div style={styles.metricLabel}>{label}</div>
      <div style={styles.metricValue}>{value ?? "-"}</div>
    </div>
  );
}

function SummaryPill({ label, value }) {
  return (
    <div style={styles.summaryPill}>
      <div style={styles.summaryPillLabel}>{label}</div>
      <div style={styles.summaryPillValue}>{value}</div>
    </div>
  );
}

function EmptyState({ text }) {
  return <div style={styles.emptyState}>{text}</div>;
}

function FormField({ label, value, onChange, step }) {
  return (
    <div>
      <Label text={label} />
      <input
        type="number"
        value={value}
        step={step}
        onChange={(e) => onChange(e.target.value)}
        style={styles.input}
      />
    </div>
  );
}

function Label({ text }) {
  return <label style={styles.label}>{text}</label>;
}

const styles = {
  page: {
    minHeight: "100vh",
    background:
      "radial-gradient(circle at top left, rgba(37,99,235,0.18), transparent 28%), radial-gradient(circle at bottom right, rgba(14,165,233,0.15), transparent 30%), linear-gradient(180deg, #020617 0%, #0f172a 45%, #111827 100%)",
    color: "#e2e8f0",
    fontFamily:
      'Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
    position: "relative",
    overflow: "hidden",
  },
  backgroundGlowTop: {
    position: "absolute",
    top: "-120px",
    left: "-120px",
    width: "320px",
    height: "320px",
    background: "rgba(59,130,246,0.18)",
    filter: "blur(90px)",
    borderRadius: "50%",
    pointerEvents: "none",
  },
  backgroundGlowBottom: {
    position: "absolute",
    bottom: "-120px",
    right: "-120px",
    width: "320px",
    height: "320px",
    background: "rgba(6,182,212,0.16)",
    filter: "blur(90px)",
    borderRadius: "50%",
    pointerEvents: "none",
  },
  container: {
    position: "relative",
    zIndex: 1,
    maxWidth: "1380px",
    margin: "0 auto",
    padding: "32px 24px 40px",
  },
  hero: {
    display: "grid",
    gridTemplateColumns: "1.6fr 0.8fr",
    gap: "20px",
    alignItems: "stretch",
    marginBottom: "24px",
  },
  badge: {
    display: "inline-block",
    padding: "8px 14px",
    borderRadius: "999px",
    fontSize: "12px",
    fontWeight: 700,
    letterSpacing: "0.5px",
    textTransform: "uppercase",
    background: "rgba(59,130,246,0.14)",
    color: "#93c5fd",
    border: "1px solid rgba(59,130,246,0.2)",
    marginBottom: "14px",
  },
  title: {
    margin: 0,
    fontSize: "42px",
    lineHeight: 1.1,
    fontWeight: 800,
    letterSpacing: "-0.02em",
  },
  subtitle: {
    marginTop: "14px",
    marginBottom: 0,
    maxWidth: "800px",
    fontSize: "16px",
    lineHeight: 1.7,
    color: "#94a3b8",
  },
  heroRight: {
    display: "grid",
    gap: "14px",
  },
  heroMiniCard: {
    background: "rgba(15,23,42,0.7)",
    border: "1px solid rgba(148,163,184,0.14)",
    borderRadius: "20px",
    padding: "18px",
    backdropFilter: "blur(10px)",
    boxShadow: "0 18px 50px rgba(2,6,23,0.28)",
  },
  heroMiniLabel: {
    fontSize: "13px",
    color: "#94a3b8",
    marginBottom: "8px",
  },
  heroMiniValue: {
    fontSize: "28px",
    fontWeight: 800,
    color: "#f8fafc",
  },
  errorBox: {
    background: "rgba(127,29,29,0.75)",
    border: "1px solid rgba(248,113,113,0.45)",
    padding: "14px 16px",
    borderRadius: "18px",
    marginBottom: "22px",
    boxShadow: "0 16px 40px rgba(0,0,0,0.18)",
  },
  errorTitle: {
    fontWeight: 700,
    marginBottom: "6px",
  },
  errorText: {
    whiteSpace: "pre-wrap",
    color: "#fee2e2",
  },
  statusGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(4, minmax(0, 1fr))",
    gap: "16px",
    marginBottom: "22px",
  },
  statusCard: {
    background: "rgba(15,23,42,0.7)",
    border: "1px solid rgba(148,163,184,0.12)",
    borderRadius: "20px",
    padding: "18px",
    backdropFilter: "blur(12px)",
    boxShadow: "0 18px 40px rgba(2,6,23,0.22)",
  },
  statusCardTitle: {
    fontSize: "14px",
    color: "#94a3b8",
    marginBottom: "12px",
  },
  statusChip: {
    display: "inline-flex",
    alignItems: "center",
    padding: "8px 12px",
    borderRadius: "999px",
    fontSize: "13px",
    fontWeight: 700,
  },
  toolbar: {
    display: "flex",
    flexWrap: "wrap",
    gap: "12px",
    marginBottom: "24px",
  },
  toolbarButton: {
    background: "rgba(30,41,59,0.9)",
    color: "#e2e8f0",
    border: "1px solid rgba(148,163,184,0.14)",
    padding: "12px 16px",
    borderRadius: "14px",
    cursor: "pointer",
    fontWeight: 700,
    transition: "all 0.2s ease",
    boxShadow: "0 10px 24px rgba(2,6,23,0.2)",
  },
  toolbarPrimaryButton: {
    background: "linear-gradient(135deg, #2563eb, #0ea5e9)",
    color: "#fff",
    border: "none",
    padding: "12px 18px",
    borderRadius: "14px",
    cursor: "pointer",
    fontWeight: 800,
    boxShadow: "0 14px 28px rgba(37,99,235,0.35)",
  },
  mainGrid: {
    display: "grid",
    gridTemplateColumns: "0.95fr 1.25fr",
    gap: "20px",
    alignItems: "start",
  },
  leftColumn: {
    display: "grid",
    gap: "20px",
  },
  rightColumn: {
    display: "grid",
    gap: "20px",
  },
  panel: {
    background: "rgba(15,23,42,0.72)",
    border: "1px solid rgba(148,163,184,0.12)",
    borderRadius: "22px",
    padding: "22px",
    backdropFilter: "blur(14px)",
    boxShadow: "0 20px 50px rgba(2,6,23,0.24)",
  },
  panelHeader: {
    marginBottom: "18px",
  },
  panelTitle: {
    margin: 0,
    fontSize: "22px",
    fontWeight: 800,
    color: "#f8fafc",
  },
  panelSubtitle: {
    marginTop: "8px",
    marginBottom: 0,
    color: "#94a3b8",
    lineHeight: 1.6,
    fontSize: "14px",
  },
  label: {
    display: "block",
    marginBottom: "8px",
    marginTop: "14px",
    color: "#cbd5e1",
    fontSize: "14px",
    fontWeight: 600,
  },
  input: {
    width: "100%",
    padding: "12px 14px",
    borderRadius: "14px",
    border: "1px solid rgba(148,163,184,0.18)",
    background: "rgba(2,6,23,0.7)",
    color: "#f8fafc",
    outline: "none",
    boxSizing: "border-box",
    fontSize: "14px",
  },
  primaryButton: {
    width: "100%",
    marginTop: "18px",
    background: "linear-gradient(135deg, #2563eb, #0ea5e9)",
    color: "#fff",
    border: "none",
    padding: "14px 18px",
    borderRadius: "16px",
    cursor: "pointer",
    fontWeight: 800,
    fontSize: "14px",
    boxShadow: "0 14px 28px rgba(37,99,235,0.28)",
  },
  secondaryButton: {
    width: "100%",
    marginTop: "18px",
    background: "linear-gradient(135deg, #0f766e, #06b6d4)",
    color: "#fff",
    border: "none",
    padding: "14px 18px",
    borderRadius: "16px",
    cursor: "pointer",
    fontWeight: 800,
    fontSize: "14px",
    boxShadow: "0 14px 28px rgba(8,145,178,0.24)",
  },
  formGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
    gap: "14px",
  },
  forecastSummaryRow: {
    display: "flex",
    flexWrap: "wrap",
    gap: "10px",
    marginBottom: "16px",
  },
  summaryPill: {
    background: "rgba(30,41,59,0.9)",
    border: "1px solid rgba(148,163,184,0.12)",
    borderRadius: "14px",
    padding: "10px 14px",
    minWidth: "110px",
  },
  summaryPillLabel: {
    fontSize: "12px",
    color: "#94a3b8",
    marginBottom: "4px",
  },
  summaryPillValue: {
    fontWeight: 700,
    color: "#f8fafc",
  },
  tableWrap: {
    overflowX: "auto",
    borderRadius: "16px",
    border: "1px solid rgba(148,163,184,0.1)",
    background: "rgba(2,6,23,0.5)",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
  },
  th: {
    textAlign: "left",
    padding: "14px",
    borderBottom: "1px solid rgba(148,163,184,0.12)",
    color: "#cbd5e1",
    fontSize: "13px",
    fontWeight: 700,
    background: "rgba(15,23,42,0.65)",
  },
  td: {
    padding: "14px",
    borderBottom: "1px solid rgba(148,163,184,0.08)",
    color: "#e2e8f0",
    fontSize: "14px",
  },
  infoBox: {
    marginTop: "12px",
    background: "rgba(30,41,59,0.8)",
    padding: "14px",
    borderRadius: "16px",
    border: "1px solid rgba(148,163,184,0.12)",
  },
  infoText: {
    marginBottom: "8px",
    color: "#f8fafc",
  },
  infoList: {
    color: "#94a3b8",
    marginTop: "6px",
  },
  emptyState: {
    minHeight: "140px",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    textAlign: "center",
    borderRadius: "18px",
    background: "rgba(2,6,23,0.42)",
    border: "1px dashed rgba(148,163,184,0.18)",
    color: "#94a3b8",
    padding: "18px",
    lineHeight: 1.7,
  },
  metricsGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
    gap: "14px",
  },
  metricCard: {
    background: "rgba(2,6,23,0.52)",
    border: "1px solid rgba(148,163,184,0.1)",
    borderRadius: "18px",
    padding: "18px",
  },
  metricCardHighlight: {
    background: "linear-gradient(135deg, rgba(37,99,235,0.18), rgba(14,165,233,0.12))",
    border: "1px solid rgba(96,165,250,0.28)",
    boxShadow: "0 14px 28px rgba(37,99,235,0.16)",
  },
  metricLabel: {
    color: "#94a3b8",
    fontSize: "13px",
    marginBottom: "8px",
  },
  metricValue: {
    fontSize: "26px",
    fontWeight: 800,
    color: "#f8fafc",
  },
};