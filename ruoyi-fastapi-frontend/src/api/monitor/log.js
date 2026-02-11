import request from '@/utils/request'

// 搜索日志
export function searchLogs(data) {
  return request({
    url: '/monitor/log/search',
    method: 'post',
    data
  })
}

// 获取日志统计信息
export function getLogStats(params) {
  return request({
    url: '/monitor/log/stats',
    method: 'get',
    params
  })
}

// 获取日志级别统计
export function getLogLevelStats(params) {
  return request({
    url: '/monitor/log/level-stats',
    method: 'get',
    params
  })
}

// 获取日志索引列表
export function getLogIndices() {
  return request({
    url: '/monitor/log/indices',
    method: 'get'
  })
}

// 导出日志
export function exportLogs(data, format = 'json') {
  return request({
    url: `/monitor/log/export?format=${format}`,
    method: 'post',
    data,
    responseType: 'blob'  // 重要：设置响应类型为blob，以便处理文件下载
  })
}
