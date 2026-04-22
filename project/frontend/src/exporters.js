import * as XLSX from 'xlsx'
import { jsPDF } from 'jspdf'
import html2canvas from 'html2canvas'
import { stripImageExtension } from './fileutil.js'

function formatOptionLabel(value) {
  return value == null ? '未配置' : value
}

function formatJudgeLabel(value) {
  if (value === null) return '未评分'
  return value ? '正确' : '错误'
}

function formatNumber(value, digits = 2) {
  if (!Number.isFinite(value)) return '0'
  const rounded = Number(value.toFixed(digits))
  return Number.isInteger(rounded) ? String(rounded) : String(rounded)
}

function escapeCsvCell(value) {
  const text = String(value ?? '')
  if (/[",\n]/.test(text)) {
    return `"${text.replace(/"/g, '""')}"`
  }
  return text
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

function buildSingleSummaryRow({ singleFileName, singleScore }) {
  return [{
    姓名: stripImageExtension(singleFileName || '') || '当前答题卡',
    总分: singleScore.totalScore,
    满分: singleScore.maxScore,
    答对题数: singleScore.correctCount,
    已评分题数: singleScore.gradedCount,
    状态: '成功',
  }]
}

function buildBatchSummaryRows({ rankedList }) {
  return rankedList.map((row) => ({
    名次: row.rank,
    姓名: row.name,
    总分: row.success ? row.totalScore : '',
    满分: row.success ? row.maxScore : '',
    答对题数: row.success ? row.correctCount : '',
    已评分题数: row.success ? row.gradedCount : '',
    状态: row.success ? '成功' : '失败',
    错误信息: row.success ? '' : (row.error || ''),
  }))
}

function buildDetailRows({ mode, singleFileName, singleScore, rankedList }) {
  if (mode === 'single') {
    const name = stripImageExtension(singleFileName || '') || '当前答题卡'
    return singleScore.rows.map((row) => ({
      姓名: name,
      题号: row.q,
      识别答案: formatOptionLabel(row.recognized),
      标准答案: formatOptionLabel(row.standard),
      判定: formatJudgeLabel(row.isCorrect),
      得分: row.points ?? '',
    }))
  }

  const rows = []
  rankedList.forEach((record) => {
    if (!record.success || !record.scoreInfo) return
    record.scoreInfo.rows.forEach((row) => {
      rows.push({
        姓名: record.name,
        题号: row.q,
        识别答案: formatOptionLabel(row.recognized),
        标准答案: formatOptionLabel(row.standard),
        判定: formatJudgeLabel(row.isCorrect),
        得分: row.points ?? '',
      })
    })
  })
  return rows
}

function buildWrongRows({ mode, singleFileName, singleScore, rankedList }) {
  const detailRows = buildDetailRows({ mode, singleFileName, singleScore, rankedList })
  return detailRows.filter((row) => row.判定 === '错误')
}

function buildStatsRows({ mode, singleScore, rankedList, batchFiles }) {
  if (mode === 'single') {
    const wrongCount = singleScore.rows.filter((row) => row.isCorrect === false).length
    const unansweredCount = singleScore.rows.filter((row) => row.recognized === 'X').length
    return [
      { 指标: '导出范围', 值: '单张识别结果' },
      { 指标: '总分', 值: singleScore.totalScore },
      { 指标: '满分', 值: singleScore.maxScore },
      { 指标: '答对题数', 值: singleScore.correctCount },
      { 指标: '已评分题数', 值: singleScore.gradedCount },
      { 指标: '错题数', 值: wrongCount },
      { 指标: '未作答题数', 值: unansweredCount },
    ]
  }

  const successRows = rankedList.filter((row) => row.success)
  const totalSelected = batchFiles.length
  const successCount = successRows.length
  const failedCount = rankedList.length - successCount
  const scores = successRows.map((row) => row.totalScore)
  const avg = scores.length ? scores.reduce((sum, cur) => sum + cur, 0) / scores.length : 0
  const max = scores.length ? Math.max(...scores) : 0
  const min = scores.length ? Math.min(...scores) : 0
  const passCount = successRows.filter((row) => row.maxScore > 0 && row.totalScore >= row.maxScore * 0.6).length
  return [
    { 指标: '导出范围', 值: '批量识别结果' },
    { 指标: '已选文件数', 值: totalSelected },
    { 指标: '成功人数', 值: successCount },
    { 指标: '失败人数', 值: failedCount },
    { 指标: '平均分', 值: formatNumber(avg) },
    { 指标: '最高分', 值: max },
    { 指标: '最低分', 值: min },
    { 指标: '及格人数', 值: passCount },
    { 指标: '优秀人数(90%及以上)', 值: successRows.filter((row) => row.maxScore > 0 && row.totalScore >= row.maxScore * 0.9).length },
  ]
}

function toSection(title, rows) {
  if (!rows.length) {
    return {
      title,
      columns: ['提示'],
      rows: [{ 提示: '当前没有可导出的数据' }],
    }
  }
  return {
    title,
    columns: Object.keys(rows[0]),
    rows,
  }
}

export function buildExportSections(payload) {
  const {
    mode,
    selectedContentTypes,
  } = payload
  const sections = []

  if (selectedContentTypes.includes('summary')) {
    sections.push(
      toSection(
        '成绩列表',
        mode === 'single'
          ? buildSingleSummaryRow(payload)
          : buildBatchSummaryRows(payload),
      ),
    )
  }

  if (selectedContentTypes.includes('detail')) {
    sections.push(toSection('答题详情', buildDetailRows(payload)))
  }

  if (selectedContentTypes.includes('wrong')) {
    sections.push(toSection('错题记录', buildWrongRows(payload)))
  }

  if (selectedContentTypes.includes('stats')) {
    sections.push(toSection('统计报表', buildStatsRows(payload)))
  }

  return sections
}

export function exportSectionsAsExcel(sections, filename) {
  const workbook = XLSX.utils.book_new()
  sections.forEach((section, index) => {
    const sheetRows = [
      section.columns,
      ...section.rows.map((row) => section.columns.map((column) => row[column] ?? '')),
    ]
    const sheet = XLSX.utils.aoa_to_sheet(sheetRows)
    const sheetName = `${index + 1}-${section.title}`.slice(0, 31)
    XLSX.utils.book_append_sheet(workbook, sheet, sheetName)
  })
  XLSX.writeFile(workbook, filename)
}

export function exportSectionsAsCsv(sections, filename) {
  const lines = []
  sections.forEach((section, index) => {
    if (index > 0) lines.push('')
    lines.push(escapeCsvCell(section.title))
    lines.push(section.columns.map(escapeCsvCell).join(','))
    section.rows.forEach((row) => {
      lines.push(section.columns.map((column) => escapeCsvCell(row[column] ?? '')).join(','))
    })
  })
  const blob = new Blob([`\uFEFF${lines.join('\n')}`], { type: 'text/csv;charset=utf-8;' })
  downloadBlob(blob, filename)
}

function createPdfSectionNode(section) {
  const wrapper = document.createElement('div')
  wrapper.style.width = '1120px'
  wrapper.style.padding = '24px'
  wrapper.style.background = '#ffffff'
  wrapper.style.color = '#0f172a'
  wrapper.style.fontFamily = '"PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif'

  const title = document.createElement('h2')
  title.textContent = section.title
  title.style.margin = '0 0 16px'
  title.style.fontSize = '24px'
  title.style.fontWeight = '700'
  wrapper.appendChild(title)

  const table = document.createElement('table')
  table.style.width = '100%'
  table.style.borderCollapse = 'collapse'
  table.style.fontSize = '14px'

  const thead = document.createElement('thead')
  const headRow = document.createElement('tr')
  section.columns.forEach((column) => {
    const th = document.createElement('th')
    th.textContent = column
    th.style.border = '1px solid #cbd5e1'
    th.style.padding = '10px 12px'
    th.style.background = '#e2e8f0'
    th.style.fontWeight = '700'
    headRow.appendChild(th)
  })
  thead.appendChild(headRow)
  table.appendChild(thead)

  const tbody = document.createElement('tbody')
  section.rows.forEach((row) => {
    const tr = document.createElement('tr')
    section.columns.forEach((column) => {
      const td = document.createElement('td')
      td.textContent = String(row[column] ?? '')
      td.style.border = '1px solid #cbd5e1'
      td.style.padding = '8px 12px'
      td.style.verticalAlign = 'top'
      tr.appendChild(td)
    })
    tbody.appendChild(tr)
  })
  table.appendChild(tbody)
  wrapper.appendChild(table)
  return wrapper
}

async function renderSectionCanvas(section) {
  const mount = document.createElement('div')
  mount.style.position = 'fixed'
  mount.style.left = '-20000px'
  mount.style.top = '0'
  mount.style.zIndex = '-1'
  mount.style.pointerEvents = 'none'

  const sectionNode = createPdfSectionNode(section)
  mount.appendChild(sectionNode)
  document.body.appendChild(mount)

  await document.fonts?.ready
  const canvas = await html2canvas(sectionNode, {
    scale: 2,
    backgroundColor: '#ffffff',
    useCORS: true,
  })
  mount.remove()
  return canvas
}

export async function exportSectionsAsPdf(sections, filename) {
  const doc = new jsPDF({
    orientation: 'landscape',
    unit: 'mm',
    format: 'a4',
  })

  for (let sectionIndex = 0; sectionIndex < sections.length; sectionIndex++) {
    const section = sections[sectionIndex]
    const canvas = await renderSectionCanvas(section)
    const imageData = canvas.toDataURL('image/png')
    const pageWidth = doc.internal.pageSize.getWidth()
    const pageHeight = doc.internal.pageSize.getHeight()
    const imageWidth = pageWidth - 12
    const imageHeight = canvas.height * imageWidth / canvas.width
    let renderedHeight = imageHeight
    let positionY = 6

    if (sectionIndex > 0) doc.addPage()
    doc.addImage(imageData, 'PNG', 6, positionY, imageWidth, imageHeight, undefined, 'FAST')
    renderedHeight -= pageHeight - 12

    while (renderedHeight > 0) {
      positionY = renderedHeight - imageHeight + 6
      doc.addPage()
      doc.addImage(imageData, 'PNG', 6, positionY, imageWidth, imageHeight, undefined, 'FAST')
      renderedHeight -= pageHeight - 12
    }
  }

  doc.save(filename)
}
