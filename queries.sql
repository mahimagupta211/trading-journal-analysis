-- Load data/trades.csv into a table named trades (SQLite, PostgreSQL, or SQL Server).
-- Columns: trade_id, trade_date, symbol, instrument_type, strategy, side, quantity, net_pnl, fees

-- 1. Overall performance
SELECT COUNT(*) AS trades,
       ROUND(SUM(net_pnl), 2) AS net_pnl,
       ROUND(AVG(CASE WHEN net_pnl > 0 THEN 1.0 ELSE 0 END) * 100, 1) AS win_rate_pct,
       ROUND(SUM(CASE WHEN net_pnl > 0 THEN net_pnl END) /
             ABS(SUM(CASE WHEN net_pnl <= 0 THEN net_pnl END)), 2) AS profit_factor
FROM trades;

-- 2. Performance by strategy (GROUP BY + conditional aggregation)
SELECT strategy,
       COUNT(*) AS trades,
       ROUND(SUM(net_pnl), 2) AS net_pnl,
       ROUND(AVG(CASE WHEN net_pnl > 0 THEN 1.0 ELSE 0 END) * 100, 1) AS win_rate_pct
FROM trades
GROUP BY strategy
ORDER BY net_pnl DESC;

-- 3. Cumulative P&L and running peak (window functions)
WITH daily AS (
    SELECT trade_date, SUM(net_pnl) AS day_pnl
    FROM trades GROUP BY trade_date
),
cum AS (
    SELECT trade_date, day_pnl,
           SUM(day_pnl) OVER (ORDER BY trade_date) AS cum_pnl
    FROM daily
)
SELECT trade_date, day_pnl, cum_pnl,
       MAX(cum_pnl) OVER (ORDER BY trade_date) AS running_peak,
       cum_pnl - MAX(cum_pnl) OVER (ORDER BY trade_date) AS drawdown
FROM cum;

-- 4. Max drawdown (CTE on top of query 3)
WITH daily AS (SELECT trade_date, SUM(net_pnl) AS day_pnl FROM trades GROUP BY trade_date),
cum AS (SELECT trade_date, SUM(day_pnl) OVER (ORDER BY trade_date) AS cum_pnl FROM daily),
dd AS (SELECT cum_pnl - MAX(cum_pnl) OVER (ORDER BY trade_date) AS drawdown FROM cum)
SELECT MIN(drawdown) AS max_drawdown FROM dd;

-- 5. Monthly P&L with month-over-month change (LAG)
WITH monthly AS (
    SELECT SUBSTR(trade_date, 1, 7) AS month, SUM(net_pnl) AS pnl
    FROM trades GROUP BY SUBSTR(trade_date, 1, 7)
)
SELECT month, ROUND(pnl, 2) AS pnl,
       ROUND(pnl - LAG(pnl) OVER (ORDER BY month), 2) AS change_vs_prev
FROM monthly;

-- 6. Rank symbols within each instrument type
SELECT instrument_type, symbol, ROUND(SUM(net_pnl), 2) AS net_pnl,
       RANK() OVER (PARTITION BY instrument_type ORDER BY SUM(net_pnl) DESC) AS rank_in_type
FROM trades
GROUP BY instrument_type, symbol;

-- 7. Longest losing streak (gaps-and-islands)
WITH ordered AS (
    SELECT trade_id, net_pnl,
           ROW_NUMBER() OVER (ORDER BY trade_date, trade_id) AS rn,
           ROW_NUMBER() OVER (PARTITION BY (net_pnl > 0) ORDER BY trade_date, trade_id) AS grp_rn
    FROM trades
)
SELECT MAX(streak) AS longest_losing_streak FROM (
    SELECT COUNT(*) AS streak FROM ordered
    WHERE net_pnl <= 0 GROUP BY rn - grp_rn
);
