import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_csv("data_12k_10c.csv")
print(df.shape)

cats = {
    "de_normal": "正常",
    "de_7_inner": "内圈故障",
    "de_7_ball": "滚动体故障",
    "de_7_outer": "外圈故障",
    "de_14_inner": "内圈故障",
    "de_14_ball": "滚动体故障",
    "de_14_outer": "外圈故障",
    "de_21_inner": "内圈故障",
    "de_21_ball": "滚动体故障",
    "de_21_outer": "外圈故障",
}

window = 256
stride = 128

rows = []
for col in df.columns:
    sig = df[col].values
    label = cats[col]
    for i in range(0, len(sig) - window + 1, stride):
        seg = sig[i:i+window]
        rms = np.sqrt(np.mean(seg**2))
        rows.append({
            "mean": np.mean(seg),
            "std": np.std(seg),
            "rms": rms,
            "peak": np.max(np.abs(seg)),
            "crest_factor": np.max(np.abs(seg)) / rms if rms != 0 else 0,
            "skewness": float(stats.skew(seg)),
            "kurtosis": float(stats.kurtosis(seg)),
            "q25": np.percentile(seg, 25),
            "q75": np.percentile(seg, 75),
            "label": label
        })
    print(col, label, "done")

res = pd.DataFrame(rows)
print(res.shape)
print(res["label"].value_counts())
res.to_csv("cwru_bearing_simple.csv", index=False)
print("ok")
