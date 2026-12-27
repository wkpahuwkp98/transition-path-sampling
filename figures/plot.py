"""Redraw every figure of TPS.md from the scripts in ../examples. Needs numpy and matplotlib.

python plot.py [shooting stat langevin]
"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib import font_manager, patheffects

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"examples"))
INK, BLUE, RUST, TEAL, GREY, SOFT = "#142f49", "#345cae", "#c54b1d", "#087f78", "#9fb0c0", "#e8edf3"

have = {f.name for f in font_manager.fontManager.ttflist}
font = next((f for f in ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "Noto Sans CJK JP",
                         "Source Han Sans SC", "SimHei") if f in have), "DejaVu Sans")
plt.rcParams.update({
    "font.family": [font, "DejaVu Sans"], "font.size": 11.5, "axes.unicode_minus": False, "mathtext.fontset": "dejavusans",
    "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#bdccdc", "xtick.color": "#436079", "ytick.color": "#436079",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y", "grid.color": SOFT,
    "axes.axisbelow": True, "legend.frameon": False, "lines.linewidth": 2.2, "lines.solid_capstyle": "round"})

def panels(n, height=3.9, width=10.8, **kw):
    fig, ax = plt.subplots(1, n, figsize=(width, height), layout="constrained", **kw)
    fig.get_layout_engine().set(wspace=.06)
    return fig, ax

def title(ax, letter, text):
    ax.set_title(f"{letter}  {text}", loc="left", fontweight="bold", fontsize=13.5, pad=12)

def save(fig, name):
    fig.savefig(HERE/f"{name}.png", dpi=200, facecolor="white")
    plt.close(fig)
    print(name + ".png")

def halo(width=3.5):
    return [patheffects.withStroke(linewidth=width, foreground="white")]

def shooting():
    import langevin as lv
    from random import Random
    fig, ax = panels(2, 4.1, gridspec_kw=dict(width_ratios=(1, 1.1)))
    old, new = (0, 0, 1, 2, 2), (0, 1, 1, 1, 2)
    a = ax[0]
    a.plot(range(5), old, color=GREY, lw=2, ls="--", zorder=1)
    a.plot(range(5), old, "o", color=GREY, ms=9, zorder=1)
    for k, c in ((1, BLUE), (0, BLUE), (3, TEAL), (4, TEAL)):
        k0 = k+1 if k < 2 else k-1
        a.annotate("", (k, new[k]), (k0, new[k0]), arrowprops=dict(arrowstyle="-|>", color=c, lw=2.2, shrinkA=15, shrinkB=15))
    for k, c in zip(range(5), (BLUE, BLUE, RUST, TEAL, TEAL)):
        a.plot(k, new[k], "o", ms=27, color=c, zorder=3)
        a.text(k, new[k], new[k], color="white", fontweight="bold", ha="center", va="center", zorder=4)
    a.text(2, 1.36, "射击点", color=RUST, ha="center", fontweight="bold")
    a.text(.75, 1.36, "抽取过去", color=BLUE, ha="center", fontweight="bold")
    a.text(3.1, .6, "抽取未来", color=TEAL, ha="center", fontweight="bold")
    a.set(xlim=(-.4, 4.4), ylim=(-.45, 2.45), xticks=range(5), yticks=(0, 1, 2), yticklabels=("0 (A)", "1", "2 (B)"), xlabel="帧")
    title(a, "A", "五帧模型，00122 变成 01112")
    b = ax[1]
    rng = Random(20)
    path = lv.two_way(0., 0., rng)
    while not (lv.connects(path) and 45 < len(path) < 70):
        path = lv.two_way(0., 0., rng)
    while True:
        j = rng.randrange(12, len(path)-12)
        x, y = path[j][:2]
        p, q = rng.gauss(0, 1), rng.gauss(0, 1)
        f, r = lv.run(x, y, p, q, rng), lv.run(x, y, -p, -q, rng)
        apart = [abs(new[k][0]-path[j+side*(k+1)][0]) for new, side in ((f, 1), (r, -1))
                 for k in (8,) if len(new) > k and 0 <= j+side*(k+1) < len(path)]
        if f[-1][0] > 0 > r[-1][0] and max(len(f), len(r)) < 60 and len(apart) == 2 and min(apart) > .25:
            break                           # a trial that differs visibly from the old path
    t = (np.arange(len(path))-j)*lv.DT
    b.axhspan(-1.5, -.8, color=BLUE, alpha=.1, lw=0)
    b.axhspan(.8, 1.5, color=TEAL, alpha=.1, lw=0)
    b.plot(t, [v[0] for v in path], color=GREY, lw=2, ls="--")
    b.plot(-np.arange(len(r)+1)*lv.DT, [x]+[v[0] for v in r], color=BLUE)
    b.plot(np.arange(len(f)+1)*lv.DT, [x]+[v[0] for v in f], color=TEAL)
    b.plot(0, x, "o", color=RUST, ms=10, zorder=4)
    end = max(len(r), len(f), j, len(path)-j)*lv.DT*1.08
    b.text(-end*.97, -1.05, "A", color=BLUE, fontweight="bold", fontsize=14, va="center")
    b.text(end*.97, 1.05, "B", color=TEAL, fontweight="bold", fontsize=14, va="center", ha="right")
    b.text(-.1, -.5, "动量反号后积分，\n再倒序放回", color=BLUE, ha="left", va="center", fontsize=11.5)
    b.text(.14, .55, "正向积分", color=TEAL, ha="right", va="center", fontsize=11.5)
    b.set(xlim=(-end, end), ylim=(-1.3, 1.3), yticks=(-.8, 0, .8), xlabel="物理时间，射击点为 0", ylabel="x")
    title(b, "B", "带速度的模型，灰色为旧路径")
    save(fig, "shooting")

def stat():
    import shoot
    ref = shoot.exact()
    seen, err, rate = shoot.sample()
    names = ["".join(map(str, p)) for p in ref]
    fig, ax = panels(2, 4.1, gridspec_kw=dict(width_ratios=(1.25, 1)))
    k = np.arange(len(ref))
    ax[0].bar(k, list(ref.values()), color=BLUE, alpha=.3, width=.7, label="枚举")
    ax[0].errorbar(k, [seen[p] for p in ref], [1.96*err[p] for p in ref], fmt="o", color=TEAL, ms=5, capsize=4, lw=1.8, label="TPS，95% 误差")
    ax[0].set(ylabel="路径概率", ylim=(0, .26), xticks=k)
    ax[0].set_xticklabels(names, rotation=35)
    ax[0].legend(loc="upper center", ncols=2)
    title(ax[0], "A", "十万次试探与枚举")
    for y, (b, n) in enumerate(((5, 10), (10, 20), (20, 40), (100, 200))):
        lo, hi = shoot.wilson(b, n)
        ax[1].plot([lo, hi], [y, y], color=RUST, solid_capstyle="butt")
        ax[1].plot([lo, hi], [y, y], "|", color=RUST, ms=11, mew=1.8)
        ax[1].plot(b/n, y, "o", color=RUST)
        ax[1].text(hi+.02, y, "%.2f 到 %.2f" % (lo, hi), va="center", fontsize=10.5)
    ax[1].axvline(.5, color=GREY, lw=1.2, ls="--", zorder=0)
    ax[1].set(xlim=(.1, 1.05), ylim=(-.6, 3.6), yticks=range(4), xlabel="先到 B 的概率，95% Wilson 区间")
    ax[1].set_yticklabels(["5 / 10", "10 / 20", "20 / 40", "100 / 200"])
    title(ax[1], "B", "点估计都是 0.5")
    save(fig, "stat")

def langevin():
    import langevin as lv
    from random import Random
    ref = lv.plain(2000, Random(1))
    runs = {n: lv.tps(40000, Random(2026), a, b)[0] for n, a, b in lv.VARIANTS}
    fig, ax = panels(3, 4.1)
    x, y = np.meshgrid(np.linspace(-1.35, 1.35, 181), np.linspace(-.8, 1.5, 161))
    u = np.vectorize(lv.energy)(x, y)
    ax[0].contourf(x, y, u, np.arange(-.5, 10.1, .75), cmap="Blues_r", alpha=.85)
    rng, count = Random(6), {True: 0, False: 0}
    while min(count.values()) < 3:
        path = lv.two_way(0., 0., rng)
        if not lv.connects(path):
            continue
        m, e = lv.describe(path)
        if count[e] < 3 and m < 140:
            count[e] += 1
            ax[0].plot([v[0] for v in path], [v[1] for v in path], color=RUST if e else INK, lw=1.2, alpha=.9)
    for v in (-.8, .8):
        ax[0].axvline(v, color="white", lw=1.6, ls="--")
    for tx, ty, s, c in ((-1.08, 0, "A", "white"), (1.08, 0, "B", "white"), (-.42, 1.1, "E", RUST)):
        ax[0].text(tx, ty, s, color=c, fontweight="bold", fontsize=15, ha="center", va="center", path_effects=halo() if s == "E" else None)
    ax[0].grid(False)
    ax[0].set(xlabel="x", ylabel="y", xlim=(-1.35, 1.35), ylim=(-.8, 1.5), xticks=(-1, 0, 1), yticks=(0, 1))
    title(ax[0], "A", "直接过去，或在 E 停留")
    e = np.logspace(np.log10(12), np.log10(1500), 26)
    mid = np.sqrt(e[1:]*e[:-1])
    def curve(r):
        h = np.histogram([v[0] for v in r], e)[0]
        return h/h.sum()
    ax[1].stairs(curve(ref), e, fill=True, color=INK, alpha=.18, label="普通动力学")
    ax[1].plot(mid, curve(runs["two-way shooting"]), color=TEAL, marker="o", ms=4, lw=1.6, label="TPS")
    ax[1].plot(mid, curve(runs["without the factor m/m'"]), color=RUST, marker="o", ms=4, lw=1.6, label="漏掉 m/m′")
    ax[1].set(xscale="log", xlabel="路径内部帧数 m", ylabel="路径占比", ylim=(0, None), xticks=(20, 50, 100, 200, 500, 1000))
    ax[1].get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax[1].minorticks_off()
    ax[1].legend(loc="upper right", fontsize=10.5)
    title(ax[1], "B", "漏掉修正会偏爱长路径")
    s = [lv.summary(r)[:2] for r in (ref, *runs.values())]
    ax[2].bar(range(4), [v[0] for v in s], yerr=[1.96*v[1] for v in s], color=(INK, TEAL, RUST, "#dd9a7f"), width=.64, capsize=5, error_kw=dict(ecolor="#6f8296", lw=1.6))
    for k, v in enumerate(s):
        ax[2].text(k, v[0]+1.96*v[1]+.02, "%.0f%%" % (100*v[0]), ha="center", fontweight="bold")
    ax[2].axhline(s[0][0], color=GREY, lw=1.2, ls="--", zorder=0)
    ax[2].set(xticks=range(4), ylim=(0, .9), yticks=(0, .2, .4, .6, .8), ylabel="经过 E 的路径占比")
    ax[2].set_xticklabels(["普通\n动力学", "TPS", "漏掉\nm/m′", "只数\n被接受的"])
    title(ax[2], "C", "究竟有多少经过 E")
    save(fig, "langevin")

if __name__ == "__main__":
    for name in sys.argv[1:] or ("shooting", "stat", "langevin"):
        globals()[name]()
