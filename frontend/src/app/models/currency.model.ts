export interface Currency {
  code: string;
  name: string;
}

export interface ExchangeRate {
  id: number;
  code: string;
  name: string;
  rate: string;
  effective_date: string;
  table: string;
}

export type Period = 'year' | 'quarter' | 'month' | 'day';

export interface GroupedRate {
  code: string;
  name: string;
  period: string;
  average_rate: string;
  min_rate: string;
  max_rate: string;
  samples: number;
}

export interface FetchResult {
  fetched: number;
  created: number;
  updated: number;
  start_date: string;
  end_date: string;
}
