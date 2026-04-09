const IMG_EXT = /\.(jpe?g|png|gif|webp|bmp)$/i

export function stripImageExtension(filename) {
  return String(filename || '').replace(IMG_EXT, '')
}

/**
 * 从 File 得到展示姓名：去掉图片扩展名。
 * 若有 webkitRelativePath（选文件夹时），保留相对路径中的子目录，避免不同子文件夹下同名文件冲突。
 * 例：一班/学生01.jpg → 一班/学生01
 */
export function studentNameFromFile(file) {
  const raw = file.webkitRelativePath || file.name || ''
  const norm = raw.replace(/\\/g, '/')
  const parts = norm.split('/').filter(Boolean)
  if (!parts.length) return ''
  const last = parts.pop()
  const base = stripImageExtension(last)
  if (parts.length) return `${parts.join('/')}/${base}`
  return base
}

export function isImageFile(file) {
  return file && IMG_EXT.test(file.name)
}
