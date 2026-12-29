#!/usr/bin/env python3
"""
Prospect–Regret q-Rung Orthopair Fuzzy Z-Number MCDM
Reproducible illustrative experiment for green supplier selection in Indian MSMEs.

IMPORTANT: The included supplier evaluation matrix is simulated, not observed.
Replace input/supplier_evaluations.csv with verified expert panel data for empirical work.
"""
from pathlib import Path
import argparse, json, time, warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
INP = ROOT / "input"
OUT = ROOT / "outputs"
FIG = OUT / "figures"
TAB = OUT / "tables"
for p in [OUT, FIG, TAB]: p.mkdir(parents=True, exist_ok=True)

Q = 3
ALPHA = 0.88       # Prospect-theory gain curvature
BETA = 0.88        # Prospect-theory loss curvature
LAMBDA = 2.25      # Loss aversion
THETA = 0.60       # Regret sensitivity
REFERENCE = 0.65   # Reference aspiration level on normalized scale
SEED = 20261228

def validate_qrofn(mu, nu, q=Q, tol=1e-9):
    """Check q-rung orthopair admissibility: mu^q + nu^q <= 1."""
    if not (0 <= mu <= 1 and 0 <= nu <= 1):
        return False
    return mu**q + nu**q <= 1 + tol

def qrofn_score(mu, nu, q=Q):
    """Score function for q-rung orthopair fuzzy number."""
    return mu**q - nu**q

def qrofn_accuracy(mu, nu, q=Q):
    """Accuracy function."""
    return mu**q + nu**q

def z_adjusted_score(mu, nu, reliability, q=Q):
    """
    Z-number reliability adjustment.
    Reliability is the second component of the Z-number and attenuates
    the evidence score toward a neutral value (0) when confidence is low.
    """
    return np.clip(reliability, 0, 1) * qrofn_score(mu, nu, q)

def prospect_value(x, reference=REFERENCE, alpha=ALPHA, beta=BETA,
                   loss_aversion=LAMBDA):
    """Piecewise cumulative prospect value for deviations from reference."""
    d = np.asarray(x, dtype=float) - reference
    out = np.empty_like(d, dtype=float)
    gains = d >= 0
    out[gains] = np.power(d[gains], alpha)
    out[~gains] = -loss_aversion * np.power(-d[~gains], beta)
    return out

def regret_rejoice(x, theta=THETA):
    """
    Pairwise regret/rejoicing: r_ij = logit-scaled advantage over competitor j.
    Positive values indicate regret avoided/rejoicing; negative values indicate regret.
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    r = np.zeros(n)
    for i in range(n):
        pair = x[i] - x
        r[i] = np.mean(np.tanh(theta * pair))
    return r

def load_inputs():
    criteria = pd.read_csv(INP / "criteria.csv")
    ev = pd.read_csv(INP / "supplier_evaluations.csv")
    weights = pd.read_csv(INP / "criterion_weights.csv")
    suppliers = ev["supplier"].drop_duplicates().tolist()
    crit_ids = criteria["criterion_id"].tolist()
    pivot = lambda col: ev.pivot(index="supplier", columns="criterion_id", values=col).loc[suppliers, crit_ids].to_numpy(float)
    mu, nu, rel = pivot("membership_mu"), pivot("nonmembership_nu"), pivot("z_reliability")
    raw = pivot("normalized_score")
    w = weights.set_index("criterion_id").loc[crit_ids, "weight"].to_numpy(float)
    w = w / w.sum()
    if not np.all(mu**Q + nu**Q <= 1 + 1e-8):
        raise ValueError("Input violates q-rung orthopair condition mu^q + nu^q <= 1.")
    if not np.isclose(w.sum(), 1):
        raise ValueError("Weights must sum to one.")
    return criteria, suppliers, crit_ids, mu, nu, rel, raw, w

def calculate():
    global ALPHA, BETA, LAMBDA, THETA, REFERENCE
    start = time.perf_counter()
    criteria, suppliers, crit_ids, mu, nu, rel, raw, w = load_inputs()
    # q-ROFZN reliability-adjusted evidence in [-1,1].
    zscore = np.column_stack([
        z_adjusted_score(mu[:,j], nu[:,j], rel[:,j]) for j in range(len(crit_ids))
    ])
    # Map signed evidence to [0,1] while preserving the underlying normalized score.
    evidence = np.clip(0.5 + 0.5*zscore, 0, 1)
    # Use raw normalized criterion performance and reliability-adjusted fuzzy evidence.
    # Their convex combination prevents a single encoding component dominating.
    performance = 0.5*raw + 0.5*evidence
    # Reference-dependent criterion utility, then weighted aggregation.
    pt_cell = prospect_value(performance)
    pt_utility = pt_cell @ w
    # Pairwise regret across alternatives for each criterion, weighted thereafter.
    regret_cell = np.column_stack([
        regret_rejoice(performance[:,j]) for j in range(performance.shape[1])
    ])
    regret_utility = regret_cell @ w
    # Hybrid score: PT utility plus regret/rejoicing adjustment.
    hybrid = pt_utility + THETA*regret_utility
    # Benchmark models: crisp weighted sum, prospect-only, regret-only.
    wsm = raw @ w
    pt_only = pt_utility
    regret_only = regret_utility
    # A conventional fuzzy evidence score benchmark.
    fuzzy_wsm = evidence @ w
    result = pd.DataFrame({
        "supplier": suppliers, "weighted_sum": wsm, "fuzzy_weighted_sum": fuzzy_wsm,
        "prospect_only": pt_only, "regret_only": regret_only, "hybrid_score": hybrid,
        "prospect_component": pt_utility, "regret_component": regret_utility
    })
    for col in ["weighted_sum","fuzzy_weighted_sum","prospect_only","regret_only","hybrid_score"]:
        result[col+"_rank"] = result[col].rank(ascending=False, method="min").astype(int)
    result = result.sort_values("hybrid_score", ascending=False).reset_index(drop=True)
    result.to_csv(TAB/"Table_1_supplier_rankings.csv", index=False)

    # Table 2: criterion weights and descriptors.
    criteria.merge(pd.DataFrame({"criterion_id":crit_ids,"weight":w}),on="criterion_id").to_csv(
        TAB/"Table_2_criterion_weights.csv",index=False)
    # Table 3: aggregated q-ROFZN descriptors.
    rows=[]
    for j,c in enumerate(crit_ids):
        rows.append([c,criteria.loc[j,"criterion"],w[j],mu[:,j].mean(),nu[:,j].mean(),
                     rel[:,j].mean(),(mu[:,j]**Q+nu[:,j]**Q).mean()])
    pd.DataFrame(rows,columns=["criterion_id","criterion","weight","mean_mu","mean_nu",
        "mean_reliability","mean_q_admissibility_sum"]).to_csv(TAB/"Table_3_fuzzy_summary.csv",index=False)
    # Table 4: model comparison and rank agreement.
    rankcols=["weighted_sum_rank","fuzzy_weighted_sum_rank","prospect_only_rank","regret_only_rank","hybrid_score_rank"]
    rankcorr=result[rankcols].corr(method="spearman")
    rankcorr.to_csv(TAB/"Table_4_rank_correlation.csv")
    # Table 5: parameter sensitivity.
    sens=[]
    original=(ALPHA,BETA,LAMBDA,THETA,REFERENCE)
    for lam in [1.0,1.5,2.0,2.25,2.5,3.0,3.5]:
        LAMBDA=lam
        ptu=prospect_value(performance).dot(w)
        ru=regret_cell.dot(w)
        sc=ptu+THETA*ru
        order=np.argsort(-sc)
        sens.append([lam,suppliers[order[0]],int(order[0]+1),float(sc[order[0]])])
    ALPHA,BETA,LAMBDA,THETA,REFERENCE=original
    pd.DataFrame(sens,columns=["loss_aversion_lambda","top_supplier","top_supplier_index","top_score"]).to_csv(
        TAB/"Table_5_loss_aversion_sensitivity.csv",index=False)
    # Table 6: q parameter sensitivity.
    qs=[]
    for q in [2,3,4,5]:
        zs=rel*(mu**q-nu**q)
        evd=np.clip(.5+.5*zs,0,1)
        perf=.5*raw+.5*evd
        pt=prospect_value(perf).dot(w)
        rg=np.column_stack([regret_rejoice(perf[:,j]) for j in range(perf.shape[1])]).dot(w)
        sc=pt+THETA*rg
        ix=int(np.argmax(sc))
        qs.append([q,suppliers[ix],float(sc[ix]),float(pd.Series(sc).rank(ascending=False,method="min").iloc[ix])])
    pd.DataFrame(qs,columns=["q","top_supplier","top_score","top_rank"]).to_csv(TAB/"Table_6_q_sensitivity.csv",index=False)

    # FIGURE 1: model architecture.
    fig,ax=plt.subplots(figsize=(10,6)); ax.axis("off")
    boxes=[("Input data & criteria",.5,.90),("q-ROF fuzzy membership /\nnon-membership",.5,.73),
           ("Z-number reliability\nadjustment",.5,.56),("Prospect value\n(gains/losses)",.25,.34),
           ("Pairwise regret /\nrejoicing",.75,.34),("Integrated utility &\nranking",.5,.10)]
    for label,x,y in boxes:
        ax.text(x,y,label,ha="center",va="center",bbox=dict(boxstyle="round,pad=.6",fc="#edf2f7",ec="#34495e"),fontsize=10)
    arrows=[((.5,.85),(.5,.79)),((.5,.68),(.5,.62)),((.5,.50),(.25,.41)),((.5,.50),(.75,.41)),((.25,.27),(.46,.15)),((.75,.27),(.54,.15))]
    for a,b in arrows: ax.annotate("",xy=b,xytext=a,arrowprops=dict(arrowstyle="->",lw=1.5))
    ax.set_title("Figure 1. Proposed q-ROFZN Prospect–Regret MCDM architecture",fontweight="bold")
    fig.tight_layout(); fig.savefig(FIG/"Figure_1_framework.png",dpi=300); plt.close(fig)

    # FIGURE 2: criteria weights.
    fig,ax=plt.subplots(figsize=(9,5))
    ax.barh(criteria["criterion"],w); ax.invert_yaxis(); ax.set_xlabel("Normalized weight")
    ax.set_title("Figure 2. Criterion-weight profile"); fig.tight_layout()
    fig.savefig(FIG/"Figure_2_criteria_weights.png",dpi=300); plt.close(fig)

    # FIGURE 3: ranking scores.
    fig,ax=plt.subplots(figsize=(10,5))
    plot=result.sort_values("hybrid_score")
    ax.barh(plot["supplier"],plot["hybrid_score"]); ax.set_xlabel("Hybrid utility score")
    ax.set_title("Figure 3. Prospect–regret hybrid supplier ranking")
    fig.tight_layout(); fig.savefig(FIG/"Figure_3_hybrid_ranking.png",dpi=300); plt.close(fig)

    # FIGURE 4: multi-model rank comparison.
    rank_matrix=result.set_index("supplier")[rankcols]
    fig,ax=plt.subplots(figsize=(10,6))
    im=ax.imshow(rank_matrix.to_numpy(),aspect="auto",cmap="viridis_r")
    ax.set_yticks(range(len(rank_matrix))); ax.set_yticklabels(rank_matrix.index)
    ax.set_xticks(range(len(rankcols))); ax.set_xticklabels(["WSM","Fuzzy WSM","Prospect","Regret","Hybrid"],rotation=25,ha="right")
    ax.set_title("Figure 4. Supplier rank comparison across benchmark models")
    fig.colorbar(im,ax=ax,label="Rank (1 = best)"); fig.tight_layout()
    fig.savefig(FIG/"Figure_4_rank_heatmap.png",dpi=300); plt.close(fig)

    # FIGURE 5: sensitivity to loss aversion.
    sensdf=pd.read_csv(TAB/"Table_5_loss_aversion_sensitivity.csv")
    fig,ax=plt.subplots(figsize=(8,5))
    ax.plot(sensdf["loss_aversion_lambda"],sensdf["top_score"],marker="o")
    ax.set_xlabel("Loss-aversion coefficient (lambda)"); ax.set_ylabel("Best hybrid score")
    ax.set_title("Figure 5. Sensitivity to prospect-theory loss aversion")
    fig.tight_layout(); fig.savefig(FIG/"Figure_5_loss_aversion_sensitivity.png",dpi=300); plt.close(fig)

    # FIGURE 6: component map.
    fig,ax=plt.subplots(figsize=(8,6))
    sc=ax.scatter(result["prospect_component"],result["regret_component"],s=90)
    for _,r in result.iterrows(): ax.annotate(r["supplier"],(r["prospect_component"],r["regret_component"]),xytext=(4,4),textcoords="offset points",fontsize=8)
    ax.set_xlabel("Prospect utility"); ax.set_ylabel("Regret/rejoicing utility")
    ax.set_title("Figure 6. Prospect and regret component distribution")
    fig.tight_layout(); fig.savefig(FIG/"Figure_6_component_scatter.png",dpi=300); plt.close(fig)

    # Extra machine-readable summary.
    elapsed=time.perf_counter()-start
    summary={"n_suppliers":len(suppliers),"n_criteria":len(crit_ids),"q":Q,
             "best_supplier":result.iloc[0]["supplier"],"runtime_seconds":elapsed,
             "warning":"Illustrative synthetic scenario; not empirical Indian MSME field evidence."}
    (OUT/"run_summary.json").write_text(json.dumps(summary,indent=2))
    print(result[["supplier","hybrid_score","hybrid_score_rank"]].to_string(index=False))
    print("\\nRun summary:",json.dumps(summary,indent=2))

if __name__ == "__main__":
    calculate()
