<template>
  <div class="editor">
    <div class="editor-layout">
      <div class="editor-form">
        <h2 class="panel-title">注册新模板</h2>
        <p class="hint">上传空白答题卡图片，依次点击每个气泡的中心位置来标注。</p>

        <div class="upload-row">
          <input id="file-template" type="file" accept="image/*" class="sr-only" @change="onImageLoad" />
          <label for="file-template" class="btn btn-primary">选择空白答题卡图片</label>
          <span v-if="fileName" class="file-hint">{{ fileName }}</span>
        </div>

        <template v-if="imgSrc">
          <div class="field-group">
            <label class="field-label" for="tpl-name">模板名称</label>
            <input id="tpl-name" v-model="tplName" class="input-text" placeholder="例如：50题标准版" />
          </div>

          <div class="field-row">
            <div class="field-group">
              <label class="field-label" for="tpl-w">校正宽度</label>
              <input id="tpl-w" v-model.number="warpedWidth" type="number" class="input-num" />
            </div>
            <div class="field-group">
              <label class="field-label" for="tpl-h">校正高度</label>
              <input id="tpl-h" v-model.number="warpedHeight" type="number" class="input-num" />
            </div>
          </div>

          <div class="field-row">
            <div class="field-group">
              <label class="field-label" for="tpl-roi">ROI 大小</label>
              <input id="tpl-roi" v-model.number="roiSize" type="number" class="input-num" />
            </div>
            <div class="field-group">
              <label class="field-label" for="tpl-thr">填涂阈值</label>
              <input id="tpl-thr" v-model.number="threshold" type="number" step="0.05" min="0" max="1" class="input-num" />
            </div>
          </div>

          <div class="field-group">
            <label class="field-label" for="tpl-opts">选项标签（逗号分隔）</label>
            <input id="tpl-opts" v-model="optionsStr" class="input-text" placeholder="A,B,C,D" />
          </div>

          <div class="marker-info">
            <p class="hint">
              已标注 <strong>{{ markers.length }}</strong> 个气泡
              （{{ completedQuestions }} 题 / {{ markers.length > 0 ? Math.ceil(markers.length / optCount) : 0 }} 题进行中）
            </p>
            <p v-if="markers.length > 0" class="hint">
              当前：第 {{ currentQuestion }} 题 {{ currentOptionLabel }}
            </p>
          </div>

          <div class="btn-row">
            <button type="button" class="btn btn-ghost" :disabled="!markers.length" @click="undoMarker">撤销</button>
            <button type="button" class="btn btn-ghost" :disabled="!markers.length" @click="clearMarkers">清空</button>
          </div>

          <button
            type="button"
            class="btn btn-accent btn-block"
            :disabled="completedQuestions === 0 || !tplName.trim() || saving"
            @click="onSave"
          >
            {{ saving ? '保存中…' : '保存模板' }}
          </button>
        </template>
      </div>

      <div class="editor-canvas-wrap" v-if="imgSrc">
        <canvas
          ref="canvasRef"
          class="editor-canvas"
          @click="onCanvasClick"
        />
      </div>
    </div>

    <div v-if="error" class="alert alert-error">{{ error }}</div>
    <div v-if="success" class="alert alert-success">{{ success }}</div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { saveTemplate } from './api.js'

const emit = defineEmits(['saved'])

const canvasRef = ref(null)
const imgSrc = ref(null)
const imgObj = ref(null)
const fileName = ref('')

const tplName = ref('')
const warpedWidth = ref(700)
const warpedHeight = ref(900)
const roiSize = ref(34)
const threshold = ref(0.25)
const optionsStr = ref('A,B,C,D')
const markers = ref([])

const saving = ref(false)
const error = ref('')
const success = ref('')

const optCount = computed(() => {
  return optionsStr.value.split(',').map(s => s.trim()).filter(Boolean).length || 1
})

const completedQuestions = computed(() => {
  return Math.floor(markers.value.length / optCount.value)
})

const currentQuestion = computed(() => {
  return completedQuestions.value + 1
})

const currentOptionLabel = computed(() => {
  const opts = optionsStr.value.split(',').map(s => s.trim()).filter(Boolean)
  const idx = markers.value.length % optCount.value
  return opts[idx] || `选项${idx + 1}`
})

function onImageLoad(e) {
  const file = e.target.files?.[0]
  if (!file) return
  fileName.value = file.name
  const url = URL.createObjectURL(file)
  imgSrc.value = url
  markers.value = []
  error.value = ''
  success.value = ''

  const img = new Image()
  img.onload = () => {
    imgObj.value = img
    nextTick(drawCanvas)
  }
  img.src = url
}

function drawCanvas() {
  const canvas = canvasRef.value
  const img = imgObj.value
  if (!canvas || !img) return

  const ctx = canvas.getContext('2d')
  const maxW = Math.min(800, window.innerWidth - 480)
  const maxH = Math.min(600, window.innerHeight - 220)
  const scale = Math.min(maxW / img.width, maxH / img.height, 1)

  canvas.width = Math.round(img.width * scale)
  canvas.height = Math.round(img.height * scale)
  ctx.drawImage(img, 0, 0, canvas.width, canvas.height)

  const opts = optionsStr.value.split(',').map(s => s.trim()).filter(Boolean)
  const oc = opts.length || 1
  const displayScale = canvas.width / warpedWidth.value

  markers.value.forEach((m, i) => {
    const qNum = Math.floor(i / oc) + 1
    const optIdx = i % oc
    const cx = m.x * displayScale
    const cy = m.y * displayScale
    const r = (roiSize.value / 2) * displayScale

    ctx.beginPath()
    ctx.arc(cx, cy, r, 0, Math.PI * 2)
    ctx.strokeStyle = 'rgba(94, 234, 212, 0.85)'
    ctx.lineWidth = 2
    ctx.stroke()
    ctx.fillStyle = 'rgba(94, 234, 212, 0.1)'
    ctx.fill()

    const label = `${qNum}${opts[optIdx] || optIdx + 1}`
    ctx.fillStyle = 'rgba(94, 234, 212, 0.95)'
    ctx.font = 'bold 11px sans-serif'
    ctx.fillText(label, cx - 8, cy - r - 4)
  })
}

watch([() => optionsStr.value, () => roiSize.value], () => {
  nextTick(drawCanvas)
})

function onCanvasClick(e) {
  if (!imgObj.value) return
  const canvas = canvasRef.value
  const rect = canvas.getBoundingClientRect()
  const scaleX = canvas.width / rect.width
  const scaleY = canvas.height / rect.height
  const cx = (e.clientX - rect.left) * scaleX
  const cy = (e.clientY - rect.top) * scaleY

  const displayScale = canvas.width / warpedWidth.value
  markers.value.push({
    x: Math.round(cx / displayScale),
    y: Math.round(cy / (canvas.height / warpedHeight.value)),
  })
  nextTick(drawCanvas)
}

function undoMarker() {
  markers.value.pop()
  nextTick(drawCanvas)
}

function clearMarkers() {
  markers.value = []
  nextTick(drawCanvas)
}

async function onSave() {
  error.value = ''
  success.value = ''

  const opts = optionsStr.value.split(',').map(s => s.trim()).filter(Boolean)
  const oc = opts.length
  const total = markers.value.length
  const usable = Math.floor(total / oc) * oc

  if (usable === 0) {
    error.value = '请至少标注一题的完整选项'
    return
  }

  const regions = {}
  for (let i = 0; i < usable; i += oc) {
    const qNum = Math.floor(i / oc) + 1
    const half = Math.floor(roiSize.value / 2)
    regions[String(qNum)] = markers.value.slice(i, i + oc).map(m => [
      m.x - half, m.y - half, roiSize.value, roiSize.value,
    ])
  }

  const template = {
    name: tplName.value.trim(),
    warpedWidth: warpedWidth.value,
    warpedHeight: warpedHeight.value,
    roiSize: roiSize.value,
    threshold: threshold.value,
    options: opts,
    questionCount: Object.keys(regions).length,
    regions,
  }

  saving.value = true
  try {
    await saveTemplate(template)
    success.value = `模板「${template.name}」已保存（${template.questionCount} 题）`
    emit('saved')
  } catch (err) {
    error.value = '保存失败：' + (err.response?.data?.error || err.message)
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.editor {
  max-width: 1200px;
}

.editor-layout {
  display: grid;
  grid-template-columns: minmax(260px, 320px) 1fr;
  gap: 24px;
  align-items: start;
}

.editor-form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.editor-canvas-wrap {
  border-radius: var(--radius);
  border: 1px solid var(--border);
  background: var(--bg-panel);
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

.editor-canvas {
  display: block;
  max-width: 100%;
  cursor: crosshair;
}

.upload-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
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

.field-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.input-text {
  width: 100%;
  padding: 8px 10px;
  font-size: 13px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--bg-elevated);
  color: var(--text);
  font-family: inherit;
}

.input-text:focus {
  outline: none;
  border-color: rgba(94, 234, 212, 0.45);
}

.input-num {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--bg-elevated);
  color: var(--text);
  font-size: 14px;
}

.input-num:focus {
  outline: none;
  border-color: rgba(94, 234, 212, 0.45);
}

.btn-row {
  display: flex;
  gap: 8px;
}

.btn-ghost {
  padding: 6px 14px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: transparent;
  color: var(--muted);
  font-family: inherit;
  font-size: 13px;
  cursor: pointer;
}

.btn-ghost:hover:not(:disabled) {
  color: var(--text);
  border-color: rgba(255, 255, 255, 0.2);
}

.btn-ghost:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.alert {
  padding: 12px 14px;
  border-radius: var(--radius);
  margin-top: 16px;
  font-size: 13px;
}

.alert-error {
  background: rgba(248, 113, 113, 0.12);
  border: 1px solid rgba(248, 113, 113, 0.35);
  color: #fecaca;
}

.alert-success {
  background: rgba(74, 222, 128, 0.12);
  border: 1px solid rgba(74, 222, 128, 0.35);
  color: #bbf7d0;
}

@media (max-width: 768px) {
  .editor-layout {
    grid-template-columns: 1fr;
  }
}
</style>
