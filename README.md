# 基于阿里云 PAI 的 CWRU 轴承故障智能诊断系统

课程设计。从轴承振动信号到云端诊断页面的一条完整链路：

```
CWRU 振动数据 → 9 维时域特征 → MaxCompute 特征表 → PAI 可视化建模 → EAS 在线服务 → Vue3 前端
```

## 结果

| 模型 | 准确率 | 说明 |
|---|---|---|
| 随机森林 | **91.62%**（Macro F1 0.920） | 比朴素贝叶斯高 15.6 个百分点 |
| 朴素贝叶斯 | 76.03% | 基线 |

- 外圈故障：精确率 96.1%，召回 95.3%
- 数据：CWRU 轴承数据集（12 kHz，10 类信号归并为 4 类状态：正常 / 内圈 / 滚动体 / 外圈）
- 特征：滑窗 256、步长 128；每段提取 9 维时域特征——均值、标准差、均方根、峰值、峰值因子、偏度、峭度、25% 分位、75% 分位

## 目录

```
preprocess_dsw.py     读原始振动 CSV → 滑窗 → 9 维特征 → cwru_bearing_simple.csv
upload_to_mc.py       PyODPS：建 MaxCompute 表，把特征分批写入（每批 200 行）
frontend/             Vue3 + TypeScript + Vite 前端（Vue 3 页面调用 EAS 接口）
screenshots/          前端运行截图
```

## 前端

![正常](screenshots/diagnosis-normal.png)
![滚动体故障](screenshots/diagnosis-ball-fault.png)
![诊断记录](screenshots/history.png)

## 运行说明

- `upload_to_mc.py` 里的 `ak` / `sk` 是占位符，运行前换成自己的 AccessKey；项目名 `motor_data_pro`、MaxCompute 表结构按脚本里的建表语句创建。
- 原始数据 `data_12k_10c.csv`（23 MB）和中间结果 `cwru_bearing_simple.csv` 未随仓库分发，需从 CWRU 轴承数据集（Case Western Reserve University Bearing Data Center）自行准备。
- 前端：`cd frontend && npm install && npm run dev`（本机 `localhost:8084`）；EAS 在线服务的调用地址与 Token 在前端配置里填写，不在仓库内。
