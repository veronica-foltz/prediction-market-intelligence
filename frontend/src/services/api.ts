import axios from "axios";

const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_URL ||
    "http://127.0.0.1:8000",
  timeout: 30000,
});

export interface Outcome {
  name: string;
  price: number;
  implied_probability: number;
  token_id?: string;
}

export interface Market {
  id: string;
  question: string;
  provider: string;
  outcomes: Outcome[];
  volume?: number;
  liquidity?: number;
  end_date?: string;
  active: boolean;
}

export const getMarkets = async (
  provider: string,
  limit = 30,
  signal?: AbortSignal
): Promise<Market[]> => {
  const response = await api.get(
    `/providers/${provider}/markets`,
    { params: { limit }, timeout: 100000, signal }
  );

  return response.data;
};

export const getHistory = async (tokenId: string) => {
  const response = await api.get(
    `/markets/history/${tokenId}`,
    {
      params: {
        interval: "1w",
        fidelity: 60,
      },
    }
  );

  return response.data;
};

export const forecast = async (
  prices: number[],
  model: string,
  periods = 10
) => {
  const response = await api.post(
    `/forecasting/${model}`,
    { prices, periods }
  );

  return response.data;
};

export const simulate = async (
  probability: number,
  volatility: number,
  drift: number
) => {
  const response = await api.post("/risk/monte-carlo", {
    current_probability: probability,
    volatility,
    drift,
    periods: 30,
    simulations: 10000,
    seed: 42,
  });

  return response.data;
};

export const backtest = async (
  prices: number[],
  model: string
) => {
  const response = await api.post(
    "/backtesting/walk-forward",
    {
      prices,
      model,
      training_window: 5,
    }
  );

  return response.data;
};

export const evaluate = async (
  predictions: number[],
  outcomes: number[]
) => {
  const response = await api.post(
    "/backtesting/evaluate",
    { predictions, outcomes }
  );

  return response.data;
};

export const compareMarkets = async (
  question: string,
  first: number,
  second: number
) => {
  const response = await api.post("/analytics/compare", {
    question,
    equivalent_contracts_confirmed: true,
    probabilities: [
      {
        provider: "polymarket",
        probability: first,
        weight: 1,
      },
      {
        provider: "kalshi",
        probability: second,
        weight: 1,
      },
    ],
  });

  return response.data;
};

export const bayesian = async (
  successes: number,
  failures: number
) => {
  const response = await api.post(
    "/forecasting/bayesian",
    {
      prior_alpha: 1,
      prior_beta: 1,
      successes,
      failures,
    }
  );

  return response.data;
};
