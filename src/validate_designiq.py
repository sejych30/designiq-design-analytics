"""Audit the original synthetic DesignIQ data, re-create rules in SQL, and render evidence."""
import argparse
from pathlib import Path
import re
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

def analyze(raw_path, final_path):
    raw = pd.read_csv(raw_path)
    final = pd.read_csv(final_path)
    for name, data in [("raw", raw), ("final", final)]:
        if data.design_id.isna().any() or not data.design_id.is_unique:
            raise ValueError(f"{name} design IDs are missing or duplicated")
        if data.isna().any().any():
            raise ValueError(f"{name} data has missing values; review before analysis")
    pd.testing.assert_frame_equal(
        raw.sort_values("design_id").reset_index(drop=True),
        final[raw.columns].sort_values("design_id").reset_index(drop=True),
    )
    for column in [c for c in raw if c.endswith("_score")]:
        if not raw[column].between(0,100).all():
            raise ValueError(f"Out-of-range score: {column}")
    with sqlite3.connect(":memory:") as db:
        raw.to_sql("designs_raw",db,index=False)
        final.to_sql("designs_final",db,index=False)
        db.executescript((ROOT/"sql/06_validated_design_model.sql").read_text())
        parts = re.split(r"^-- name: (\w+)\s*$",(ROOT/"sql/07_validated_business_queries.sql").read_text(),flags=re.M)
        results = {name:pd.read_sql_query(query,db) for name,query in zip(parts[1::2],parts[2::2])}
    validation = results["validation"].iloc[0]
    assert validation.compared_designs == len(raw) == len(final)
    assert not validation.drop("compared_designs").any(), "Original recommendation labels disagree"
    return results

def plot(results, path):
    k=results["kpis"].iloc[0]
    density=results["text_density"]
    pri=results["priority"]
    issues=results["primary_issues"].query("primary_issue != 'No major issue'").head(5).iloc[::-1]
    bg="#F6F3FB"; ink="#262337"; muted="#68627C"; purple="#7154BC"; amber="#CA7634"; lavender="#A99BDB"; light="#E3DDF0"
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":ink,
        "axes.labelcolor":muted,"xtick.color":muted,"ytick.color":muted,
        "axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":light})
    fig=plt.figure(figsize=(13.6,8.4),facecolor=bg)
    fig.text(.055,.937,"DesignIQ | Design quality & recommendations",fontsize=24,weight="bold")
    fig.text(.055,.897,"SYNTHETIC PRODUCT ANALYTICS  /  RULE-BASED DECISION SUPPORT",fontsize=10,color=muted,weight="medium")
    metrics=[("Design records",f"{int(k.designs):,}","One row per design"),
             ("Design health",f"{k.avg_design_health_score:.2f}/100","Mean synthetic score"),
             ("With ≥1 issue",f"{k.flagged_pct:.2f}%",f"{int(k.flagged_designs):,} flagged designs"),
             ("High priority",f"{int(k.high_priority_designs):,}",f"{k.high_priority_pct:.2f}% of all designs")]
    for i,(title,value,note) in enumerate(metrics):
        ax=fig.add_axes([.055+i*.225,.738,.208,.123],facecolor="white")
        ax.set_xticks([]);ax.set_yticks([])
        for sp in ax.spines.values():sp.set_visible(False)
        ax.text(.075,.75,title,transform=ax.transAxes,color=muted,fontsize=11)
        ax.text(.075,.39,value,transform=ax.transAxes,color=purple,fontsize=23,weight="bold")
        ax.text(.075,.13,note,transform=ax.transAxes,color=muted,fontsize=9)
    ax=fig.add_axes([.09,.395,.40,.25],facecolor="white")
    bars=ax.bar(density.text_density,density.avg_performance_score,color=[purple,lavender,amber],width=.55)
    ax.set_ylim(0,100);ax.set_ylabel("Mean synthetic score / 100")
    ax.set_title("Text density and generated performance",loc="left",fontsize=14,weight="bold",pad=12)
    ax.bar_label(bars,labels=[f"{x:.2f}" for x in density.avg_performance_score],padding=4,fontsize=12,weight="bold")
    ax.grid(axis="y",color=light,lw=.7);ax.set_axisbelow(True)
    ax=fig.add_axes([.59,.395,.34,.25],facecolor="white")
    bars=ax.bar(pri.priority_level,pri.designs,color=[amber,purple,lavender],width=.56)
    ax.set_title("Recommendation priority",loc="left",fontsize=14,weight="bold",pad=12)
    ax.set_ylabel("Number of designs")
    ax.set_ylim(0,max(pri.designs)*1.18)
    ax.bar_label(bars,labels=[f"{int(v):,}" for v in pri.designs],padding=4,fontsize=11,weight="bold")
    ax.grid(axis="y",color=light,lw=.7);ax.set_axisbelow(True)
    ax=fig.add_axes([.24,.092,.68,.196],facecolor="white")
    bars=ax.barh(issues.primary_issue,issues.designs,color=purple,height=.58)
    ax.set_title("Top five primary issues",loc="left",fontsize=14,weight="bold",pad=10)
    ax.set_xlabel("Designs assigned this primary issue (one per design)")
    ax.set_xlim(0,max(issues.designs)*1.18)
    ax.bar_label(bars,labels=[str(int(v)) for v in issues.designs],padding=5,fontsize=10)
    ax.grid(axis="x",color=light,lw=.7);ax.set_axisbelow(True)
    fig.text(.055,.025,"Source: seeded DesignIQ synthetic dataset. Scores and engagement relationships were designed into the generator; these are not observed product outcomes.",fontsize=9,color=muted)
    fig.savefig(path,dpi=140,facecolor=bg)
    plt.close(fig)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw",type=Path,default=ROOT/"data/raw/designiq_design_performance_raw.csv")
    p.add_argument("--final",type=Path,default=ROOT/"data/processed/designiq_final_dataset.csv")
    args=p.parse_args()
    results=analyze(args.raw,args.final)
    out=ROOT/"outputs";out.mkdir(exist_ok=True)
    for name,frame in results.items():
        frame.to_csv(out/f"{name}.csv",index=False)
    (ROOT/"visuals").mkdir(exist_ok=True)
    plot(results,ROOT/"visuals/designiq_validated_summary.png")
    print(results["kpis"].to_string(index=False))
    print("Raw vs final source fields, rule flags, primary issues, priorities and risk: PASS")
if __name__=="__main__":
    main()
