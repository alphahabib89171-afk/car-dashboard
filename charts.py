"""The ten required charts."""
import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure
import seaborn as sns

BLUE = "#1d4e89"
COLORS = ["#14213d", "#1d4e89", "#3a7ca5", "#81c3d7", "#d1495b", "#edae49"]


def nice(s):
    return s.replace("_", " ").title()


def canvas(title, x="", y=""):
    fig = Figure(figsize=(7, 4.3), layout="constrained")
    ax = fig.subplots()
    ax.set(title=title, xlabel=x, ylabel=y)
    return fig, ax


def top(df, c, n=8):
    return df[df[c].isin(df[c].value_counts().head(n).index)]


def build(df, cat, num, other):
    figs = []
    share = df[cat].value_counts()
    if len(share) > 6:
        share = share.head(5)
        share["Other"] = len(df) - share.sum()
    f, a = canvas(f"Share by {nice(cat)}")
    wedges = a.pie(share, colors=COLORS, autopct="%1.0f%%", pctdistance=0.8)[0]
    a.legend(wedges, share.index, loc="center left", bbox_to_anchor=(1, 0.5))
    figs.append(f)

    order = df[cat].value_counts().head(8).index
    f, a = canvas(f"Count by {nice(cat)} (top 8)", "Records", nice(cat))
    sns.countplot(data=df, y=cat, order=order, color=BLUE, ax=a)
    figs.append(f)

    means = df.groupby(cat)[num].mean().nlargest(8)
    f, a = canvas(f"Average {nice(num)} by {nice(cat)} (top 8)", nice(num), nice(cat))
    sns.barplot(x=means.values, y=means.index, color=BLUE, ax=a)
    figs.append(f)

    f, a = canvas(f"Distribution of {nice(num)}", nice(num), "Records")
    sns.histplot(df[num].dropna(), bins=30, color=BLUE, ax=a)
    figs.append(f)

    for kind, name in [(sns.boxplot, "Spread"), (sns.violinplot, "Density")]:
        f, a = canvas(f"{name} of {nice(num)}", nice(cat), nice(num))
        kind(data=top(df, cat, 5), x=cat, y=num, color=BLUE, ax=a)
        a.tick_params(axis="x", rotation=30)
        figs.append(f)

    f, a = canvas(f"{nice(num)} vs {nice(other)}", nice(other), nice(num))
    sns.scatterplot(data=df, x=other, y=num, color=BLUE, alpha=0.5, ax=a)
    figs.append(f)

    corr = df.select_dtypes("number").corr()
    f = Figure(figsize=(10, 8), layout="constrained")
    a = f.subplots()
    sns.heatmap(corr, cmap="BrBG", center=0, ax=a)
    a.set(title="Correlation matrix", xlabel="Feature", ylabel="Feature")
    figs.append(f)

    years = df.model_date.dt.year.value_counts().sort_index()
    for title, values, filled in [("Model records per year", years, False),
                                  ("Cumulative model records", years.cumsum(), True)]:
        f, a = canvas(title, "Model year", "Records")
        if filled:
            a.fill_between(values.index, values.values, color=BLUE, alpha=0.7)
        else:
            a.plot(values.index, values.values, marker="o", color=BLUE)
        a.xaxis.get_major_locator().set_params(integer=True)
        figs.append(f)
    return figs
