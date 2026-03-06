#!/usr/bin/env python3
"""抓取股票历史数据并生成可交互式 HTML 图表。"""

from __future__ import annotations

import argparse
from pathlib import Path


def fetch_stock_data(symbol: str, start: str, end: str, interval: str):
    """使用 yfinance 拉取股票数据。"""
    import yfinance as yf

    data = yf.download(symbol, start=start, end=end, interval=interval, progress=False)
    if data.empty:
        raise ValueError(
            f"未获取到数据，请检查股票代码 '{symbol}' 是否正确，或调整时间范围。"
        )
    return data


def build_interactive_html(data, symbol: str, output: Path) -> None:
    """使用 Plotly 生成可交互式 HTML 图表。"""
    import plotly.graph_objects as go

    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=data.index,
            y=data["Close"],
            mode="lines",
            name="收盘价",
            line={"color": "#1f77b4", "width": 2},
            hovertemplate="日期: %{x|%Y-%m-%d}<br>收盘价: %{y:.2f}<extra></extra>",
        )
    )

    figure.update_layout(
        title=f"{symbol} 收盘价走势（交互式）",
        xaxis_title="日期",
        yaxis_title="价格",
        template="plotly_white",
        hovermode="x unified",
        xaxis={"rangeslider": {"visible": True}},
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    figure.write_html(output, include_plotlyjs="cdn", full_html=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="抓取股票数据并生成可交互式 HTML")
    parser.add_argument("symbol", help="股票代码，例如 AAPL、MSFT、TSLA")
    parser.add_argument("--start", default="2024-01-01", help="开始日期，格式 YYYY-MM-DD")
    parser.add_argument("--end", default=None, help="结束日期，格式 YYYY-MM-DD")
    parser.add_argument(
        "--interval",
        default="1d",
        choices=["1d", "1wk", "1mo"],
        help="K线周期",
    )
    parser.add_argument(
        "--output",
        default="stock_price.html",
        type=Path,
        help="输出 HTML 文件路径",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data = fetch_stock_data(args.symbol, args.start, args.end, args.interval)
    build_interactive_html(data, args.symbol, args.output)
    print(f"交互式图表已保存到: {args.output.resolve()}")


if __name__ == "__main__":
    main()
