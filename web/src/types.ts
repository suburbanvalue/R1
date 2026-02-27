export const PERF_COLS = ['1D', '1W', '1M', '3M', 'YTD', '1Y'] as const
export type PerfCol = (typeof PERF_COLS)[number]

export interface ETFReturns {
  price?: number | null
  '1D'?: number | null
  '1W'?: number | null
  '1M'?: number | null
  '3M'?: number | null
  YTD?: number | null
  '1Y'?: number | null
}

export interface ETFRow {
  name: string
  ticker: string
}

export interface Section {
  title: string
  items: ETFRow[]
}

export interface Group {
  label: string
  sections: Section[]
}

export interface MarketDataResponse {
  updated_at: string
  returns: Record<string, ETFReturns | undefined>
}
