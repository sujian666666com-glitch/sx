/**
 * 将标准答案字符串解析为 20 题：仅 A–D 有效，不足 20 字符则后续题目视为未配置标准答案。
 * 支持去除空格、中英文逗号、顿号。
 */
export function parseAnswerKey(str, questionCount = 20) {
  const cleaned = String(str || '').replace(/[\s,，、]/g, '').toUpperCase()
  const out = Array(questionCount).fill(null)
  for (let i = 0; i < questionCount; i++) {
    if (i >= cleaned.length) break
    const c = cleaned[i]
    if (['A', 'B', 'C', 'D'].includes(c)) out[i] = c
  }
  return out
}

/**
 * @param {Record<string, string>|null} results 识别结果，键为题号字符串 "1".."20"
 * @param {string} answerKeyStr 标准答案
 * @param {number} pointsPerQuestion 每题分值（>=0）
 */
export function computeScore(results, answerKeyStr, pointsPerQuestion, questionCount = 20) {
  const key = parseAnswerKey(answerKeyStr, questionCount)
  const pts = Number.isFinite(pointsPerQuestion) && pointsPerQuestion >= 0 ? pointsPerQuestion : 0
  const rows = []
  let correctCount = 0
  let gradedCount = 0

  for (let q = 1; q <= questionCount; q++) {
    const k = key[q - 1]
    const r = results ? results[String(q)] : undefined
    if (k === null) {
      rows.push({
        q,
        recognized: r,
        standard: null,
        isCorrect: null,
        points: null,
      })
      continue
    }
    gradedCount++
    const ok = r === k
    if (ok) correctCount++
    rows.push({
      q,
      recognized: r,
      standard: k,
      isCorrect: ok,
      points: ok ? pts : 0,
    })
  }

  return {
    rows,
    correctCount,
    gradedCount,
    totalScore: correctCount * pts,
    maxScore: gradedCount * pts,
  }
}
