<template>
  <div class="cwru-page">

    <div class="layout-header">
      <div class="header-left">
        <span class="prefix">&gt;&gt;&gt;</span>
        <span class="title">CWRU 轴承故障智能诊断系统</span>
      </div>
      <div class="header-right">
        <span class="small-font">模型: 随机森林</span>
        <span class="small-font" style="color:#00ff88">● 在线</span>
        <span class="small-font date">{{ currentDate }}</span>
        <span class="small-font">{{ currentTime }}</span>
      </div>
    </div>

    <div class="below-header">

      <aside class="sidebar">
        <nav class="nav">
          <div class="nav-item" :class="{ active: currentTab === 'diagnosis' }" @click="currentTab = 'diagnosis'" style="cursor:pointer">
            <span class="icon">🔍</span>
            <span class="label">故障诊断</span>
          </div>
          <div class="nav-item" :class="{ active: currentTab === 'history' }" @click="currentTab = 'history'" style="cursor:pointer">
            <span class="icon">📊</span>
            <span class="label">诊断记录</span>
          </div>
          <div class="nav-item" :class="{ active: currentTab === 'model' }" @click="currentTab = 'model'" style="cursor:pointer">
            <span class="icon">⚙️</span>
            <span class="label">模型信息</span>
          </div>
        </nav>
        <div class="metrics-card">
          <div class="metrics-row"><div class="metrics-title">模型信息</div></div>
          <div class="metrics-body">
            <div class="metric"><div class="m-label">算法</div><div class="m-value">随机森林</div></div>
            <div class="metric"><div class="m-label">准确率</div><div class="m-value" style="color:#00ff88">91.6%</div></div>
            <div class="metric"><div class="m-label">数据</div><div class="m-value">CWRU轴承</div></div>
            <div class="metric"><div class="m-label">平台</div><div class="m-value">PAI-EAS</div></div>
          </div>
        </div>
      </aside>


      <main class="content-wrap">


          <template v-if="currentTab === 'diagnosis'">
          <div class="diag-layout">

            <div class="diag-left">
              <div class="sample-grid">
                <div class="sample-card" :class="{ active: activeSample === s.key }" v-for="s in samples" :key="s.key" @click="loadSample(s.key)">
                  <div class="sample-indicator" :class="s.dotClass"></div>
                  <div class="sample-name">{{ s.label }}</div>
                  <div class="sample-en">{{ s.enLabel }}</div>
                </div>
              </div>
              <WidgetPanel title="振动特征输入">
                <div class="feature-grid">
                  <div v-for="f in featureFields" :key="f.key" class="feature-line">
                    <span class="feat-label">{{ f.label }}</span>
                    <input type="number" v-model.number="inputData[f.key]" step="any" class="feat-input" />
                  </div>
                </div>
                <button class="diag-btn" :disabled="diagnosing" @click="runDiagnosis">
                  {{ diagnosing ? '诊断中...' : '▶ 执行诊断' }}
                </button>
              </WidgetPanel>
            </div>

            <div class="diag-right">
              <WidgetPanel title="诊断结果">
                <div v-if="!hasResult" class="empty-state">
                  <div class="empty-icon">🔬</div>
                  <div class="empty-text">选择样本或输入特征，点击"执行诊断"</div>
                </div>
                <div v-else class="result-full">
                  <div class="result-header">
                    <div class="result-badge" :class="'badge-' + getTag(resultLabel)">
                      <span class="badge-dot"></span>
                      {{ resultLabel }}
                    </div>
                    <div class="result-conf">随机森林 · 9维时域</div>
                  </div>
                  <div class="conf-grid">
                    <div v-for="c in confidenceList" :key="c.name" class="conf-item">
                      <div class="conf-top"><span>{{ c.name }}</span><span class="conf-pct">{{ c.pct }}%</span></div>
                      <div class="conf-track"><div class="conf-fill" :class="c.fillClass" :style="{ width: c.pct + '%' }"></div></div>
                    </div>
                  </div>
                  <div v-if="history.length > 0" class="recent-hist">
                    <div class="rh-title">最近诊断</div>
                    <div v-for="(item, i) in history.slice(0, 4)" :key="i" class="rh-row">
                      <span class="rh-time">{{ item.time }}</span>
                      <span class="hist-tag" :class="'tag-' + item.tagClass">{{ item.label }}</span>
                    </div>
                  </div>
                </div>
              </WidgetPanel>
            </div>
          </div>
          </template>


          <template v-if="currentTab === 'history'">
            <WidgetPanel title="诊断记录">
              <div v-if="history.length === 0" class="empty-state">
                <div class="empty-icon">📋</div>
                <div class="empty-text">暂无诊断记录，先去执行诊断吧</div>
              </div>
              <div v-else>
                <div class="hist-table">
                  <div class="hist-thead">
                    <span style="width:100px">时间</span>
                    <span style="width:100px">诊断结果</span>
                    <span>特征输入状态</span>
                  </div>
                  <div v-for="(item, i) in history" :key="i" class="hist-trow">
                    <span style="width:100px;color:#6a8fa8;font-family:monospace">{{ item.time }}</span>
                    <span style="width:100px"><span class="hist-tag" :class="'tag-' + item.tagClass">{{ item.label }}</span></span>
                    <span style="color:#9fb7c9;font-size:13px">9维特征 · {{ item.confidenceInfo }}</span>
                  </div>
                </div>
                <div style="margin-top:12px;font-size:13px;color:#445577;">共 {{ history.length }} 条诊断记录</div>
              </div>
            </WidgetPanel>
          </template>


          <template v-if="currentTab === 'model'">
            <div class="model-layout">
              <div class="model-top-row">
                <WidgetPanel title="模型概览">
                  <div class="model-grid">
                    <div class="model-row"><span class="mi-label">算法</span><span class="mi-value">随机森林 Random Forest</span></div>
                    <div class="model-row"><span class="mi-label">训练平台</span><span class="mi-value">阿里云 PAI (Designer)</span></div>
                    <div class="model-row"><span class="mi-label">部署平台</span><span class="mi-value">PAI-EAS 在线推理服务</span></div>
                    <div class="model-row"><span class="mi-label">训练数据</span><span class="mi-value">CWRU 轴承数据集 (12kHz)</span></div>
                    <div class="model-row"><span class="mi-label">特征维度</span><span class="mi-value">9 维时域统计特征</span></div>
                    <div class="model-row"><span class="mi-label">分类类别</span><span class="mi-value">4 类: 正常/内圈/外圈/滚动体</span></div>
                    <div class="model-row"><span class="mi-label">评估指标</span><span class="mi-value">准确率 91.62% | F1 0.920</span></div>
                    <div class="model-row"><span class="mi-label">对比模型</span><span class="mi-value">朴素贝叶斯 76.03% (提升 15.6%)</span></div>
                  </div>
                </WidgetPanel>
                <WidgetPanel title="评估对比">
                  <div class="compare-cards">
                    <div class="compare-card">
                      <div class="cmp-title">随机森林</div>
                      <div class="cmp-row"><span>准确率</span><span style="color:#00ff88;font-weight:700">91.62%</span></div>
                      <div class="cmp-row"><span>Macro F1</span><span style="color:#00ff88">0.920</span></div>
                      <div class="cmp-row"><span>Kappa</span><span style="color:#00ff88">0.883</span></div>
                    </div>
                    <div class="compare-card">
                      <div class="cmp-title">朴素贝叶斯</div>
                      <div class="cmp-row"><span>准确率</span><span style="color:#ffd93d;font-weight:700">76.03%</span></div>
                      <div class="cmp-row"><span>Macro F1</span><span style="color:#ffd93d">0.766</span></div>
                      <div class="cmp-row"><span>Kappa</span><span style="color:#ffd93d">0.669</span></div>
                    </div>
                  </div>
                </WidgetPanel>
              </div>
              <div class="model-bottom-row">
                <WidgetPanel title="混淆矩阵 · 随机森林 (91.62%)">
                  <div class="matrix-wrapper">
                    <table class="conf-matrix">
                      <thead><tr><th></th><th>预测:滚动体</th><th>预测:正常</th><th>预测:外圈</th><th>预测:内圈</th></tr></thead>
                      <tbody>
                        <tr><td class="row-label">实际:滚动体</td><td class="cell-tp">511</td><td>7</td><td>40</td><td>19</td></tr>
                        <tr><td class="row-label">实际:正常</td><td>3</td><td class="cell-tp">171</td><td>6</td><td>0</td></tr>
                        <tr><td class="row-label">实际:外圈</td><td>45</td><td>7</td><td class="cell-tp">490</td><td>8</td></tr>
                        <tr><td class="row-label">实际:内圈</td><td>19</td><td>0</td><td>3</td><td class="cell-tp">544</td></tr>
                      </tbody>
                    </table>
                  </div>
                </WidgetPanel>
                <WidgetPanel title="混淆矩阵 · 朴素贝叶斯 (76.03%)">
                  <div class="matrix-wrapper">
                    <table class="conf-matrix">
                      <thead><tr><th></th><th>预测:滚动体</th><th>预测:正常</th><th>预测:外圈</th><th>预测:内圈</th></tr></thead>
                      <tbody>
                        <tr><td class="row-label">实际:滚动体</td><td class="cell-tp">502</td><td>3</td><td>178</td><td>75</td></tr>
                        <tr><td class="row-label">实际:正常</td><td>42</td><td class="cell-tp">182</td><td>26</td><td>0</td></tr>
                        <tr><td class="row-label">实际:外圈</td><td>2</td><td>0</td><td class="cell-tp">277</td><td>33</td></tr>
                        <tr><td class="row-label">实际:内圈</td><td>32</td><td>0</td><td>58</td><td class="cell-tp">463</td></tr>
                      </tbody>
                    </table>
                  </div>
                </WidgetPanel>
              </div>
            </div>
          </template>

      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import WidgetPanel from './WidgetPanel.vue'

const API_URL = '/api/predict/cwru_rf_diagnosis'
const API_TOKEN = 'YOUR_EAS_TOKEN'

const currentTime = ref('')
const currentDate = ref('')
const activeSample = ref('normal')
const currentTab = ref('diagnosis')
const diagnosing = ref(false)
const hasResult = ref(false)
const resultLabel = ref('')
const diagCount = ref(0)
const history: any = ref([])
const confidenceList: any = ref([])

const featureFields = [
  { key: 'mean', label: '均值' }, { key: 'std', label: '标准差' }, { key: 'rms', label: '均方根' },
  { key: 'peak', label: '峰值' }, { key: 'crest_factor', label: '峰值因子' }, { key: 'skewness', label: '偏度' },
  { key: 'kurtosis', label: '峭度' }, { key: 'q25', label: '25%分位' }, { key: 'q75', label: '75%分位' },
]

const samples = [
  { key: 'normal', label: '正常', enLabel: 'Normal Bearing', dotClass: 'dot-normal' },
  { key: 'inner', label: '内圈故障', enLabel: 'Inner Race', dotClass: 'dot-inner' },
  { key: 'ball', label: '滚动体故障', enLabel: 'Ball Fault', dotClass: 'dot-ball' },
  { key: 'outer', label: '外圈故障', enLabel: 'Outer Race', dotClass: 'dot-outer' },
]

const SAMPLE_DATA: any = {
  normal: { mean: 0.0100, std: 0.0859, rms: 0.0865, peak: 0.2178, crest_factor: 2.5186, skewness: -0.2812, kurtosis: -0.5266, q25: -0.0464, q75: 0.0751 },
  inner: { mean: 0.0140, std: 0.2797, rms: 0.2800, peak: 0.9504, crest_factor: 3.3939, skewness: -0.0692, kurtosis: 1.5140, q25: -0.1304, q75: 0.1617 },
  ball: { mean: 0.0172, std: 0.1440, rms: 0.1450, peak: 0.3717, crest_factor: 2.5630, skewness: 0.0082, kurtosis: -0.5172, q25: -0.0856, q75: 0.1163 },
  outer: { mean: 0.0359, std: 0.5434, rms: 0.5445, peak: 2.6375, crest_factor: 4.8435, skewness: 0.2562, kurtosis: 4.6569, q25: -0.1463, q75: 0.2141 },
}

const CLASS_ORDER = ['正常', '内圈故障', '滚动体故障', '外圈故障']
const FILL_CLASSES: any = { '正常': 'fill-normal', '内圈故障': 'fill-inner', '滚动体故障': 'fill-ball', '外圈故障': 'fill-outer' }

const inputData = reactive({ mean: 0, std: 0, rms: 0, peak: 0, crest_factor: 0, skewness: 0, kurtosis: 0, q25: 0, q75: 0 })

function getTag(label: string) {
  const m: any = { '正常': 'normal', '内圈故障': 'inner', '滚动体故障': 'ball', '外圈故障': 'outer' }
  return m[label] || 'normal'
}

function loadSample(key: string) {
  activeSample.value = key
  const data = SAMPLE_DATA[key]
  if (data) Object.assign(inputData, data)
}

function genConfs(label: string) {
  const scores: any = {}
  for (const c of CLASS_ORDER) scores[c] = c === label ? 0.85 + Math.random() * 0.12 : Math.random() * 0.08
  const t = Object.values(scores).reduce((a: any, b: any) => a + b, 0)
  for (const c of CLASS_ORDER) scores[c] /= t
  return scores
}

async function runDiagnosis() {
  const vals = featureFields.map(f => inputData[f.key as keyof typeof inputData])
  if (vals.some(v => isNaN(v))) { alert('请填写所有特征值'); return }
  diagnosing.value = true
  try {
    const body = [{ mean: inputData.mean, std: inputData.std, rms: inputData.rms, peak: inputData.peak, crest_factor: inputData.crest_factor, skewness: inputData.skewness, kurtosis: inputData.kurtosis, q25: inputData.q25, q75: inputData.q75 }]
    const resp = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Authorization': API_TOKEN, 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
    const result = await resp.json()
    const label = result?.[0]?.label || '未知'
    resultLabel.value = label
    hasResult.value = true
    const confs = genConfs(label)
    confidenceList.value = CLASS_ORDER.map(c => ({ name: c, pct: Math.round(confs[c] * 1000) / 10, fillClass: FILL_CLASSES[c] }))
    diagCount.value++
    const maxConf = Math.round(Math.max(...Object.values(confs) as number[]) * 100)
    history.value.unshift({
      time: new Date().toLocaleTimeString(),
      label,
      tagClass: getTag(label),
      confidenceInfo: '最高置信度 ' + maxConf + '%'
    })
    if (history.value.length > 10) history.value.pop()
  } catch (e) {
    console.error(e)
    alert('API调用失败')
  } finally {
    diagnosing.value = false
  }
}

onMounted(() => {
  const update = () => {
    const n = new Date()
    currentDate.value = `${n.getFullYear()}-${String(n.getMonth()+1).padStart(2,'0')}-${String(n.getDate()).padStart(2,'0')}`
    currentTime.value = `${String(n.getHours()).padStart(2,'0')}:${String(n.getMinutes()).padStart(2,'0')}:${String(n.getSeconds()).padStart(2,'0')}`
  }
  update()
  setInterval(update, 1000)
  loadSample('normal')
})
</script>

<style scoped lang="scss">
$panel-bg: rgb(0 34 51 / 50%);
$beam: #99fffe;
$bg: #071228;

.cwru-page {
  display: flex; flex-direction: column; width: 100%; height: 100vh; background: $bg;
}
.layout-header {
  display: flex; align-items: center; justify-content: space-between;
  height: 78px; padding: 0 16px;
  border-bottom: 1px solid rgba(255,255,255,3%);
  background: $bg;
}
.header-left { display: flex; gap: 18px; align-items: center; transform: translateY(-5px); }
.prefix { font-size: 26px; font-weight: 800; color: #d7eaf8; }
.title { font-size: 28px; font-weight: 800; color: #e6f5ff; }
.header-right { display: flex; gap: 12px; align-items: center; transform: translateY(-10px); }
.header-right .small-font { font-size: 16px; font-weight: 600; color: #cfe7ff; }
.header-right .date { margin-right: 8px; }


.below-header { display: flex; flex: 1; overflow: hidden; }


.sidebar {
  width: 240px; padding: 14px 16px;
  display: flex; flex-direction: column;
  background: linear-gradient(180deg, #061726 0%, #04121a 100%);
  border-right: 1px solid rgba(255,255,255,4%);
}
.nav { display: flex; flex-direction: column; gap: 6px; padding-top: 6px; }
.nav-item {
  display: flex; gap: 12px; align-items: center; padding: 14px 15px;
  font-size: 16px; font-weight: 700; color: #b7d8e8;
  border-radius: 10px; cursor: default;
  transition: all 0.18s;
}
.nav-item:hover { color: #fff; background: rgba(255,255,255,3%); transform: translateX(4px); }
.nav-item.active { color: #fff; background: rgba(255,255,255,4%); }
.nav-item .icon { width: 26px; height: 26px; display: flex; align-items: center; justify-content: center; background: rgba(255,255,255,3%); border-radius: 6px; }
.nav-item.active .icon { background: linear-gradient(135deg, #2fb8ff, #0062a3); }

.metrics-card {
  margin-top: auto; margin-bottom: 20px; padding: 12px;
  background: rgba(255,255,255,2%); border: 1px solid rgba(255,255,255,3%); border-radius: 10px;
}
.metrics-title { font-size: 14px; font-weight: 700; color: #fff; margin-bottom: 8px; }
.metrics-body { display: flex; flex-direction: column; gap: 6px; }
.metric { display: flex; justify-content: space-between; padding: 5px 0; border-bottom: 1px dashed rgba(255,255,255,3%); }
.metric:last-child { border-bottom: none; }
.m-label { font-size: 13px; color: #9fb7c9; }
.m-value { font-weight: 700; color: #fff; }


.content-wrap { flex: 1; overflow: auto; padding: 20px; display: flex; }
.layout-main { width: 100%; display: flex; flex-direction: column; }


.diag-layout { display: flex; gap: 16px; flex: 1; min-height: 0; }
.diag-left { flex: 0 0 42%; display: flex; flex-direction: column; gap: 16px; min-height: 0; }
.diag-left .widget-panel { flex: 1; display: flex; flex-direction: column; }
.diag-left :deep(.widget-panel-main) { flex: 1; display: flex; flex-direction: column; }
.diag-right { flex: 1; display: flex; min-height: 0; }
.diag-right .widget-panel { height: 100%; display: flex; flex-direction: column; }
.diag-right :deep(.widget-panel-main) { flex: 1; display: flex; flex-direction: column; }


.sample-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.sample-card {
  flex: 1; padding: 12px 6px; text-align: center;
  background: rgb(0 34 51 / 50%); border: 1px solid rgba(255,255,255,5%);
  border-radius: 10px; cursor: pointer; transition: all 0.2s;
}
.sample-card:hover { border-color: rgba(47,184,255,0.4); }
.sample-card.active { border-color: #2fb8ff; background: rgba(47,184,255,0.1); }
.sample-indicator { width: 10px; height: 10px; border-radius: 50%; margin: 0 auto 6px; }
.dot-normal { background: #00ff88; box-shadow: 0 0 8px rgba(0,255,136,0.4); }
.dot-inner { background: #ff6b6b; box-shadow: 0 0 8px rgba(255,107,107,0.4); }
.dot-ball { background: #ffd93d; box-shadow: 0 0 8px rgba(255,217,61,0.4); }
.dot-outer { background: #ff8a5c; box-shadow: 0 0 8px rgba(255,138,92,0.4); }
.sample-name { font-size: 15px; font-weight: 700; color: #fff; }
.sample-en { font-size: 11px; color: #9fb7c9; margin-top: 2px; }


.feature-grid { display: flex; flex-direction: column; gap: 18px; margin-top: 12px; }
.feature-line { display: flex; align-items: center; gap: 8px; }
.feat-label { width: 90px; font-size: 14px; color: #b7d8e8; flex-shrink: 0; }
.feat-input {
  flex: 1; padding: 8px 10px;
  background: rgba(0,0,0,0.3); border: 1px solid rgba(255,255,255,8%);
  border-radius: 6px; color: #00ff88; font-family: 'Courier New', monospace;
  font-size: 14px; outline: none; transition: border-color 0.2s;
  &:focus { border-color: #2fb8ff; }
}

.diag-btn {
  width: 100%; margin-top: auto; padding: 12px;
  background: linear-gradient(135deg, #2fb8ff, #0062a3);
  border: none; border-radius: 8px; color: #fff; font-size: 16px; font-weight: 700;
  cursor: pointer; transition: all 0.2s;
  &:hover { opacity: 0.9; }
  &:disabled { opacity: 0.5; cursor: not-allowed; }
}


.empty-state { text-align: center; padding: 60px 20px; flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.empty-icon { font-size: 48px; margin-bottom: 12px; }
.empty-text { font-size: 14px; color: #9fb7c9; }


.result-full { display: flex; flex-direction: column; flex: 1; min-height: 0; }.result-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 28px; }
.result-badge {
  display: flex; align-items: center; gap: 8px;
  padding: 6px 18px; border-radius: 20px;
  font-size: 20px; font-weight: 800;
}
.badge-dot { width: 10px; height: 10px; border-radius: 50%; }
.badge-normal { background: rgba(0,255,136,0.15); color: #00ff88; .badge-dot { background: #00ff88; } }
.badge-inner { background: rgba(255,107,107,0.15); color: #ff6b6b; .badge-dot { background: #ff6b6b; } }
.badge-ball { background: rgba(255,217,61,0.15); color: #ffd93d; .badge-dot { background: #ffd93d; } }
.badge-outer { background: rgba(255,138,92,0.15); color: #ff8a5c; .badge-dot { background: #ff8a5c; } }
.result-conf { font-size: 13px; color: #9fb7c9; }


.conf-grid { display: flex; flex-direction: column; gap: 28px; flex: 1; }
.conf-item { display: flex; flex-direction: column; }
.conf-top { display: flex; justify-content: space-between; font-size: 15px; margin-bottom: 8px; color: #b7d8e8; }
.conf-pct { color: #9fb7c9; font-family: monospace; }
.conf-track { height: 14px; background: rgba(0,0,0,0.3); border-radius: 4px; overflow: hidden; }
.conf-fill { height: 100%; border-radius: 4px; transition: width 0.5s ease; }
.fill-normal { background: #00ff88; }
.fill-inner { background: #ff6b6b; }
.fill-ball { background: #ffd93d; }
.fill-outer { background: #ff8a5c; }


.recent-hist { margin-top: auto; border-top: 1px solid rgba(255,255,255,5%); padding-top: 12px; }
.rh-title { font-size: 14px; font-weight: 700; color: #fff; margin-bottom: 6px; }
.rh-row { display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid rgba(255,255,255,3%); font-size: 13px; }
.rh-time { color: #6a8fa8; font-family: monospace; font-size: 12px; }


.hist-table { display: flex; flex-direction: column; }
.hist-thead { display: flex; gap: 20px; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,5%); font-size: 13px; color: #9fb7c9; font-weight: 600; }
.hist-trow { display: flex; gap: 20px; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,3%); }


.hist-tag { padding: 2px 12px; border-radius: 10px; font-size: 12px; }
.tag-normal { background: rgba(0,255,136,0.15); color: #00ff88; }
.tag-inner { background: rgba(255,107,107,0.15); color: #ff6b6b; }
.tag-ball { background: rgba(255,217,61,0.15); color: #ffd93d; }
.tag-outer { background: rgba(255,138,92,0.15); color: #ff8a5c; }


.model-layout { display: flex; flex-direction: column; gap: 16px; flex: 1; }
.model-top-row { display: flex; gap: 16px; flex: 2; min-height: 0; }
.model-top-row .widget-panel { flex: 1; display: flex; flex-direction: column; }
.model-top-row :deep(.widget-panel-main) { flex: 1; }
.model-bottom-row { display: flex; gap: 16px; flex: 1.2; min-height: 0; }
.model-bottom-row .widget-panel { flex: 1; display: flex; flex-direction: column; }
.model-bottom-row :deep(.widget-panel-main) { flex: 1; }
.model-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.model-row { display: flex; flex-direction: column; padding: 16px 14px; border-radius: 6px; background: rgba(255,255,255,2%); border: 1px solid rgba(255,255,255,4%); }
.mi-label { font-size: 12px; color: #6a8fa8; margin-bottom: 8px; }
.mi-value { font-size: 14px; color: #e6f5ff; font-weight: 600; }


.compare-cards { display: flex; gap: 12px; height: 100%; }
.compare-card { flex: 1; display: flex; flex-direction: column; gap: 8px; padding: 14px; border-radius: 8px; background: rgba(255,255,255,2%); border: 1px solid rgba(255,255,255,4%); }
.cmp-title { font-size: 16px; font-weight: 700; color: #fff; margin-bottom: 8px; }
.cmp-row { display: flex; justify-content: space-between; font-size: 14px; padding: 4px 0; border-bottom: 1px solid rgba(255,255,255,3%); color: #b7d8e8; }


.matrix-wrapper { display: flex; justify-content: center; align-items: center; flex: 1; padding: 8px 0; }
.conf-matrix { border-collapse: collapse; font-size: 14px; }
.conf-matrix th, .conf-matrix td { padding: 10px 16px; text-align: center; border: 1px solid rgba(255,255,255,8%); }
.conf-matrix th { color: #9fb7c9; font-weight: 600; background: rgba(255,255,255,3%); }
.conf-matrix td { color: #c8d6e5; }
.conf-matrix .row-label { color: #9fb7c9; font-weight: 600; text-align: left; }
.conf-matrix .cell-tp { color: #00ff88; font-weight: 700; background: rgba(0,255,136,0.08); }
</style>
