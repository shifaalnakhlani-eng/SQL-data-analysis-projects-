"""Render data-first portfolio figures from the checked-in analysis results."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

ROOT = Path(__file__).resolve().parent
INK, FAINT, LINE = "#23272B", "#575D63", "#D5D9DC"
plt.rcParams.update({"font.family":"DejaVu Sans", "text.color":INK, "axes.labelcolor":FAINT,
                     "xtick.color":FAINT, "ytick.color":INK, "axes.spines.top":False, "axes.spines.right":False})


def sheet(title, subtitle, footnote):
    fig = plt.figure(figsize=(14, 8), dpi=140, facecolor="white")
    fig.text(.05,.925,title,fontsize=31,weight="semibold")
    fig.text(.052,.888,subtitle,fontsize=11,color=FAINT)
    rule(fig,.861)
    rule(fig,.084)
    fig.text(.052,.044,footnote,fontsize=9,color=FAINT)
    return fig


def rule(fig,y):
    fig.add_artist(plt.Line2D([.052,.95],[y,y],transform=fig.transFigure,color=LINE,lw=.8))


def heading(fig,x,y,title,detail):
    fig.text(x,y,title,fontsize=15,weight="semibold")
    fig.text(x,y-.029,detail,fontsize=9,color=FAINT)


def telco():
    project=ROOT/"01-SQL/customer-churn-analysis"
    d=pd.read_csv(project/"data/processed/telco_churn_clean.csv")
    assert len(d)==d.customerID.nunique()==7043 and d.ChurnFlag.sum()==1869
    by_contract=["Month-to-month","One year","Two year"]
    by_tenure=["0-12 months","13-24 months","25-48 months","49-72 months"]
    grouped=d.groupby(["Contract","TenureGroup"]).ChurnFlag.agg(["mean","sum","size"])
    rate=grouped["mean"].unstack().reindex(index=by_contract,columns=by_tenure)
    counts=grouped["size"].unstack().reindex(index=by_contract,columns=by_tenure)
    payment=d.groupby("PaymentMethod").ChurnFlag.agg(["mean","size"]).sort_values("mean")
    fig=sheet("Where telecom customers churn",
              "Customer retention review  /  IBM Telco sample",
              "Source: IBM Telco Customer Churn sample. Cohort rates are descriptive and use the customers in each group as the denominator.")
    fig.text(.052,.755,f"{d.ChurnFlag.mean():.2%}",fontsize=43,weight="semibold",color="#9D412B")
    fig.text(.25,.770,f"{d.ChurnFlag.sum():,} churned",fontsize=17,weight="semibold")
    fig.text(.25,.739,f"of {len(d):,} customers in the sample",fontsize=10,color=FAINT)
    rule(fig,.704)
    heading(fig,.052,.667,"Contract duration and customer tenure","Churn rate by cohort · n is the number of customers in that cohort")
    ax=fig.add_axes([.15,.235,.47,.336])
    cmap=LinearSegmentedColormap.from_list("risk",["#F5F1EB","#EAB99F","#9D412B"])
    ax.imshow(rate.to_numpy(),cmap=cmap,vmin=0,vmax=.65,aspect="auto")
    ax.set_xticks(range(4),[x.replace(" months"," mo.") for x in by_tenure],fontsize=9)
    ax.set_yticks(range(3),by_contract,fontsize=9)
    ax.xaxis.tick_top()
    ax.tick_params(length=0,pad=8)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.set_xticks(np.arange(-.5,4,1),minor=True)
    ax.set_yticks(np.arange(-.5,3,1),minor=True)
    ax.grid(which="minor",color="white",linewidth=2)
    ax.tick_params(which="minor",length=0)
    for i,row in enumerate(rate.to_numpy()):
        for j,value in enumerate(row):
            color="white" if value>.52 else INK
            ax.text(j,i-.08,f"{value:.1%}",ha="center",va="center",fontsize=14,weight="semibold",color=color)
            ax.text(j,i+.20,f"n={int(counts.iloc[i,j]):,}",ha="center",va="center",fontsize=8,color=color)
    heading(fig,.67,.667,"Payment method","Share of customers who churned")
    pay=fig.add_axes([.68,.24,.255,.32])
    positions=np.arange(len(payment))
    pay.barh(positions,payment["mean"],height=.26,color=["#B8A69C"]*(len(payment)-1)+["#9D412B"])
    for j,(label,row) in enumerate(payment.iterrows()):
        label=label.replace(" (automatic)"," (auto.)")
        pay.text(0,j+.24,label,fontsize=9)
        pay.text(row["mean"]+.012,j,f"{row['mean']:.1%}",va="center",fontsize=9)
    pay.set_yticks([])
    pay.set_ylim(-.45,len(payment)-.25)
    pay.set_xlim(0,.55)
    pay.set_xticks([0,.1,.2,.3,.4,.5],labels=["0%","10%","20%","30%","40%","50%"],fontsize=8)
    pay.spines[["left","bottom"]].set_visible(False)
    pay.grid(axis="x",alpha=.2)
    pay.set_axisbelow(True)
    fig.text(.052,.156,"Where to look first",fontsize=12,weight="semibold")
    fig.text(.052,.122,"Month-to-month customers in their first year are a priority for follow-up. Check cohort sizes before comparing rates.",fontsize=10,color=FAINT)
    fig.savefig(project/"reports/churn-dashboard.png",facecolor="white")
    plt.close(fig)


def zepto():
    project=ROOT/"01-SQL/zepto-analysis"
    result=json.loads((project/"query-results.json").read_text())["summary"]
    d=pd.DataFrame(result).astype({"sale_value":float,"avg_discount":float})
    d["share"]=d.unavailable/d.skus
    assert len(d)==14 and d.skus.sum()==3731 and d.unavailable.sum()==453
    fig=sheet("Zepto inventory review",
              "Catalog snapshot  /  14 categories   ·   3,731 priced SKU rows   ·   453 out of stock",
              "Source: checked-in Zepto catalog. Stock value uses available quantity × listed selling price. There is no transaction history in this extract.")
    heading(fig,.052,.793,"Available stock at listed selling prices",
            f"INR {d.sale_value.sum():,.2f} across the snapshot")
    ranked=d.nlargest(9,"sale_value").sort_values("sale_value")
    ax=fig.add_axes([.22,.21,.39,.48])
    colors=["#82A797"]*(len(ranked)-2)+["#225B48","#225B48"]
    ax.barh(ranked.category,ranked.sale_value/1000,color=colors,height=.58)
    for y,amount in enumerate(ranked.sale_value/1000):
        ax.text(amount+6,y,f"{amount:,.0f}k",va="center",fontsize=9,color=INK)
    ax.set_xlim(0,395)
    ax.set_xlabel("Stock value, INR thousands",fontsize=9)
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.tick_params(axis="both",length=0,pad=6,labelsize=9)
    ax.grid(axis="x",color=LINE,alpha=.65)
    ax.set_axisbelow(True)
    ax.spines[["left","bottom"]].set_visible(False)
    heading(fig,.665,.793,"Highest stock-out shares",
            "Proportion of SKU rows flagged out of stock")
    shortlist=d.nlargest(6,"share")
    for i,row in enumerate(shortlist.itertuples()):
        y=.702-i*.071
        fig.text(.665,y,row.category,fontsize=10)
        fig.text(.95,y,f"{row.share:.1%}",fontsize=10,weight="semibold",color="#225B48",ha="right")
        fig.text(.665,y-.023,f"{row.unavailable:,} of {row.skus:,} SKU rows",fontsize=8,color=FAINT)
        fig.add_artist(plt.Line2D([.665,.95],[y-.035,y-.035],transform=fig.transFigure,color=LINE,lw=.55))
    fig.text(.052,.133,"Cooking Essentials and Munchies tie for first in available stock value.",fontsize=10,color=FAINT)
    fig.savefig(project/"zepto-dashboard.png",facecolor="white")
    plt.close(fig)


if __name__=="__main__":
    telco()
    zepto()
