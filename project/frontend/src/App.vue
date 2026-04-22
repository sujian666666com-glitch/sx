<template>
  <div class="app">
    <header class="top-bar">
      <div class="brand">
        <span class="brand-icon" aria-hidden="true">◆</span>
        <h1>答题卡识别系统</h1>
      </div>
      <nav class="mode-tabs" aria-label="模式切换">
        <button type="button" :class="{ active: mode === 'single' }" @click="mode = 'single'">单张识别</button>
        <button type="button" :class="{ active: mode === 'batch' }" @click="mode = 'batch'">批量扫描</button>
        <button type="button" :class="{ active: mode === 'templates' }" @click="mode = 'templates'">模板管理</button>
      </nav>
    </header>

    <div class="main-grid">
      <aside class="sidebar">
        <section class="panel settings-panel">
          <h2 class="panel-title">阅卷设置</h2>
          <p class="hint">标准答案为题 1～题 20（仅 A–D 计分）。可与逗号、空格混排。</p>
          <label class="field-label" for="answer-key">标准答案</label>
          <textarea
            id="answer-key"
            v-model="answerKey"
            class="input-textarea"
            rows="3"
            placeholder="例如：ABCDABCDABCDABCDABCD"
            spellcheck="false"
          />
          <div class="inline-field">
            <label class="field-label" for="points">每题分值</label>
            <div class="points-wrap">
              <input
                id="points"
                v-model.number="pointsPerQuestion"
                type="number"
                min="0"
                step="0.5"
                class="input-num"
              />
              <span class="suffix">分</span>
            </div>
          </div>
        </section>

        <section v-if="mode !== 'templates'" class="panel">
          <label class="field-label" for="template-select">答题卡模板</label>
          <select id="template-select" v-model="selectedTemplateId" class="input-select">
            <option v-for="t in templates" :key="t.id" :value="t.id">
              {{ t.name }}（{{ t.questionCount }}题）
            </option>
          </select>
        </section>

        <section v-if="mode === 'single'" class="panel action-panel">
          <h2 class="panel-title">单张上传</h2>
          <div class="upload-row">
            <input
              id="file-single"
              type="file"
              accept="image/*"
              class="sr-only"
              @change="onSingleFile"
            />
            <label for="file-single" class="btn btn-primary">选择图片</label>
            <span v-if="singleFileName" class="file-hint">{{ singleFileName }}</span>
          </div>
          <button
            type="button"
            class="btn btn-accent btn-block"
            :disabled="!singleFile || singleLoading"
            @click="runSingle"
          >
            {{ singleLoading ? '识别中…' : '开始识别' }}
          </button>
        </section>

        <section v-else-if="mode === 'batch'" class="panel action-panel">
          <h2 class="panel-title">批量扫描</h2>
          <p class="hint">选择<strong>文件夹</strong>（内含 jpg/png 等）。将按文件名（去扩展名）作为学生姓名并排名。</p>
          <div class="upload-row">
            <input
              id="file-batch"
              ref="batchInputRef"
              type="file"
              class="sr-only"
              webkitdirectory
              directory
              multiple
              @change="onBatchFolder"
            />
            <label for="file-batch" class="btn btn-primary">选择文件夹</label>
            <span v-if="batchFolderLabel" class="file-hint">{{ batchFolderLabel }}</span>
          </div>
          <p v-if="batchFileCount" class="batch-meta">已选 {{ batchFileCount }} 张图片</p>
          <button
            type="button"
            class="btn btn-accent btn-block"
            :disabled="!batchFiles.length || batchRunning"
            @click="runBatch"
          >
            {{ batchRunning ? `识别中 ${batchDone}/${batchTotal}…` : '开始批量识别' }}
          </button>
        </section>

        <section v-if="mode !== 'templates' && hasExportData" class="panel export-panel">
          <div class="panel-title-row">
            <h2 class="panel-title">结果导出</h2>
            <span class="tag muted">{{ mode === 'single' ? '当前识别' : '当前批量结果' }}</span>
          </div>
          <p class="hint">支持 Excel、CSV、PDF。可按需勾选成绩列表、答题详情、错题记录和统计报表。</p>
          <div class="export-options">
            <label v-for="option in exportContentOptions" :key="option.value" class="check-item">
              <input
                :checked="selectedExportTypes.includes(option.value)"
                type="checkbox"
                @change="toggleExportType(option.value)"
              />
              <span>{{ option.label }}</span>
            </label>
          </div>
          <p class="muted small">批量模式会一次性导出当前全部识别结果；失败记录会保留在成绩列表与统计报表中。</p>
          <div class="export-actions">
            <button
              type="button"
              class="btn btn-primary"
              :disabled="!selectedExportTypes.length || exportBusy"
              @click="runExport('xlsx')"
            >
              {{ exportLoading === 'xlsx' ? '导出中…' : '导出 Excel' }}
            </button>
            <button
              type="button"
              class="btn btn-primary"
              :disabled="!selectedExportTypes.length || exportBusy"
              @click="runExport('csv')"
            >
              {{ exportLoading === 'csv' ? '导出中…' : '导出 CSV' }}
            </button>
            <button
              type="button"
              class="btn btn-primary"
              :disabled="!selectedExportTypes.length || exportBusy"
              @click="runExport('pdf')"
            >
              {{ exportLoading === 'pdf' ? '导出中…' : '导出 PDF' }}
            </button>
          </div>
          <div v-if="exportError" class="alert alert-error export-error">{{ exportError }}</div>
          <p v-else-if="exportSuccess" class="success-text">{{ exportSuccess }}</p>
        </section>
      </aside>

      <main class="content">
        <template v-if="mode === 'templates'">
          <div class="template-list" v-if="templates.length">
            <h2 class="content-title">已有模板</h2>
            <div class="table-scroll" style="margin-bottom:24px">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>模板名称</th>
                    <th>题数</th>
                    <th>选项</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="t in templates" :key="t.id">
                    <td class="name-cell">{{ t.name }}</td>
                    <td>{{ t.questionCount }}</td>
                    <td>{{ (t.options || []).join(', ') }}</td>
                    <td>
                      <button
                        v-if="t.id !== 'default_20q'"
                        type="button"
                        class="btn-del"
                        @click="onDeleteTemplate(t.id)"
                      >删除</button>
                      <span v-else class="tag muted">内置</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          <TemplateEditor @saved="loadTemplates" />
        </template>

        <template v-else-if="mode === 'single'">
          <div v-if="singleError" class="alert alert-error">{{ singleError }}</div>
          <div v-if="singlePreview" class="preview-wrap">
            <span class="content-label">预览</span>
            <div class="preview-frame">
              <img :src="singlePreview" alt="预览" />
            </div>
          </div>
          <div v-if="singleResults" class="result-block">
            <div class="content-head">
              <h2 class="content-title">识别结果</h2>
              <div v-if="singleScore.gradedCount > 0" class="score-pills">
                <span class="pill">答对 {{ singleScore.correctCount }} / {{ singleScore.gradedCount }} 题</span>
                <span class="pill pill-strong">总分 {{ singleScore.totalScore }} / {{ singleScore.maxScore }}</span>
              </div>
              <p v-else class="muted">填写标准答案后可显示得分。</p>
            </div>
            <div class="table-scroll">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>题号</th>
                    <th>识别</th>
                    <th>标准</th>
                    <th>判定</th>
                    <th>得分</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="row in singleScore.rows" :key="row.q">
                    <td>{{ row.q }}</td>
                    <td :class="{ unanswered: row.recognized === 'X' }">{{ row.recognized ?? '—' }}</td>
                    <td>{{ row.standard ?? '—' }}</td>
                    <td>
                      <span v-if="row.isCorrect === null" class="tag muted">—</span>
                      <span v-else-if="row.isCorrect" class="tag ok">对</span>
                      <span v-else class="tag bad">错</span>
                    </td>
                    <td>{{ row.points !== null ? row.points : '—' }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          <div v-else-if="!singleLoading" class="empty-state">
            <p>在左侧选择答题卡图片并开始识别</p>
          </div>
        </template>

        <template v-else>
          <div v-if="batchError" class="alert alert-error">{{ batchError }}</div>
          <div v-if="batchRunning" class="progress-bar-wrap">
            <div class="progress-bar" :style="{ width: batchProgressPct + '%' }" />
            <span class="progress-text">{{ batchDone }} / {{ batchTotal }}</span>
          </div>

          <div v-if="!batchRunning && batchRecords.length" class="batch-main">
            <h2 class="content-title">成绩排名</h2>
            <p class="muted small">点击姓名查看该生答题详情。排名仅统计识别成功的记录。</p>
            <div class="table-scroll leaderboard-scroll">
              <table class="data-table leaderboard">
                <thead>
                  <tr>
                    <th class="col-rank">名次</th>
                    <th>姓名</th>
                    <th>总分</th>
                    <th>答对</th>
                    <th>状态</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="(row, idx) in rankedList"
                    :key="row.name + '-' + idx + '-' + row.success"
                    :class="{ clickable: row.success, fail: !row.success }"
                    @click="row.success && openDetail(row)"
                  >
                    <td class="col-rank">{{ row.rank }}</td>
                    <td class="name-cell">{{ row.name }}</td>
                    <td>{{ row.success ? row.totalScore : '—' }}</td>
                    <td>{{ row.success ? row.correctCount + ' / ' + row.gradedCount : '—' }}</td>
                    <td>
                      <span v-if="row.success" class="tag ok">成功</span>
                      <span v-else class="tag bad" :title="row.error">{{ row.errorShort }}</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          <div v-else-if="!batchRunning" class="empty-state">
            <p>选择班级文件夹后，点击「开始批量识别」</p>
            <p class="muted small">测试数据：<code>test_images/class_batches/一班</code> 或 <code>二班</code></p>
          </div>
        </template>
      </main>
    </div>

    <Teleport to="body">
      <div v-if="detailRecord" class="modal-backdrop" @click.self="closeDetail">
        <div class="modal" role="dialog" aria-labelledby="detail-title">
          <header class="modal-head">
            <h2 id="detail-title">{{ detailRecord.name }} · 详情</h2>
            <button type="button" class="btn-close" aria-label="关闭" @click="closeDetail">×</button>
          </header>
          <div v-if="detailRecord.success && detailRecord.scoreInfo" class="modal-body">
            <div class="score-pills">
              <span class="pill">答对 {{ detailRecord.scoreInfo.correctCount }} / {{ detailRecord.scoreInfo.gradedCount }} 题</span>
              <span class="pill pill-strong">总分 {{ detailRecord.scoreInfo.totalScore }} / {{ detailRecord.scoreInfo.maxScore }}</span>
            </div>
            <div class="table-scroll">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>题号</th>
                    <th>识别</th>
                    <th>标准</th>
                    <th>判定</th>
                    <th>得分</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="row in detailRecord.scoreInfo.rows" :key="row.q">
                    <td>{{ row.q }}</td>
                    <td :class="{ unanswered: row.recognized === 'X' }">{{ row.recognized ?? '—' }}</td>
                    <td>{{ row.standard ?? '—' }}</td>
                    <td>
                      <span v-if="row.isCorrect === null" class="tag muted">—</span>
                      <span v-else-if="row.isCorrect" class="tag ok">对</span>
                      <span v-else class="tag bad">错</span>
                    </td>
                    <td>{{ row.points !== null ? row.points : '—' }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { recognizeCard, listTemplates, deleteTemplate } from './api.js'
import { computeScore } from './score.js'
import { studentNameFromFile, isImageFile } from './fileutil.js'
import {
  buildExportSections,
  exportSectionsAsCsv,
  exportSectionsAsExcel,
  exportSectionsAsPdf,
} from './exporters.js'
import TemplateEditor from './TemplateEditor.vue'

const LS_KEY = 'omr_answer_key'
const LS_POINTS = 'omr_points_per_question'
const exportContentOptions = [
  { value: 'summary', label: '成绩列表' },
  { value: 'detail', label: '答题详情' },
  { value: 'wrong', label: '错题记录' },
  { value: 'stats', label: '统计报表' },
]

const mode = ref('single')

const answerKey = ref('')
const pointsPerQuestion = ref(5)

const singleFile = ref(null)
const singleFileName = ref('')
const singlePreview = ref(null)
const singleLoading = ref(false)
const singleResults = ref(null)
const singleError = ref('')

const batchInputRef = ref(null)
const batchFiles = ref([])
const batchFolderLabel = ref('')
const batchRunning = ref(false)
const batchDone = ref(0)
const batchTotal = ref(0)
const batchError = ref('')
const batchRecords = ref([])

const detailRecord = ref(null)

const templates = ref([])
const selectedTemplateId = ref('default_20q')
const selectedExportTypes = ref(exportContentOptions.map((item) => item.value))
const exportLoading = ref('')
const exportError = ref('')
const exportSuccess = ref('')

const currentTemplate = computed(() =>
  templates.value.find(t => t.id === selectedTemplateId.value)
)
const currentQuestionCount = computed(() =>
  currentTemplate.value?.questionCount || 20
)

const singleScore = computed(() =>
  computeScore(singleResults.value, answerKey.value, pointsPerQuestion.value, currentQuestionCount.value)
)

const batchFileCount = computed(() => batchFiles.value.length)

const batchProgressPct = computed(() => {
  if (!batchTotal.value) return 0
  return Math.round((batchDone.value / batchTotal.value) * 100)
})

const hasExportData = computed(() => {
  if (mode.value === 'single') return Boolean(singleResults.value)
  if (mode.value === 'batch') return batchRecords.value.length > 0
  return false
})

const exportBusy = computed(() => Boolean(exportLoading.value))

const rankedList = computed(() => {
  const ok = batchRecords.value.filter((r) => r.success)
  const bad = batchRecords.value.filter((r) => !r.success)
  ok.sort((a, b) => b.totalScore - a.totalScore || a.name.localeCompare(b.name, 'zh'))
  bad.sort((a, b) => a.name.localeCompare(b.name, 'zh'))
  const out = []
  ok.forEach((r, i) => {
    out.push({
      ...r,
      rank: i + 1,
      errorShort: '',
    })
  })
  bad.forEach((r) => {
    const err = r.error || '失败'
    out.push({
      ...r,
      rank: '—',
      errorShort: err.length > 18 ? err.slice(0, 18) + '…' : err,
    })
  })
  return out
})

const exportSections = computed(() => {
  if (!hasExportData.value || !selectedExportTypes.value.length) return []
  return buildExportSections({
    mode: mode.value,
    selectedContentTypes: selectedExportTypes.value,
    singleFileName: singleFileName.value,
    singleScore: singleScore.value,
    rankedList: rankedList.value,
    batchFiles: batchFiles.value,
  })
})

onMounted(() => {
  try {
    const k = localStorage.getItem(LS_KEY)
    const p = localStorage.getItem(LS_POINTS)
    if (k !== null) answerKey.value = k
    if (p !== null) {
      const n = parseFloat(p)
      if (!Number.isNaN(n) && n >= 0) pointsPerQuestion.value = n
    }
  } catch {
    /* ignore */
  }
  loadTemplates()
})

async function loadTemplates() {
  try {
    const res = await listTemplates()
    templates.value = res.data
  } catch {
    /* ignore */
  }
}

async function onDeleteTemplate(id) {
  try {
    await deleteTemplate(id)
    if (selectedTemplateId.value === id) selectedTemplateId.value = 'default_20q'
    await loadTemplates()
  } catch {
    /* ignore */
  }
}

watch([answerKey, pointsPerQuestion], () => {
  try {
    localStorage.setItem(LS_KEY, answerKey.value)
    localStorage.setItem(LS_POINTS, String(pointsPerQuestion.value))
  } catch {
    /* ignore */
  }
})

function onSingleFile(e) {
  const file = e.target.files?.[0]
  if (!file) return
  singleFile.value = file
  singleFileName.value = file.name
  if (singlePreview.value) URL.revokeObjectURL(singlePreview.value)
  singlePreview.value = URL.createObjectURL(file)
  singleResults.value = null
  singleError.value = ''
  exportError.value = ''
  exportSuccess.value = ''
}

async function runSingle() {
  if (!singleFile.value) return
  singleLoading.value = true
  singleError.value = ''
  singleResults.value = null
  try {
    const res = await recognizeCard(singleFile.value, selectedTemplateId.value)
    singleResults.value = res.data.results
  } catch (err) {
    const msg = err.response?.data?.error || err.message
    singleError.value = '识别失败：' + msg
  } finally {
    singleLoading.value = false
  }
}

function onBatchFolder(e) {
  const list = Array.from(e.target.files || []).filter(isImageFile)
  batchFiles.value = list
  batchFolderLabel.value = list.length ? `共 ${list.length} 个文件` : ''
  batchRecords.value = []
  batchError.value = ''
  exportError.value = ''
  exportSuccess.value = ''
  const first = list[0]
  if (first?.webkitRelativePath) {
    const parts = first.webkitRelativePath.split(/[/\\]/)
    if (parts.length > 1) batchFolderLabel.value = parts[0] + ` · ${list.length} 张`
  }
}

async function runBatch() {
  if (!batchFiles.value.length) return
  batchRunning.value = true
  batchError.value = ''
  batchRecords.value = []
  batchDone.value = 0
  batchTotal.value = batchFiles.value.length

  const list = [...batchFiles.value].sort((a, b) =>
    studentNameFromFile(a).localeCompare(studentNameFromFile(b), 'zh'),
  )

  for (let i = 0; i < list.length; i++) {
    const file = list[i]
    const name = studentNameFromFile(file)
    try {
      const res = await recognizeCard(file, selectedTemplateId.value)
      const results = res.data.results
      const scoreInfo = computeScore(results, answerKey.value, pointsPerQuestion.value, currentQuestionCount.value)
      batchRecords.value.push({
        name,
        success: true,
        results,
        scoreInfo,
        error: null,
        totalScore: scoreInfo.totalScore,
        maxScore: scoreInfo.maxScore,
        correctCount: scoreInfo.correctCount,
        gradedCount: scoreInfo.gradedCount,
      })
    } catch (err) {
      const msg = err.response?.data?.error || err.message
      batchRecords.value.push({
        name,
        success: false,
        results: null,
        scoreInfo: null,
        error: String(msg),
        totalScore: 0,
        maxScore: 0,
        correctCount: 0,
        gradedCount: 0,
      })
    }
    batchDone.value = i + 1
  }

  batchRunning.value = false
}

function toggleExportType(value) {
  if (selectedExportTypes.value.includes(value)) {
    selectedExportTypes.value = selectedExportTypes.value.filter((item) => item !== value)
    return
  }
  selectedExportTypes.value = [...selectedExportTypes.value, value]
}

function buildExportFilename(ext) {
  const stamp = new Date().toISOString().slice(0, 19).replace(/[-:T]/g, '')
  const prefix = mode.value === 'single'
    ? `单张识别结果_${singleFileName.value ? singleFileName.value.replace(/\.[^.]+$/, '') : '当前结果'}`
    : `批量识别结果_${batchFolderLabel.value ? batchFolderLabel.value.replace(/[^\w\u4e00-\u9fa5-]+/g, '_') : '当前批次'}`
  return `${prefix}_${stamp}.${ext}`
}

async function runExport(format) {
  if (!selectedExportTypes.value.length) {
    exportError.value = '请至少选择一种导出内容'
    return
  }
  if (!exportSections.value.length) {
    exportError.value = '当前没有可导出的结果'
    return
  }

  exportLoading.value = format
  exportError.value = ''
  exportSuccess.value = ''
  try {
    if (format === 'xlsx') {
      exportSectionsAsExcel(exportSections.value, buildExportFilename('xlsx'))
    } else if (format === 'csv') {
      exportSectionsAsCsv(exportSections.value, buildExportFilename('csv'))
    } else if (format === 'pdf') {
      await exportSectionsAsPdf(exportSections.value, buildExportFilename('pdf'))
    }
    exportSuccess.value = '已开始下载，请检查浏览器下载列表或默认下载目录'
  } catch (err) {
    exportError.value = '导出失败：' + (err?.message || String(err))
  } finally {
    exportLoading.value = ''
  }
}

function openDetail(row) {
  detailRecord.value = row
}

function closeDetail() {
  detailRecord.value = null
}
</script>

<style>
:root {
  --bg-deep: #0c0f14;
  --bg-panel: #121826;
  --bg-elevated: #1a2235;
  --border: rgba(255, 255, 255, 0.08);
  --text: #e8ecf4;
  --muted: #8b95a8;
  --accent: #5eead4;
  --accent-dim: rgba(94, 234, 212, 0.15);
  --primary: #60a5fa;
  --danger: #f87171;
  --success: #4ade80;
  --radius: 12px;
  --font: 'Noto Sans SC', 'DM Sans', system-ui, sans-serif;
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

.app {
  min-height: 100vh;
  min-height: 100dvh;
  background: var(--bg-deep);
  background-image:
    radial-gradient(ellipse 120% 80% at 100% 0%, rgba(94, 234, 212, 0.08), transparent 50%),
    radial-gradient(ellipse 80% 60% at 0% 100%, rgba(96, 165, 250, 0.06), transparent 45%);
  color: var(--text);
  font-family: var(--font);
  font-size: 14px;
}

.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
  padding: 16px 28px;
  border-bottom: 1px solid var(--border);
  background: rgba(18, 24, 38, 0.85);
  backdrop-filter: blur(10px);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-icon {
  color: var(--accent);
  font-size: 20px;
  opacity: 0.9;
}

.top-bar h1 {
  font-size: 1.25rem;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.mode-tabs {
  display: flex;
  gap: 8px;
  padding: 4px;
  background: var(--bg-elevated);
  border-radius: 10px;
  border: 1px solid var(--border);
}

.mode-tabs button {
  padding: 8px 20px;
  border: none;
  border-radius: 8px;
  background: transparent;
  color: var(--muted);
  font-family: inherit;
  font-size: 14px;
  cursor: pointer;
  transition: color 0.15s, background 0.15s;
}

.mode-tabs button:hover {
  color: var(--text);
}

.mode-tabs button.active {
  background: var(--accent-dim);
  color: var(--accent);
  font-weight: 600;
}

.main-grid {
  display: grid;
  grid-template-columns: minmax(300px, 380px) 1fr;
  gap: 0;
  min-height: calc(100vh - 72px);
  min-height: calc(100dvh - 72px);
}

.sidebar {
  padding: 20px 22px 28px;
  border-right: 1px solid var(--border);
  background: rgba(15, 18, 26, 0.5);
  overflow-y: auto;
}

.content {
  padding: 20px 28px 32px;
  overflow: auto;
  min-width: 0;
}

.panel-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.export-panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.export-options {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.check-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.02);
  cursor: pointer;
}

.check-item input {
  accent-color: var(--accent);
}

.export-actions {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.export-actions .btn {
  justify-content: center;
}

.export-error {
  margin-bottom: 0;
}

.success-text {
  color: var(--success);
  font-size: 12px;
}

.panel {
  margin-bottom: 20px;
}

.panel-title {
  font-size: 13px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: var(--muted);
  margin-bottom: 12px;
}

.hint {
  font-size: 12px;
  color: var(--muted);
  line-height: 1.55;
  margin-bottom: 12px;
}

.field-label {
  display: block;
  font-size: 12px;
  color: var(--muted);
  margin-bottom: 6px;
}

.input-textarea {
  width: 100%;
  padding: 10px 12px;
  font-size: 13px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--bg-elevated);
  color: var(--text);
  resize: vertical;
  min-height: 72px;
  font-family: ui-monospace, 'SF Mono', monospace;
}

.input-textarea:focus {
  outline: none;
  border-color: rgba(94, 234, 212, 0.45);
  box-shadow: 0 0 0 3px var(--accent-dim);
}

.inline-field {
  margin-top: 14px;
}

.points-wrap {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.input-num {
  width: 96px;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--bg-elevated);
  color: var(--text);
  font-size: 15px;
}

.input-num:focus {
  outline: none;
  border-color: rgba(94, 234, 212, 0.45);
}

.input-select {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--bg-elevated);
  color: var(--text);
  font-size: 14px;
  font-family: inherit;
  cursor: pointer;
}

.input-select:focus {
  outline: none;
  border-color: rgba(94, 234, 212, 0.45);
}

.btn-del {
  padding: 4px 12px;
  border: 1px solid rgba(248, 113, 113, 0.35);
  border-radius: 6px;
  background: rgba(248, 113, 113, 0.1);
  color: #f87171;
  font-size: 12px;
  font-family: inherit;
  cursor: pointer;
}

.btn-del:hover {
  background: rgba(248, 113, 113, 0.2);
}

.suffix {
  color: var(--muted);
  font-size: 13px;
}

.upload-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  border: 0;
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 10px 18px;
  border: none;
  border-radius: 10px;
  font-family: inherit;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: transform 0.1s, filter 0.15s;
}

.btn:active:not(:disabled) {
  transform: scale(0.98);
}

.btn-primary {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #fff;
}

.btn-primary:hover {
  filter: brightness(1.08);
}

.btn-accent {
  background: linear-gradient(135deg, #2dd4bf, #14b8a6);
  color: #0c1a18;
  font-weight: 600;
}

.btn-accent:hover:not(:disabled) {
  filter: brightness(1.06);
}

.btn-accent:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.btn-block {
  width: 100%;
  margin-top: 4px;
}

.file-hint {
  font-size: 12px;
  color: var(--muted);
  max-width: 100%;
  word-break: break-all;
}

.batch-meta {
  font-size: 12px;
  color: var(--accent);
  margin-bottom: 10px;
}

.content-label {
  display: block;
  font-size: 12px;
  color: var(--muted);
  margin-bottom: 8px;
}

.content-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 12px;
  margin-bottom: 12px;
}

.content-title {
  font-size: 1.1rem;
  font-weight: 600;
}

.score-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.pill {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--muted);
}

.pill-strong {
  color: var(--accent);
  border-color: rgba(94, 234, 212, 0.35);
}

.preview-wrap {
  margin-bottom: 24px;
}

.preview-frame {
  display: inline-block;
  max-width: min(100%, 560px);
  border-radius: var(--radius);
  overflow: hidden;
  border: 1px solid var(--border);
  background: var(--bg-panel);
}

.preview-frame img {
  display: block;
  max-width: 100%;
  max-height: min(42vh, 360px);
  width: auto;
  height: auto;
  object-fit: contain;
}

.result-block {
  margin-top: 8px;
}

.table-scroll {
  overflow: auto;
  border-radius: var(--radius);
  border: 1px solid var(--border);
  margin-top: 12px;
}

.leaderboard-scroll {
  max-height: min(58vh, 520px);
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.data-table th,
.data-table td {
  padding: 10px 12px;
  text-align: center;
  border-bottom: 1px solid var(--border);
}

.data-table th {
  background: var(--bg-elevated);
  color: var(--muted);
  font-weight: 600;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.data-table tbody tr:hover {
  background: rgba(255, 255, 255, 0.03);
}

.data-table .col-rank {
  width: 72px;
  font-variant-numeric: tabular-nums;
  font-family: 'DM Sans', ui-monospace, sans-serif;
}

.leaderboard tr.clickable {
  cursor: pointer;
}

.leaderboard tr.clickable:hover {
  background: var(--accent-dim);
}

.leaderboard tr.fail {
  opacity: 0.85;
}

.name-cell {
  font-weight: 500;
  text-align: left;
  padding-left: 16px !important;
}

.unanswered {
  color: #fbbf24;
  font-weight: 600;
}

.tag {
  font-size: 12px;
  font-weight: 600;
}

.tag.ok {
  color: var(--success);
}

.tag.bad {
  color: var(--danger);
}

.tag.muted {
  color: var(--muted);
  font-weight: 500;
}

.muted {
  color: var(--muted);
  font-size: 13px;
}

.muted.small {
  font-size: 12px;
  margin-top: 6px;
}

.muted code {
  font-size: 11px;
  background: var(--bg-elevated);
  padding: 2px 6px;
  border-radius: 4px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 200px;
  color: var(--muted);
  text-align: center;
  padding: 40px 20px;
}

.alert {
  padding: 12px 14px;
  border-radius: var(--radius);
  margin-bottom: 16px;
  font-size: 13px;
}

.alert-error {
  background: rgba(248, 113, 113, 0.12);
  border: 1px solid rgba(248, 113, 113, 0.35);
  color: #fecaca;
}

.progress-bar-wrap {
  position: relative;
  height: 36px;
  border-radius: 10px;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  margin-bottom: 20px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, #2dd4bf, #60a5fa);
  transition: width 0.2s ease;
}

.progress-text {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.modal-backdrop {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: rgba(5, 8, 14, 0.75);
  backdrop-filter: blur(6px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}

.modal {
  width: 100%;
  max-width: 720px;
  max-height: min(90vh, 720px);
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: 16px;
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.5);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.modal-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
}

.modal-head h2 {
  font-size: 1.05rem;
  font-weight: 600;
}

.btn-close {
  width: 40px;
  height: 40px;
  border: none;
  border-radius: 10px;
  background: transparent;
  color: var(--muted);
  font-size: 24px;
  line-height: 1;
  cursor: pointer;
}

.btn-close:hover {
  color: var(--text);
  background: var(--bg-elevated);
}

.modal-body {
  padding: 16px 20px 24px;
  overflow: auto;
}

@media (max-width: 900px) {
  .main-grid {
    grid-template-columns: 1fr;
  }

  .sidebar {
    border-right: none;
    border-bottom: 1px solid var(--border);
  }

  .export-options,
  .export-actions {
    grid-template-columns: 1fr;
  }
}
</style>
