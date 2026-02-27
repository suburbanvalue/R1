/**
 * Static ETF universe — keep in sync with api/main.py SECTIONS.
 *
 * All tickers are US-listed (USD) to ensure reliable yfinance data.
 * UCITS / .L / .DE tickers are avoided — Yahoo Finance has incomplete
 * and often stale coverage for European-listed share classes.
 */

import type { Group } from './types'

export const GROUPS: Group[] = [
  {
    label: 'FACTORS',
    sections: [
      {
        title: 'US Factors',
        items: [
          { name: 'Value',        ticker: 'VLUE' },
          { name: 'Momentum',     ticker: 'MTUM' },
          { name: 'Quality',      ticker: 'QUAL' },
          { name: 'Min Vol',      ticker: 'USMV' },
          { name: 'Growth',       ticker: 'VUG'  },
          { name: 'Dividend',     ticker: 'VYM'  },
          { name: 'Equal Weight', ticker: 'RSP'  },
          { name: 'Low Size',     ticker: 'SIZE' },
        ],
      },
      {
        title: 'Europe / Intl Factors',
        items: [
          { name: 'EAFE Value',      ticker: 'EFV'  },
          { name: 'EAFE Momentum',   ticker: 'IMTM' },
          { name: 'EAFE Quality',    ticker: 'IQLT' },
          { name: 'EAFE Min Vol',    ticker: 'EFAV' },
          { name: 'EAFE Low Vol',    ticker: 'IDLV' },
          { name: 'Intl Dividend',   ticker: 'IDV'  },
          { name: 'Intl Value',      ticker: 'IVAL' },
        ],
      },
      {
        title: 'Global Factors',
        items: [
          { name: 'Min Vol',         ticker: 'ACWV' },
          { name: 'Multifactor',     ticker: 'ACWF' },
          { name: 'Value',           ticker: 'GVAL' },
          { name: 'Momentum',        ticker: 'GMOM' },
          { name: 'Quality',         ticker: 'IQLT' },
          { name: 'Shareholder Yld', ticker: 'SYLD' },
        ],
      },
    ],
  },
  {
    label: 'SECTORS',
    sections: [
      {
        title: 'US Sectors',
        items: [
          { name: 'Technology',    ticker: 'XLK'  },
          { name: 'Cons. Disc.',   ticker: 'XLY'  },
          { name: 'Cons. Staples', ticker: 'XLP'  },
          { name: 'Energy',        ticker: 'XLE'  },
          { name: 'Financials',    ticker: 'XLF'  },
          { name: 'Health Care',   ticker: 'XLV'  },
          { name: 'Industrials',   ticker: 'XLI'  },
          { name: 'Materials',     ticker: 'XLB'  },
          { name: 'Real Estate',   ticker: 'XLRE' },
          { name: 'Utilities',     ticker: 'XLU'  },
          { name: 'Comm. Svcs',    ticker: 'XLC'  },
        ],
      },
      {
        title: 'Europe Sectors',
        items: [
          { name: 'Financials',    ticker: 'EUFN' },
          { name: 'Technology',    ticker: 'ESGE' },
          { name: 'Health Care',   ticker: 'IHF'  },
          { name: 'Energy',        ticker: 'IXC'  },
          { name: 'Real Estate',   ticker: 'IFEU' },
          { name: 'Broad Europe',  ticker: 'IEUR' },
          { name: 'Eurozone',      ticker: 'EZU'  },
          { name: 'UK',            ticker: 'EWU'  },
          { name: 'Germany',       ticker: 'EWG'  },
        ],
      },
      {
        title: 'Global Sectors',
        items: [
          { name: 'Technology',    ticker: 'IXN' },
          { name: 'Health Care',   ticker: 'IXJ' },
          { name: 'Energy',        ticker: 'IXC' },
          { name: 'Financials',    ticker: 'IXG' },
          { name: 'Industrials',   ticker: 'EXI' },
          { name: 'Materials',     ticker: 'MXI' },
          { name: 'Cons. Staples', ticker: 'KXI' },
          { name: 'Cons. Disc.',   ticker: 'RXI' },
          { name: 'Telecom',       ticker: 'IXP' },
        ],
      },
    ],
  },
  {
    label: 'SIZE',
    sections: [
      {
        title: 'US Size',
        items: [
          { name: 'Large Cap', ticker: 'IVV' },
          { name: 'Mid Cap',   ticker: 'IJH' },
          { name: 'Small Cap', ticker: 'IJR' },
          { name: 'Micro Cap', ticker: 'IWC' },
        ],
      },
      {
        title: 'Europe Size',
        items: [
          { name: 'Europe Broad', ticker: 'IEUR' },
          { name: 'Eurozone LC',  ticker: 'EZU'  },
          { name: 'Europe SC',    ticker: 'IEUS' },
          { name: 'Intl SC',      ticker: 'SCHC' },
        ],
      },
      {
        title: 'Global Size',
        items: [
          { name: 'All World',   ticker: 'VT'   },
          { name: 'ACWI',        ticker: 'ACWI' },
          { name: 'ACWI ex-US',  ticker: 'ACWX' },
          { name: 'Ex-US Small', ticker: 'VSS'  },
          { name: 'Intl Small',  ticker: 'SCHC' },
        ],
      },
    ],
  },
]
