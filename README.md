# 财报解析器 (Finance Report Analyzer) 📊

**零成本、免 API 的 A 股财报分析工具** — 通过东方财富免费接口获取利润表、资产负债表、现金流量表和核心财务指标，附带专业分析框架。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

## 亮点

- 🆓 **完全免费** — 依赖东方财富公开接口 + akshare，无需任何 API Key 或 Token
- 🚀 **一键取数** — `python fetcher.py 000333` 即可获取全部三张报表 + 财务指标
- 📖 **内置分析框架** — 营收成长性、利润质量、资产结构、现金流健康度逐层解读
- 🎯 **面向决策** — 不只给数据，还告诉你怎么看、看什么

## 快速开始

```bash
# 安装依赖
pip install akshare pandas

# 取数（自动识别市场）
python fetcher.py 002230

# 指定期数
python fetcher.py 002230 --periods 4

# 指定市场前缀
python fetcher.py SZ002230
```

## 输出数据

| 模块 | 说明 |
|------|------|
| `profit_sheet` | 利润表（营收、费用、利润等，含同比） |
| `balance_sheet` | 资产负债表（资产、负债、权益，含同比） |
| `cashflow_sheet` | 现金流量表（经营/投资/筹资现金流，含同比） |
| `indicators` | 核心财务指标（ROE、毛利率、资产负债率、ROIC 等） |
| `forecast` | 机构盈利预测（如有） |

## 分析框架

项目自带完整的分析框架（见 `SKILL.md`），覆盖五个维度：

1. **营收与成长性** — 收入趋势、利润质量、扣非分析
2. **利润质量与费用结构** — 毛利率、净利率、研发/销售/管理费用
3. **资产结构与财务安全** — 资产负债率、商誉、现金覆盖
4. **现金流健康度** — 经营/投资/筹资现金流组合判读
5. **核心指标速查** — ROE、ROIC、EPS、BPS 等

## 使用示例

```bash
$ python fetcher.py 000333
📊 正在采集 000333 财报数据...
  [1/5] 利润表... 8 期
  [2/5] 资产负债表... 8 期
  [3/5] 现金流量表... 8 期
  [4/5] 财务分析指标... ✅
  [5/5] 业绩预告... ⏳

# JSON 输出到 stdout，可直接管道处理
python fetcher.py 002230 | jq '.data.profit_sheet[0].TOTAL_OPERATE_INCOME'
```

## 注意事项

- 非金融行业适用（银行/保险/券商报表结构特殊）
- 数据来自东方财富，与证监会披露一致，同比为东财计算
- 每次抓取约 15–25 秒（3 张表 × 多页数据）
- 部分季报可能不披露全部明细字段

## 技术栈

- [akshare](https://github.com/akfamily/akshare) — 开源金融数据接口库
- Python 3.8+
- 零外部服务依赖

## License

MIT
