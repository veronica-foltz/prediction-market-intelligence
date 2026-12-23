import { useEffect, useState } from "react";

import {
  Activity,
  BarChart3,
  TrendingUp,
  Database,
  Shield,
  GitCompare,
  Target,
  Brain,
  Globe,
  Search,
} from "lucide-react";

import {
  ResponsiveContainer,
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

import {
  getMarkets,
  getHistory,
  forecast,
  simulate,
  backtest,
  evaluate,
  compareMarkets,
  bayesian,
} from "./services/api";

import type { Market } from "./services/api";

import "./App.css";

const SAMPLE = "0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65";

const percent = (value: number) =>
  `${(value * 100).toFixed(2)}%`;

const parseNumbers = (value: string) => {
  const parts = value.split(",").map((v) => v.trim());

  if (parts.some((v) => !v || !Number.isFinite(Number(v)))) {
    throw new Error("Enter valid comma-separated numbers.");
  }

  return parts.map(Number);
};

const navigation = [
  { name: "Markets", icon: Globe },
  { name: "Forecasting", icon: TrendingUp },
  { name: "Bayesian Inference", icon: Brain },
  { name: "Monte Carlo", icon: Activity },
  { name: "Market Comparison", icon: GitCompare },
  { name: "Backtesting", icon: BarChart3 },
  { name: "Model Evaluation", icon: Target },
];

function App() {
  const [page, setPage] = useState("Markets");
  const [provider, setProvider] = useState("polymarket");
  const [markets, setMarkets] = useState<Market[]>([]);
  const [search, setSearch] = useState("");
  const [prices, setPrices] = useState(SAMPLE);
  const [model, setModel] = useState("linear");
  const [probability, setProbability] = useState(0.6);
  const [volatility, setVolatility] = useState(0.05);
  const [drift, setDrift] = useState(0.002);
  const [first, setFirst] = useState(0.65);
  const [second, setSecond] = useState(0.78);
  const [question, setQuestion] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [successes, setSuccesses] = useState(7);
  const [failures, setFailures] = useState(3);
  const [outcomes, setOutcomes] = useState("1, 0, 1, 0, 1");
  const [predictions, setPredictions] = useState(
    "0.8, 0.2, 0.9, 0.3, 0.7"
  );

  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [marketLoading, setMarketLoading] = useState(false);
  const [marketRefresh, setMarketRefresh] = useState(0);
  const [error, setError] = useState("");

  const run = async (action: () => Promise<any>) => {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      setResult(await action());
    } catch (err: any) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : err.message || "Request failed"
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (page !== "Markets") {
      setMarketLoading(false);
      return;
    }

    const controller = new AbortController();
    setMarketLoading(true);
    setError("");
    setMarkets([]);

    getMarkets(provider, 30, controller.signal)
      .then((data) => {
        if (!controller.signal.aborted) setMarkets(data);
      })
      .catch((err) => {
        if (!controller.signal.aborted) {
          const detail = err.response?.data?.detail;
          setError(
            typeof detail === "string"
              ? `${detail}. Please retry in a moment.`
              : err.code === "ECONNABORTED"
                ? "The market data request timed out. Please retry."
                : "Unable to reach the market data service. Please retry in a moment."
          );
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setMarketLoading(false);
      });

    return () => controller.abort();
  }, [provider, page, marketRefresh]);

  const changePage = (name: string) => {
    setPage(name);
    setResult(null);
    setError("");
  };

  const loadMarketHistory = async (tokenId: string) => {
    setLoading(true);
    setError("");

    try {
      const history = await getHistory(tokenId);

      if (history.prices.length < 3) {
        throw new Error("Insufficient historical data.");
      }

      setPrices(
        history.prices
          .map((point: any) => point.price)
          .join(", ")
      );

      changePage("Forecasting");
    } catch (err: any) {
      setError(err.message || "Unable to retrieve history.");
    } finally {
      setLoading(false);
    }
  };

  const filtered = markets.filter((market) =>
    market.question.toLowerCase().includes(search.toLowerCase())
  );

  const metric = (label: string, value: string | number) => (
    <div className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );

  const chart = (data: any[], keys: string[]) => (
    <div className="chart">
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={data}>
          <CartesianGrid stroke="#262626" strokeDasharray="3 3" />
          <XAxis dataKey="period" stroke="#737373" />
          <YAxis domain={[0, 1]} stroke="#737373" />
          <Tooltip />
          <Legend />
          {keys.map((key, index) => (
            <Line
              key={key}
              type="monotone"
              dataKey={key}
              stroke={["#4ade80", "#e5e5e5", "#fbbf24"][index]}
              strokeWidth={2}
              dot={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          <Activity size={30} />
          <div>
            <strong>MarketIntel</strong>
            <small>Quantitative Research</small>
          </div>
        </div>

        <div className="nav-label">RESEARCH WORKSPACE</div>

        {navigation.map(({ name, icon: Icon }) => (
          <button
            key={name}
            className={`nav-button ${page === name ? "active" : ""}`}
            onClick={() => changePage(name)}
            disabled={loading}
          >
            <Icon size={19} />
            {name}
          </button>
        ))}

        <div className="sidebar-footer">
          <Shield size={17} />
          Research use only
        </div>
      </aside>

      <main>
        <header>
          <div>
            <div className="eyebrow">PREDICTION MARKET INTELLIGENCE</div>
            <h1>{page}</h1>
            <p>
              Statistical forecasting and quantitative market research
            </p>
          </div>

          <div className="status">
            <Database size={16} />
            Research Platform
          </div>
        </header>

        {error && <div className="error">{error}</div>}
        {marketLoading && page === "Markets" && (
          <div className="loading" role="status">
            Connecting to {provider === "polymarket" ? "Polymarket" : "Kalshi"}…
            The first request after inactivity may take up to a minute to load.
          </div>
        )}
        {loading && <div className="loading" role="status">Processing request...</div>}

        {page === "Markets" && (
          <>
            <div className="metrics">
              {metric("Markets Retrieved", markets.length)}
              {metric("Data Provider", provider)}
              {metric("Markets Displayed", filtered.length)}
            </div>

            <section className="panel">
              <div className="toolbar">
                <select
                  value={provider}
                  onChange={(e) => setProvider(e.target.value)}
                >
                  <option value="polymarket">Polymarket</option>
                  <option value="kalshi">Kalshi</option>
                </select>

                <button
                  onClick={() => setMarketRefresh((value) => value + 1)}
                  disabled={marketLoading || loading}
                >
                  {error ? "Retry" : "Refresh markets"}
                </button>

                <div className="search">
                  <Search size={18} />
                  <input
                    placeholder="Search retrieved markets..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                  />
                </div>
              </div>

              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Market</th>
                      <th>Probability</th>
                      <th>Volume</th>
                      <th>Action</th>
                    </tr>
                  </thead>

                  <tbody>
                    {!marketLoading && !error && filtered.length === 0 && (
                      <tr><td colSpan={4}>No matching markets available.</td></tr>
                    )}
                    {filtered.map((market) => (
                      <tr key={`${market.provider}-${market.id}`}>
                        <td>
                          <strong>{market.question}</strong>
                          <small>{market.provider}</small>
                        </td>

                        <td>
                          {market.outcomes.map((outcome) => (
                            <div className="outcome" key={outcome.name}>
                              {outcome.name}: {percent(outcome.price)}
                            </div>
                          ))}
                        </td>

                        <td>
                          {market.volume?.toLocaleString() ?? "N/A"}
                        </td>

                        <td>
                          {market.provider === "polymarket" &&
                          market.outcomes[0]?.token_id ? (
                            <button
                              disabled={loading || marketLoading}
                              onClick={() =>
                                loadMarketHistory(
                                  market.outcomes[0].token_id!
                                )
                              }
                            >
                              Analyze
                            </button>
                          ) : (
                            <span className="muted">No history</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}

        {page === "Forecasting" && (
          <>
            <section className="panel">
              <h2>Statistical Probability Forecast</h2>

              <label>Historical probabilities (oldest first)</label>
              <textarea
                value={prices}
                onChange={(e) => setPrices(e.target.value)}
              />

              <label>Forecasting model</label>
              <select value={model} onChange={(e) => setModel(e.target.value)}>
                <option value="linear">Linear Regression</option>
                <option value="exponential">Exponential Smoothing</option>
              </select>

              <button
                disabled={loading}
                onClick={() =>
                  run(async () => {
                    const data = parseNumbers(prices);
                    const response = await forecast(data, model);
                    return { ...response, inputPrices: data };
                  })
                }
              >
                Generate Forecast
              </button>
            </section>

            {result && (
              <>
                <div className="metrics">
                  {metric("Current Probability", percent(result.current_probability))}
                  {metric("Final Forecast", percent(result.forecast.at(-1)))}
                  {metric("Observations", result.observations)}
                </div>

                <section className="panel">
                  <h2>Probability Projection</h2>

                  {chart(
                    [
                      ...result.inputPrices.map((value: number, i: number) => ({
                        period: i + 1,
                        historical: value,
                        forecast:
                          i === result.inputPrices.length - 1
                            ? value
                            : undefined,
                      })),
                      ...result.forecast.map((value: number, i: number) => ({
                        period: result.inputPrices.length + i + 1,
                        forecast: value,
                      })),
                    ],
                    ["historical", "forecast"]
                  )}
                </section>
              </>
            )}
          </>
        )}

        {page === "Bayesian Inference" && (
          <>
            <section className="panel">
              <h2>Bayesian Probability Estimation</h2>
              <p>Use comparable, independently resolved binary events.</p>

              <label>Successful outcomes</label>
              <input
                type="number"
                min="0"
                value={successes}
                onChange={(e) => setSuccesses(Number(e.target.value))}
              />

              <label>Failed outcomes</label>
              <input
                type="number"
                min="0"
                value={failures}
                onChange={(e) => setFailures(Number(e.target.value))}
              />

              <button
                disabled={loading}
                onClick={() => run(() => bayesian(successes, failures))}
              >
                Calculate Posterior
              </button>
            </section>

            {result && (
              <div className="metrics">
                {metric("Prior Probability", percent(result.prior_probability))}
                {metric("Posterior Probability", percent(result.posterior_probability))}
                {metric("95% Credible Interval",
                  `${percent(result.credible_interval_lower)} – ${percent(result.credible_interval_upper)}`
                )}
              </div>
            )}
          </>
        )}

        {page === "Monte Carlo" && (
          <>
            <section className="panel">
              <h2>Monte Carlo Risk Simulation</h2>

              <label>Current probability (0–1)</label>
              <input
                type="number"
                min="0"
                max="1"
                step="0.01"
                value={probability}
                onChange={(e) => setProbability(Number(e.target.value))}
              />

              <label>Volatility per period</label>
              <input
                type="number"
                min="0"
                step="0.01"
                value={volatility}
                onChange={(e) => setVolatility(Number(e.target.value))}
              />

              <label>Drift per period</label>
              <input
                type="number"
                step="0.001"
                value={drift}
                onChange={(e) => setDrift(Number(e.target.value))}
              />

              <button
                disabled={loading}
                onClick={() =>
                  run(() => simulate(probability, volatility, drift))
                }
              >
                Run 10,000 Simulations
              </button>
            </section>

            {result && (
              <>
                <div className="metrics">
                  {metric("Mean Final Probability", percent(result.mean_final_probability))}
                  {metric("Probability of Increase", percent(result.probability_of_increase))}
                  {metric("Probability of Decrease", percent(result.probability_of_decrease))}
                </div>

                <section className="panel">
                  <h2>Simulation Distribution</h2>

                  <ResponsiveContainer width="100%" height={340}>
                    <AreaChart
                      data={result.mean_path.map((value: number, i: number) => ({
                        period: i,
                        mean: value,
                        lower: result.lower_path[i],
                        upper: result.upper_path[i],
                        band: [result.lower_path[i], result.upper_path[i]],
                      }))}
                    >
                      <CartesianGrid stroke="#262626" />
                      <XAxis dataKey="period" stroke="#737373" />
                      <YAxis domain={[0, 1]} stroke="#737373" />
                      <Tooltip />
                      <Legend />
                      <Area
                        dataKey="band"
                        name="90% Simulation Band"
                        stroke="none"
                        fill="#4ade80"
                        fillOpacity={0.15}
                      />
                      <Area
                        dataKey="mean"
                        name="Mean Probability"
                        stroke="#4ade80"
                        fill="none"
                        strokeWidth={3}
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </section>
              </>
            )}
          </>
        )}

        {page === "Market Comparison" && (
          <>
            <section className="panel">
              <h2>Cross-Market Probability Analysis</h2>

              <label>Event question</label>
              <input
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Enter equivalent market question"
              />

              <label>Polymarket probability</label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={first}
                onChange={(e) => setFirst(Number(e.target.value))}
              />

              <label>Kalshi probability</label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="1"
                value={second}
                onChange={(e) => setSecond(Number(e.target.value))}
              />

              <label className="checkbox-label">
                <input
                  type="checkbox"
                  checked={confirmed}
                  onChange={(e) => setConfirmed(e.target.checked)}
                />
                I verified that both contracts have equivalent resolution rules.
              </label>

              <button
                disabled={loading || !confirmed || !question.trim()}
                onClick={() =>
                  run(() => compareMarkets(question, first, second))
                }
              >
                Compare Markets
              </button>
            </section>

            {result && (
              <div className="metrics">
                {metric("Consensus", percent(result.consensus_probability))}
                {metric("Probability Spread", percent(result.probability_spread))}
                {metric("Discrepancy", result.discrepancy_level)}
              </div>
            )}
          </>
        )}

        {page === "Backtesting" && (
          <>
            <section className="panel">
              <h2>Walk-Forward Backtesting</h2>

              <label>Historical probabilities (oldest first)</label>
              <textarea
                value={prices}
                onChange={(e) => setPrices(e.target.value)}
              />

              <label>Forecasting model</label>
              <select value={model} onChange={(e) => setModel(e.target.value)}>
                <option value="linear">Linear Regression</option>
                <option value="exponential">Exponential Smoothing</option>
              </select>

              <button
                disabled={loading}
                onClick={() =>
                  run(() => backtest(parseNumbers(prices), model))
                }
              >
                Run Backtest
              </button>
            </section>

            {result && (
              <>
                <div className="metrics">
                  {metric("Model RMSE", result.rmse.toFixed(4))}
                  {metric("Baseline RMSE", result.baseline_rmse.toFixed(4))}
                  {metric("Outperforms Baseline", result.outperforms_baseline ? "Yes" : "No")}
                </div>

                <section className="panel">
                  <h2>Forecast Performance</h2>

                  {chart(
                    result.actual.map((value: number, i: number) => ({
                      period: result.indices[i] + 1,
                      actual: value,
                      predicted: result.predictions[i],
                      baseline: result.baseline_predictions[i],
                    })),
                    ["actual", "predicted", "baseline"]
                  )}
                </section>
              </>
            )}
          </>
        )}

        {page === "Model Evaluation" && (
          <>
            <section className="panel">
              <h2>Probabilistic Model Evaluation</h2>

              <label>Predicted event probabilities</label>
              <textarea
                value={predictions}
                onChange={(e) => setPredictions(e.target.value)}
              />

              <label>Resolved binary outcomes (0 or 1)</label>
              <textarea
                value={outcomes}
                onChange={(e) => setOutcomes(e.target.value)}
              />

              <button
                disabled={loading}
                onClick={() =>
                  run(() =>
                    evaluate(
                      parseNumbers(predictions),
                      parseNumbers(outcomes)
                    )
                  )
                }
              >
                Evaluate Model
              </button>
            </section>

            {result && (
              <div className="metrics">
                {metric("Brier Score", result.brier_score.toFixed(4))}
                {metric("Log Loss", result.log_loss.toFixed(4))}
                {metric("Accuracy", percent(result.accuracy))}
                {metric("Brier Skill Score", percent(result.brier_skill_score))}
                {metric("Calibration Error", percent(result.calibration.expected_calibration_error))}
              </div>
            )}
          </>
        )}

        <footer>
          MarketIntel • Quantitative Research Platform • Not a trading system
        </footer>
      </main>
    </div>
  );
}

export default App;
