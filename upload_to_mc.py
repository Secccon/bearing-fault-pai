from odps import ODPS
import pandas as pd

ak = "AK"
sk = "SK"
proj = "motor_data_pro"
ep = "http://service.cn-shanghai.maxcompute.aliyun.com/api"

o = ODPS(ak, sk, proj, endpoint=ep)
df = pd.read_csv("cwru_bearing_simple.csv")

o.execute_sql("drop table if exists cwru_bearing_features")
o.execute_sql("create table cwru_bearing_features (mean double, std double, rms double, peak double, crest_factor double, skewness double, kurtosis double, q25 double, q75 double, label string);")

batch = 200
for i in range(0, len(df), batch):
    sub = df.iloc[i:i+batch]
    vals = []
    for _, r in sub.iterrows():
        vals.append(f"({r['mean']},{r['std']},{r['rms']},{r['peak']},{r['crest_factor']},{r['skewness']},{r['kurtosis']},{r['q25']},{r['q75']},'{r['label']}')")
    o.execute_sql("insert into table cwru_bearing_features values " + ",".join(vals))
    print(f"batch {i//batch + 1}/{(len(df)-1)//batch + 1} done")

print("ok", len(df))
