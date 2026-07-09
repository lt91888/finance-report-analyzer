#!/usr/bin/env python3
"""
财报数据采集器 — 东方财富免费接口
用法:
  python fetcher.py 002230              # 自动识别市场
  python fetcher.py SZ002230            # 指定深圳
  python fetcher.py 600519              # 自动识别上海
  python fetcher.py 002230 --periods 4  # 最近4期
  python fetcher.py 002230 --all        # 全部数据
"""

import sys
import json
import argparse
import warnings
from datetime import datetime

warnings.filterwarnings("ignore")

try:
    import akshare as ak
    import pandas as pd
except ImportError as e:
    print(json.dumps({"error": f"依赖缺失: {e}", "fix": "pip install akshare pandas"}, ensure_ascii=False))
    sys.exit(1)


def normalize_code(code: str) -> tuple:
    """将股票代码标准化，返回 (em_prefix_format, ak_format)
    em_prefix_format: 用于东方财富接口的格式，如 'SZ002230'
    ak_format: 用于 stock_financial_analysis_indicator_em 的格式，如 '002230.SZ'
    """
    code = code.strip().upper()
    market = ""
    if code.startswith(("SH", "SZ", "BJ")):
        market = code[:2]
        digits = code[2:]
    elif code.isdigit():
        digits = code
        if len(code) != 6:
            raise ValueError(f"无效股票代码长度: {code}")
        if code.startswith(("0", "3")):
            market = "SZ"
        elif code.startswith("6"):
            market = "SH"
        elif code.startswith(("8", "4")):
            market = "BJ"
        else:
            raise ValueError(f"无法识别市场: {code}")
    else:
        raise ValueError(f"无法解析股票代码: {code}")
    
    em_format = f"{market}{digits}"
    ak_format = f"{digits}.{market}"
    return em_format, ak_format


def fetch_profit(symbol: str, periods: int = 8) -> dict:
    """利润表"""
    df = ak.stock_profit_sheet_by_report_em(symbol=symbol)
    if df.empty:
        return {"error": "利润表无数据"}
    
    # 取最近 periods 期
    df = df.head(periods)
    
    # 提取关键指标（带同比的）
    key_cols = [
        "REPORT_DATE", "REPORT_DATE_NAME",
        "TOTAL_OPERATE_INCOME", "TOTAL_OPERATE_INCOME_YOY",
        "OPERATE_COST", "OPERATE_COST_YOY",
        "SALE_EXPENSE", "SALE_EXPENSE_YOY",
        "MANAGE_EXPENSE", "MANAGE_EXPENSE_YOY",
        "RESEARCH_EXPENSE", "RESEARCH_EXPENSE_YOY",
        "FINANCE_EXPENSE", "FINANCE_EXPENSE_YOY",
        "OPERATE_PROFIT", "OPERATE_PROFIT_YOY",
        "TOTAL_PROFIT", "TOTAL_PROFIT_YOY",
        "INCOME_TAX", "INCOME_TAX_YOY",
        "NETPROFIT", "NETPROFIT_YOY",
        "PARENT_NETPROFIT", "PARENT_NETPROFIT_YOY",
        "DEDUCT_PARENT_NETPROFIT", "DEDUCT_PARENT_NETPROFIT_YOY",
        "BASIC_EPS", "BASIC_EPS_YOY",
        "DILUTED_EPS", "DILUTED_EPS_YOY",
    ]
    cols = [c for c in key_cols if c in df.columns]
    return df[cols].fillna(0).to_dict(orient="records")


def fetch_balance(symbol: str, periods: int = 8) -> dict:
    """资产负债表"""
    df = ak.stock_balance_sheet_by_report_em(symbol=symbol)
    if df.empty:
        return {"error": "资产负债表无数据"}
    
    df = df.head(periods)
    
    key_cols = [
        "REPORT_DATE", "REPORT_DATE_NAME",
        "MONETARYFUNDS", "MONETARYFUNDS_YOY",
        "ACCOUNTS_PAYABLE", "ACCOUNTS_PAYABLE_YOY",
        "INVENTORY", "INVENTORY_YOY",
        "TOTAL_CURRENT_ASSETS", "TOTAL_CURRENT_ASSETS_YOY",
        "FIXED_ASSET", "FIXED_ASSET_YOY",
        "INTANGIBLE_ASSET", "INTANGIBLE_ASSET_YOY",
        "GOODWILL", "GOODWILL_YOY",
        "TOTAL_ASSETS", "TOTAL_ASSETS_YOY",
        "TOTAL_CURRENT_LIAB", "TOTAL_CURRENT_LIAB_YOY",
        "TOTAL_NONCURRENT_LIAB", "TOTAL_NONCURRENT_LIAB_YOY",
        "TOTAL_LIABILITIES", "TOTAL_LIABILITIES_YOY",
        "TOTAL_EQUITY", "TOTAL_EQUITY_YOY",
        "TOTAL_LIAB_EQUITY", "TOTAL_LIAB_EQUITY_YOY",
    ]
    cols = [c for c in key_cols if c in df.columns]
    return df[cols].fillna(0).to_dict(orient="records")


def fetch_cashflow(symbol: str, periods: int = 8) -> dict:
    """现金流量表"""
    df = ak.stock_cash_flow_sheet_by_report_em(symbol=symbol)
    if df.empty:
        return {"error": "现金流量表无数据"}
    
    df = df.head(periods)
    
    key_cols = [
        "REPORT_DATE", "REPORT_DATE_NAME",
        "NETCASH_OPERATE", "NETCASH_OPERATE_YOY",
        "NETCASH_INVEST", "NETCASH_INVEST_YOY",
        "NETCASH_FINANCE", "NETCASH_FINANCE_YOY",
        "BEGIN_CASH", "BEGIN_CASH_YOY",
        "END_CASH", "END_CASH_YOY",
        "BEGIN_CASH_EQUIVALENTS", "BEGIN_CASH_EQUIVALENTS_YOY",
        "END_CASH_EQUIVALENTS", "END_CASH_EQUIVALENTS_YOY",
    ]
    cols = [c for c in key_cols if c in df.columns]
    return df[cols].fillna(0).to_dict(orient="records")


def fetch_indicators(ak_format_symbol: str) -> dict:
    """财务分析指标（最新一期）"""
    try:
        df = ak.stock_financial_analysis_indicator_em(symbol=ak_format_symbol)
        if df.empty:
            return {"error": "财务指标无数据"}
        df = df.head(1)
        cols = [c for c in [
            "REPORT_DATE", "REPORT_DATE_NAME",
            "ROEJQ", "ROEJQTZ",       # ROE(加权)及同比
            "ZZCJLL", "ZZCJLLTZ",     # 总资产利润率及同比
            "XSJLL",                   # 销售净利率
            "XSMLL",                   # 销售毛利率
            "ZCFZL", "ZCFZLTZ",       # 资产负债率及同比
            "LD", "SD",                # 流动比率、速动比率
            "TOAZZL", "TOAZZLTZ",     # 总资产周转率及同比
            "CHZZL",                   # 存货周转率
            "YSZKZZL",                 # 应收账款周转率
            "BPS", "BPSTZ",           # 每股净资产及同比
            "EPSJB", "EPSJBTZ",       # 基本每股收益及同比
            "MGJYXJJE", "MGJYXJJETZ", # 每股经营现金流及同比
            "ROIC", "ROICTZ",         # 投入资本回报率及同比
        ] if c in df.columns]
        return df[cols].fillna(0).to_dict(orient="records")
    except Exception as e:
        return {"error": str(e)}


def fetch_forecast(symbol: str) -> dict:
    """业绩预告（通过巨潮资讯）"""
    try:
        digits = symbol[2:] if symbol[:2].isalpha() else symbol
        # 尝试 stock_rank_forecast_cninfo — 机构盈利预测排名
        df = ak.stock_rank_forecast_cninfo(symbol=digits)
        if df is not None and not df.empty:
            return df.head(5).fillna("").to_dict(orient="records")
        return {"info": "暂无机构盈利预测数据"}
    except Exception as e:
        return {"info": f"业绩预告功能暂不可用（可手动搜索新闻补充）"}


def main():
    parser = argparse.ArgumentParser(description="财报数据采集器 (东方财富免费接口)")
    parser.add_argument("code", help="股票代码，如 002230 或 SZ002230")
    parser.add_argument("--periods", type=int, default=8, help="报告期数，默认8期")
    parser.add_argument("--all", action="store_true", help="获取全部数据")
    parser.add_argument("--json", action="store_true", default=True, help="JSON输出")
    
    args = parser.parse_args()
    
    try:
        em_symbol, ak_symbol = normalize_code(args.code)
    except ValueError as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        sys.exit(1)
    
    result = {
        "stock_code": args.code.upper(),
        "fetch_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "data": {}
    }
    
    print(f"📊 正在采集 {args.code} 财报数据...", file=sys.stderr)
    
    print(f"  [1/5] 利润表...", file=sys.stderr, end=" ")
    result["data"]["profit_sheet"] = fetch_profit(em_symbol, args.periods)
    print(f"{len(result['data']['profit_sheet'])} 期", file=sys.stderr)
    
    print(f"  [2/5] 资产负债表...", file=sys.stderr, end=" ")
    result["data"]["balance_sheet"] = fetch_balance(em_symbol, args.periods)
    print(f"{len(result['data']['balance_sheet'])} 期", file=sys.stderr)
    
    print(f"  [3/5] 现金流量表...", file=sys.stderr, end=" ")
    result["data"]["cashflow_sheet"] = fetch_cashflow(em_symbol, args.periods)
    print(f"{len(result['data']['cashflow_sheet'])} 期", file=sys.stderr)
    
    print(f"  [4/5] 财务分析指标...", file=sys.stderr, end=" ")
    result["data"]["indicators"] = fetch_indicators(ak_symbol)
    print(f"{'✅' if 'error' not in str(result['data']['indicators']) else '❌'}", file=sys.stderr)
    
    print(f"  [5/5] 业绩预告...", file=sys.stderr, end=" ")
    result["data"]["forecast"] = fetch_forecast(em_symbol)
    print(f"{'✅' if 'info' not in str(result['data']['forecast']) else '⏳'}", file=sys.stderr)
    
    print(file=sys.stderr)
    
    if args.json:
        print(json.dumps(result, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
