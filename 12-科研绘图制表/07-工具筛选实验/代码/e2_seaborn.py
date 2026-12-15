# -*- coding: utf-8 -*-
"""E2 数据图（折线）·seaborn 复现。模板：HK-C-01 p021 图2-1（17.0×8.42 cm）。
数据为读图估读的近似值，只用于样式与流程对照。"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "02-数据图", "seaborn", "数据图")

YEARS = np.arange(1986, 2017)
MALE = [80.3, 79.9, 79.5, 79.1, 78.7, 78.4, 78.0, 77.6, 77.2, 76.8, 76.4,
        76.1, 75.7, 75.3, 74.9, 74.5, 74.1, 73.6, 73.1, 72.7, 72.3, 71.9,
        71.5, 71.1, 70.7, 70.3, 69.9, 69.5, 69.0, 68.4, 67.8]
FEMALE = [49.4, 49.2, 48.9, 48.5, 48.2, 47.9, 47.6, 47.5, 47.7, 48.0, 48.3,
          48.7, 49.0, 49.3, 49.5, 49.6, 49.8, 50.2, 51.5, 52.0, 52.3, 52.4,
          52.2, 52.0, 51.6, 51.1, 50.9, 51.5, 52.1, 53.4, 54.8]
df = pd.DataFrame({"年份": np.r_[YEARS, YEARS], "参与率": MALE + FEMALE,
                   "分组": ["男\nMale"] * 31 + ["女\nFemale"] * 31})

sns.set_theme(style="white", rc={"font.family": ["Arial", "Microsoft YaHei"],
              "axes.unicode_minus": False, "axes.labelsize": 8, "xtick.labelsize": 7.5,
              "ytick.labelsize": 7.5, "axes.linewidth": 0.7})
fig, ax = plt.subplots(figsize=(17.0 / 2.54, 8.42 / 2.54))
fig.subplots_adjust(left=0.075, right=0.978, top=0.865, bottom=0.15)
sns.lineplot(df, x="年份", y="参与率", hue="分组", style="分组", ax=ax,
             palette={"男\nMale": "#222222", "女\nFemale": "#222222"},
             dashes={"男\nMale": (5, 2, 1, 2), "女\nFemale": ()}, lw=1.6, legend=False)
ax.set_xlim(1986, 2016)
ax.set_ylim(0, 100)
ax.set_xticks(np.arange(1986, 2017, 5))
ax.set_yticks(np.arange(0, 101, 10))
ax.set_xlabel("")
ax.set_ylabel("")
ax.grid(axis="y", color="#BDBDBD", lw=0.4)
ax.tick_params(direction="out", length=2.2, width=0.5)
ax.text(2001.6, 72.2, "男\nMale", ha="center", va="top", fontsize=7.5, linespacing=1.05)
ax.text(2001.6, 45.8, "女\nFemale", ha="center", va="top", fontsize=7.5, linespacing=1.05)
fig.text(0.075, 0.955, "百分比\nPercentage", fontsize=8, va="top", linespacing=1.05)
fig.savefig(OUT + ".png", dpi=300)
fig.savefig(OUT + ".pdf")
print("ok", OUT)
