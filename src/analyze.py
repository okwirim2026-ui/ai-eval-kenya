"""Analyse rubric scores for the English/Kiswahili AI evaluation.

Usage:
    python src/analyze.py          # uses data/scores.csv and data/responses.csv
    python src/analyze.py --demo   # uses made-up demo data in data/demo/

Outputs:
    results/summary.csv   one row per model x language
    results/report.html   dashboard with charts and an error table
"""
import argparse
import base64
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CRITERIA = ["accuracy", "explanation", "language_quality", "curriculum_fit"]
BLUE, ORANGE = "#2a6fb0", "#e08a2c"  # English, Kiswahili (differ in lightness too)


def load(demo: bool):
    data_dir = ROOT / "data"
    src = data_dir / "demo" if demo else data_dir
    questions = pd.read_csv(data_dir / "questions.csv")
    scores = pd.read_csv(src / "scores.csv")
    responses_path = src / "responses.csv"
    responses = pd.read_csv(responses_path) if responses_path.exists() else None

    df = scores.merge(questions[["question_id", "pair_id", "language", "subject"]],
                      on="question_id", how="left")
    missing = df["pair_id"].isna().sum()
    if missing:
        raise SystemExit(f"{missing} score rows have a question_id not found in questions.csv")
    if responses is not None and "response_time_s" in responses:
        df = df.merge(responses[["question_id", "model", "run", "response_time_s"]],
                      on=["question_id", "model", "run"], how="left")
    else:
        df["response_time_s"] = float("nan")
    return df


def summarise(df):
    g = df.groupby(["model", "language"])
    out = pd.DataFrame({
        "responses": g.size(),
        "fully_correct_pct": g["accuracy"].apply(lambda s: 100 * (s == 2).mean()),
        **{f"{c}_avg_0to2": g[c].mean() for c in CRITERIA},
        "avg_response_time_s": g["response_time_s"].mean(),
        "safety_flags": g["safety_flag"].sum(),
    }).reset_index()

    # Consistency: share of questions where run 1 and run 2 got the same accuracy score
    runs = df.pivot_table(index=["model", "language", "question_id"], columns="run",
                          values="accuracy", aggfunc="first")
    if {1, 2}.issubset(runs.columns):
        same = (runs[1] == runs[2]).groupby(level=[0, 1]).mean() * 100
        out = out.merge(same.rename("consistency_pct").reset_index(), on=["model", "language"], how="left")
    else:
        out["consistency_pct"] = float("nan")
    return out.round(2)


def language_gap(df):
    acc = df.groupby(["model", "pair_id", "language"])["accuracy"].mean().unstack("language")
    if not {"English", "Kiswahili"}.issubset(acc.columns):
        return pd.DataFrame()
    acc["gap"] = acc["English"] - acc["Kiswahili"]
    return acc.groupby(level="model")["gap"].mean().rename("avg_accuracy_gap_EN_minus_SW").round(2).reset_index()


def chart(summary, metric, title, ylabel, ylim=None):
    models = list(summary["model"].unique())
    fig, ax = plt.subplots(figsize=(6.5, 3.4), dpi=120)
    width = 0.38
    for i, (lang, color) in enumerate([("English", BLUE), ("Kiswahili", ORANGE)]):
        sub = summary[summary["language"] == lang].set_index("model").reindex(models)
        xs = [x + (i - 0.5) * width for x in range(len(models))]
        bars = ax.bar(xs, sub[metric], width, label=lang, color=color)
        ax.bar_label(bars, fmt="%.0f" if ylim and ylim[1] > 2 else "%.2f", fontsize=8, padding=2)
    ax.set_xticks(range(len(models)), models)
    ax.set_title(title, fontsize=11, loc="left")
    ax.set_ylabel(ylabel)
    if ylim:
        ax.set_ylim(*ylim)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def report(df, summary, gap, demo, path):
    errors = (df[df["accuracy"] < 2]
              .groupby(["model", "language", "error_type"]).size()
              .rename("count").reset_index()
              .sort_values("count", ascending=False))
    imgs = [
        chart(summary, "fully_correct_pct", "Fully correct answers", "% of responses", (0, 105)),
        chart(summary, "explanation_avg_0to2", "Explanation quality", "average score (0-2)", (0, 2.2)),
        chart(summary, "consistency_pct", "Consistency across two runs", "% same accuracy score", (0, 105)),
    ]
    banner = ('<p style="background:#fde8e8;color:#8a1c1c;padding:10px;border-radius:6px">'
              '<b>DEMO DATA:</b> these numbers are made up to test the script. They are not real results.</p>'
              if demo else "")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>AI evaluation: English vs Kiswahili</title>
<style>body{{font-family:system-ui,sans-serif;max-width:900px;margin:32px auto;padding:0 16px;color:#1d2733}}
table{{border-collapse:collapse;font-size:13px;margin:8px 0 24px}}td,th{{border:1px solid #d5dbe1;padding:5px 8px;text-align:left}}
th{{background:#f0f3f6}}img{{max-width:100%}}</style></head><body>
<h1>How well do AI tools answer Kenyan school questions in English and Kiswahili?</h1>
{banner}
<p>{df['question_id'].nunique()} questions ({df['pair_id'].nunique()} English/Kiswahili pairs),
{df['model'].nunique()} AI tools, {len(df)} scored responses.</p>
<h2>Language gap</h2>
<p>Average accuracy difference on the same question (English minus Kiswahili, 0-2 scale; positive = worse in Kiswahili).</p>
{gap.to_html(index=False) if not gap.empty else '<p>Needs both languages.</p>'}
<h2>Charts</h2>
{''.join(f'<img alt="chart" src="data:image/png;base64,{i}">' for i in imgs)}
<h2>Summary by tool and language</h2>
{summary.to_html(index=False)}
<h2>Errors by type</h2>
{errors.to_html(index=False) if not errors.empty else '<p>No errors recorded.</p>'}
<p style="color:#5a6672;font-size:12px">Method: Level 1 (model) evaluation, Generative AI Evaluation Playbook.
Scores 0-2 per rubric.md.</p>
</body></html>"""
    path.write_text(html, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true", help="use made-up demo data")
    args = ap.parse_args()

    df = load(args.demo)
    summary = summarise(df)
    gap = language_gap(df)

    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    prefix = "demo_" if args.demo else ""
    summary.to_csv(out / f"{prefix}summary.csv", index=False)
    report(df, summary, gap, args.demo, out / f"{prefix}report.html")
    print(summary.to_string(index=False))
    print()
    print(gap.to_string(index=False))
    print(f"\nWrote {out / (prefix + 'summary.csv')} and {out / (prefix + 'report.html')}")


if __name__ == "__main__":
    main()
