
from pathlib import Path

import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


# ============================================================
# PATHS
# ============================================================

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "output"
REPORTS = ROOT / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

REPORT_PATH = REPORTS / "Quant_Portfolio_Lab_Final_Report.docx"


# ============================================================
# DATA HELPERS
# ============================================================

def read_csv(filename):
    path = OUTPUT / filename

    if not path.exists():
        raise FileNotFoundError(
            f"Required input file is missing:\n{path}"
        )

    return pd.read_csv(path)


def format_value(value):
    if pd.isna(value):
        return "-"

    if isinstance(value, (int, float)):
        return f"{value:.4f}"

    return str(value)


def format_percent(value):
    return f"{float(value) * 100:.2f}%"


def add_dataframe_table(doc, dataframe, max_rows=30, max_columns=8):
    """
    Adds a DataFrame to the report without assuming
    specific column names or positions.
    """

    df = dataframe.copy()

    if df.empty:
        doc.add_paragraph("No data available.")
        return

    df = df.iloc[:max_rows, :max_columns]

    table = doc.add_table(rows=1, cols=len(df.columns))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for index, column in enumerate(df.columns):
        cell = table.rows[0].cells[index]
        cell.text = str(column)
        shade_cell(cell, "D9EAF7")
        format_cell(cell, bold=True)

    for _, row in df.iterrows():
        cells = table.add_row().cells

        for index, value in enumerate(row):
            cells[index].text = format_value(value)
            format_cell(cells[index])

    doc.add_paragraph()


# ============================================================
# DOCUMENT FORMATTING
# ============================================================

def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()

    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)

    tc_pr.append(shading)


def format_cell(cell, bold=False):
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.name = "Arial"
            run.font.size = Pt(8)
            run.bold = bold


def add_heading(doc, text, level=1):
    heading = doc.add_heading(text, level=level)

    heading.paragraph_format.space_before = Pt(8)
    heading.paragraph_format.space_after = Pt(4)

    return heading


def add_body(doc, text):
    paragraph = doc.add_paragraph(text)
    paragraph.paragraph_format.space_after = Pt(5)

    return paragraph


def add_bullet(doc, text):
    doc.add_paragraph(text, style="List Bullet")


def add_figure(doc, filename, caption, width=6.0):
    path = OUTPUT / filename

    if not path.exists():
        add_body(doc, f"[Figure not found: {filename}]")
        return

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    paragraph.add_run().add_picture(
        str(path),
        width=Inches(width)
    )

    caption_paragraph = doc.add_paragraph(caption)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for run in caption_paragraph.runs:
        run.italic = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(90, 90, 90)


def add_page_number(section):
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = footer.add_run("Quant Portfolio Lab | Page ")
    run.font.name = "Arial"
    run.font.size = Pt(8)

    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")

    footer._p.append(field)


def add_metric_table(doc, dataframe, columns, headers, row_label_column):
    rows = []

    for _, row in dataframe.iterrows():
        values = [str(row[row_label_column])]

        for column in columns:
            value = row[column]

            if column in [
                "CAGR",
                "Annualized Volatility",
                "Annualised Volatility",
                "Maximum Drawdown",
            ]:
                values.append(format_percent(value))
            elif column == "Sharpe Ratio":
                values.append(f"{float(value):.3f}")
            else:
                values.append(format_value(value))

        rows.append(values)

    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header
        shade_cell(table.rows[0].cells[i], "D9EAF7")
        format_cell(table.rows[0].cells[i], bold=True)

    for row in rows:
        cells = table.add_row().cells

        for i, value in enumerate(row):
            cells[i].text = value
            format_cell(cells[i])

    doc.add_paragraph()


# ============================================================
# REPORT GENERATION
# ============================================================

def main():

    print("Loading project outputs...")

    strategies = read_csv("backtest_strategy_comparison.csv")
    walk_forward = read_csv("walk_forward_metrics.csv")
    costs = read_csv("backtest_cost_scenarios.csv")
    sensitivity = read_csv("sensitivity_conclusions.csv")
    risk = read_csv("equal_weight_risk_contributions.csv")
    monte_carlo = read_csv("monte_carlo_convergence.csv")
    hedged = read_csv("hedged_strategy_comparison.csv")
    covariance = read_csv("covariance_stability_summary.csv")
    universe = read_csv("summary_table.csv")
    bootstrap = read_csv("bootstrap_sharpe_diffs.csv")

    bootstrap_values = bootstrap.iloc[:, 0].dropna()

    print("Creating report...")

    doc = Document()

    # Page layout
    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    add_page_number(section)

    # Global font
    styles = doc.styles

    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(9)

    for style_name in ["Heading 1", "Heading 2"]:
        styles[style_name].font.name = "Arial"
        styles[style_name].font.color.rgb = RGBColor(31, 78, 121)

    # --------------------------------------------------------
    # 1. TITLE AND EXECUTIVE SUMMARY
    # --------------------------------------------------------

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    title_run = title.add_run("QUANT PORTFOLIO LAB")
    title_run.bold = True
    title_run.font.name = "Arial"
    title_run.font.size = Pt(25)
    title_run.font.color.rgb = RGBColor(31, 78, 121)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle_run = subtitle.add_run(
        "Quantitative Portfolio Construction, "
        "Backtesting and Risk Analysis"
    )
    subtitle_run.italic = True
    subtitle_run.font.size = Pt(13)

    doc.add_paragraph()

    project_label = doc.add_paragraph()
    project_label.alignment = WD_ALIGN_PARAGRAPH.CENTER
    project_label.add_run("Final Project Report\n").bold = True
    project_label.add_run(
        "Indian Exchange-Traded Fund Universe | 2015–2024"
    )

    add_heading(doc, "1. Executive Summary")

    add_body(
        doc,
        "Quant Portfolio Lab is an educational quantitative-finance "
        "toolkit developed to study portfolio construction, historical "
        "backtesting, risk measurement, robustness testing and "
        "option-based hedging using a selected universe of Indian "
        "exchange-traded funds (ETFs)."
    )

    add_body(
        doc,
        "The project compares three portfolio strategies: Equal Weight, "
        "Minimum Variance and Maximum Sharpe. It also examines "
        "transaction costs, parameter sensitivity, walk-forward "
        "out-of-sample performance, covariance conditioning, Monte "
        "Carlo option pricing and a theoretical protective-put overlay."
    )

    add_body(
        doc,
        "The results demonstrate that no single strategy dominates "
        "every performance measure. Maximum Sharpe achieved the "
        "strongest in-sample return, Minimum Variance produced the "
        "lowest volatility and drawdown, and Equal Weight recorded "
        "a slightly higher holdout Sharpe ratio than Maximum Sharpe."
    )

    add_heading(doc, "Project scope", 2)

    add_bullet(doc, "Eight Indian ETFs covering equity, sector, gold and liquid exposure.")
    add_bullet(doc, "Historical portfolio construction and backtesting.")
    add_bullet(doc, "Risk, drawdown, turnover and transaction-cost analysis.")
    add_bullet(doc, "Walk-forward validation, bootstrap comparison and sensitivity testing.")
    add_bullet(doc, "Black–Scholes, Monte Carlo pricing and protective-put analysis.")

    doc.add_page_break()

    # --------------------------------------------------------
    # 2. DATA AND METHODOLOGY
    # --------------------------------------------------------

    add_heading(doc, "2. Data and Methodology")

    add_body(
        doc,
        "The project uses a frozen historical ETF price dataset stored "
        "at data/raw/indian_etf_prices_after_split_fix.csv. The selected "
        "universe contains NIFTYBEES, JUNIORBEES, BANKBEES, PSUBNKBEES, "
        "CPSEETF, GOLDBEES, LIQUIDBEES and CONSUMBEES."
    )

    add_body(
        doc,
        "The main full-sample strategy comparison contains 2,089 "
        "observations over the 2015–2024 study period."
    )

    add_heading(doc, "ETF universe: annualised historical statistics", 2)

    universe_display = universe.copy()

    if "Unnamed: 0" in universe_display.columns:
        universe_display = universe_display.rename(
            columns={"Unnamed: 0": "ETF"}
        )

    if "annual_mean" in universe_display.columns:
        universe_display["annual_mean"] = universe_display[
            "annual_mean"
        ].apply(format_percent)

    if "annual_vol" in universe_display.columns:
        universe_display["annual_vol"] = universe_display[
            "annual_vol"
        ].apply(format_percent)

    add_dataframe_table(doc, universe_display)

    add_heading(doc, "Portfolio strategies", 2)

    add_bullet(
        doc,
        "Equal Weight: distributes capital equally across the selected ETFs."
    )

    add_bullet(
        doc,
        "Minimum Variance: selects portfolio weights to minimise "
        "estimated portfolio variance under the configured constraints."
    )

    add_bullet(
        doc,
        "Maximum Sharpe: seeks the portfolio with the highest "
        "estimated risk-adjusted return under the configured constraints."
    )

    add_heading(doc, "Backtesting configuration", 2)

    add_body(
        doc,
        "The configuration uses a 252-trading-day lookback, "
        "21-trading-day rebalancing interval, 50% maximum asset weight "
        "and a base transaction cost of 10 basis points."
    )

    add_body(
        doc,
        "The annual risk-free rate is fixed at 8.31%, using the "
        "91-day Government of India Treasury Bill cut-off yield from "
        "the auction dated 31 December 2014. This is a fixed "
        "starting-date proxy, not a time-varying daily risk-free series."
    )

    add_heading(doc, "Walk-forward validation design", 2)

    add_body(
        doc,
        "The walk-forward validation uses a 31 December 2021 split date, "
        "504 training days and 126-day test blocks. Five complete test "
        "blocks were evaluated from 3 January 2022 to 20 August 2024, "
        "using 630 test observations. The final 88 observations in the "
        "dataset were not included in those five complete test blocks."
    )

    doc.add_page_break()

    # --------------------------------------------------------
    # 3. FULL-SAMPLE BACKTEST
    # --------------------------------------------------------

    add_heading(doc, "3. Full-Sample Backtest Results")

    add_metric_table(
        doc,
        strategies,
        [
            "CAGR",
            "Annualized Volatility",
            "Sharpe Ratio",
            "Maximum Drawdown",
            "Total Turnover",
        ],
        [
            "Strategy",
            "CAGR",
            "Volatility",
            "Sharpe",
            "Max Drawdown",
            "Turnover",
        ],
        "Strategy",
    )

    add_body(
        doc,
        "Maximum Sharpe achieved the highest full-sample CAGR at "
        "16.26% and the highest Sharpe ratio at 0.618. However, its "
        "total turnover of 50.70 was substantially higher than the "
        "other strategies, indicating a much greater level of "
        "portfolio trading in this backtest."
    )

    add_body(
        doc,
        "Minimum Variance had the lowest annualised volatility at "
        "4.75% and the shallowest maximum drawdown at approximately "
        "-9.99%. Its CAGR was lower at 9.14%. Equal Weight delivered "
        "a 14.91% CAGR, with 12.68% annualised volatility and a "
        "maximum drawdown of approximately -29.02%."
    )

    add_figure(
        doc,
        "growth.png",
        "Figure 1. Portfolio growth comparison. The chart compares "
        "the historical growth paths of the portfolio strategies."
    )

    add_figure(
        doc,
        "efficient_frontier.png",
        "Figure 2. Efficient frontier generated from the selected ETF universe."
    )

    add_body(
        doc,
        "The maximum-Sharpe frontier portfolio allocated approximately "
        "50.0% to JUNIORBEES, 39.9% to GOLDBEES, 6.8% to CONSUMBEES "
        "and 3.3% to NIFTYBEES. The remaining ETFs received zero weight "
        "in that solution. The 50% allocation reflects the configured "
        "maximum-weight constraint."
    )

    doc.add_page_break()

    # --------------------------------------------------------
    # 4. RISK AND OUT-OF-SAMPLE RESULTS
    # --------------------------------------------------------

    add_heading(doc, "4. Risk Analysis and Out-of-Sample Validation")

    add_heading(doc, "Risk contribution", 2)

    add_body(
        doc,
        "Equal allocation does not imply equal contribution to "
        "portfolio risk. In the equal-weight portfolio, PSUBNKBEES "
        "contributed approximately 24.07% of total risk, the largest "
        "share. CONSUMBEES contributed 17.39%, BANKBEES 16.82% and "
        "CPSEETF 15.38%. GOLDBEES and LIQUIDBEES contributed less "
        "than 0.5% each."
    )

    add_figure(
        doc,
        "risk_contributions.png",
        "Figure 3. Equal-weight portfolio risk contributions. "
        "Risk shares differ from the equal 12.5% capital allocations."
    )

    add_heading(doc, "Walk-forward holdout results", 2)

    add_metric_table(
        doc,
        walk_forward,
        [
            "CAGR",
            "Annualized Volatility",
            "Sharpe Ratio",
            "Maximum Drawdown",
            "Total Turnover",
        ],
        [
            "Strategy",
            "CAGR",
            "Volatility",
            "Sharpe",
            "Max Drawdown",
            "Turnover",
        ],
        "Unnamed: 0",
    )

    add_body(
        doc,
        "In the walk-forward holdout, Maximum Sharpe recorded the "
        "highest CAGR at 35.58%, but also the highest volatility at "
        "16.10%. Equal Weight recorded a 27.75% CAGR and a Sharpe "
        "ratio of 1.502, slightly above Maximum Sharpe's 1.477. "
        "Minimum Variance had the lowest volatility and shallowest "
        "drawdown in this holdout."
    )

    add_figure(
        doc,
        "walk_forward_growth.png",
        "Figure 4. Walk-forward portfolio growth over the evaluated holdout blocks."
    )

    add_figure(
        doc,
        "niftybees_drawdown.png",
        "Figure 5. Historical drawdown of NIFTYBEES, used as the reference ETF."
    )

    add_body(
        doc,
        "The NIFTYBEES reference series recorded a maximum drawdown "
        "of approximately -36.34% over the analysed period."
    )

    doc.add_page_break()

    # --------------------------------------------------------
    # 5. ROBUSTNESS AND SENSITIVITY
    # --------------------------------------------------------

    add_heading(doc, "5. Robustness and Sensitivity Analysis")

    add_heading(doc, "Transaction-cost and rebalance scenarios", 2)

    add_dataframe_table(doc, costs)

    add_body(
        doc,
        "For the 21-day base rebalance schedule, increasing transaction "
        "costs from 0 to 10 and 50 basis points reduced the final "
        "portfolio value from approximately 3.1787 to 3.1656 and "
        "3.1136, respectively. A 5-day rebalance schedule increased "
        "turnover relative to the base schedule, while a 63-day "
        "schedule reduced turnover."
    )

    add_heading(doc, "Parameter sensitivity", 2)

    add_body(
        doc,
        "The sensitivity experiment evaluates combinations of "
        "lookback periods, transaction costs and maximum-weight caps. "
        "Maximum Sharpe outperformed Equal Weight in 24 of 27 tested "
        "configurations, but not in every configuration. Minimum "
        "Variance produced a shallower drawdown than Equal Weight "
        "in all 27 configurations."
    )

    add_figure(
        doc,
        "sensitivity_analysis.png",
        "Figure 6. Sharpe-ratio sensitivity across lookback periods, "
        "weight caps and transaction-cost assumptions."
    )

    add_heading(doc, "Covariance stability", 2)

    add_body(
        doc,
        "The covariance-stability analysis compared sample covariance "
        "matrices with shrinkage estimates. Shrinkage reduced the "
        "reported condition number in each of the nine yearly windows "
        "examined. This indicates improved numerical conditioning in "
        "those estimates; it does not, by itself, establish better "
        "forecasts or future returns."
    )

    add_dataframe_table(doc, covariance, max_rows=12)

    doc.add_page_break()

    # --------------------------------------------------------
    # 6. OPTIONS AND HEDGING
    # --------------------------------------------------------

    add_heading(doc, "6. Option Pricing and Protective-Put Analysis")

    add_heading(doc, "Monte Carlo pricing", 2)

    add_body(
        doc,
        "The project implements Black–Scholes pricing and Monte Carlo "
        "simulation for a European option. The Black–Scholes reference "
        "price for the configured example is approximately 12.2832. "
        "As the number of Monte Carlo paths increases, the simulated "
        "estimate approaches the analytical reference value."
    )

    add_dataframe_table(doc, monte_carlo)

    add_figure(
        doc,
        "monte_carlo_convergence.png",
        "Figure 7. Monte Carlo option-price convergence as simulation paths increase."
    )

    add_heading(doc, "Protective-put comparison", 2)

    add_body(
        doc,
        "A theoretical protective-put overlay was compared with the "
        "unhedged portfolio strategies. For Equal Weight, the simulated "
        "put overlay reduced volatility and maximum drawdown while "
        "increasing the reported CAGR and Sharpe ratio. For Minimum "
        "Variance, volatility and drawdown improved slightly, while "
        "CAGR and Sharpe were slightly lower. For Maximum Sharpe, "
        "volatility and drawdown improved, while CAGR was lower and "
        "Sharpe was higher."
    )

    add_dataframe_table(doc, hedged)

    add_figure(
        doc,
        "hedged_strategy_growth.png",
        "Figure 8. Growth comparison of unhedged and protective-put strategy variants."
    )

    add_figure(
        doc,
        "hedged_strategy_drawdowns.png",
        "Figure 9. Drawdown comparison of unhedged and protective-put strategy variants."
    )

    add_body(
        doc,
        "The hedge is a theoretical portfolio-NAV proxy. It does not "
        "model actual exchange-traded option contract sizing, "
        "option-market liquidity, bid-ask spreads, taxes or all "
        "transaction costs. The results should not be interpreted "
        "as evidence of executable real-world hedge returns."
    )

    doc.add_page_break()

    # --------------------------------------------------------
    # 7. BOOTSTRAP, LIMITATIONS AND CONCLUSION
    # --------------------------------------------------------

    add_heading(
        doc,
        "7. Statistical Comparison, Limitations and Conclusion"
    )

    add_heading(doc, "Bootstrap Sharpe comparison", 2)

    if not bootstrap_values.empty:
        lower = bootstrap_values.quantile(0.05)
        median = bootstrap_values.quantile(0.50)
        upper = bootstrap_values.quantile(0.95)
        mean = bootstrap_values.mean()

        add_body(
            doc,
            f"The bootstrap analysis used {len(bootstrap_values)} "
            f"resamples. The mean resampled Sharpe difference was "
            f"{mean:.3f}, the median was {median:.3f}, and the "
            f"90% interval was [{lower:.3f}, {upper:.3f}]. "
            "The interval includes zero. Therefore, this analysis "
            "does not establish a statistically significant "
            "difference in Sharpe performance under the test."
        )

    add_body(
        doc,
        "The bootstrap comparison uses its own out-of-sample return "
        "sample and should not be treated as identical to the five-block "
        "walk-forward evaluation. The two analyses answer related "
        "but distinct questions."
    )

    add_heading(doc, "Limitations", 2)

    limitations = [
        "Historical performance does not guarantee future performance.",
        "The risk-free rate is a fixed 8.31% starting-date proxy rather "
        "than a time-varying daily series.",
        "Results depend on the selected ETF universe, historical data "
        "and configured assumptions.",
        "Optimisation results can be sensitive to estimated returns "
        "and covariance matrices.",
        "The high turnover of the Maximum Sharpe strategy may make "
        "its historical performance more sensitive to implementation costs.",
        "The protective-put model is theoretical and does not reproduce "
        "all real option-market execution conditions.",
        "The walk-forward evaluation uses five complete 126-day test "
        "blocks; the remaining 88 observations are not included in those blocks.",
        "Reproducibility on the same machine and frozen inputs does not "
        "independently validate the underlying data or model assumptions."
    ]

    for limitation in limitations:
        add_bullet(doc, limitation)

    add_heading(doc, "Conclusion", 2)

    add_body(
        doc,
        "Quant Portfolio Lab demonstrates an end-to-end quantitative "
        "portfolio research workflow: data preparation, portfolio "
        "optimisation, backtesting, risk analysis, robustness checks, "
        "out-of-sample evaluation and option-based risk overlays. "
        "The results highlight the trade-off between return, volatility, "
        "drawdown and turnover. Maximum Sharpe performed strongly "
        "in-sample, Equal Weight had a slightly higher holdout Sharpe "
        "ratio, and Minimum Variance consistently emphasised lower risk. "
        "No strategy should be described as universally superior on "
        "the basis of these historical experiments."
    )

    add_body(
        doc,
        "This project is intended for educational and research purposes. "
        "It is not investment advice or a recommendation to buy or sell "
        "any financial instrument."
    )

    # --------------------------------------------------------
    # SAVE REPORT
    # --------------------------------------------------------

    doc.save(REPORT_PATH)

    print()
    print("==============================================")
    print("REPORT CREATED SUCCESSFULLY")
    print("==============================================")
    print(REPORT_PATH)
    print()
    print("Open the DOCX file in Microsoft Word to review it.")


if __name__ == "__main__":
    main()
