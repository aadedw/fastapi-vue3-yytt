<template>
  <div class="app-container">
    <!-- 搜索条件 -->
    <el-card shadow="never" class="search-card">
      <el-form :model="searchForm" :inline="true" label-width="80px">
        <!-- 日志级别 -->
        <el-form-item label="日志级别">
          <el-select v-model="searchForm.level" multiple placeholder="请选择日志级别" size="small">
            <el-option label="ERROR" value="ERROR" />
            <el-option label="WARNING" value="WARNING" />
            <el-option label="INFO" value="INFO" />
            <el-option label="DEBUG" value="DEBUG" />
            <el-option label="TRACE" value="TRACE" />
          </el-select>
        </el-form-item>

        <!-- 日志分类 -->
        <el-form-item label="日志分类">
          <el-input v-model="searchForm.category" placeholder="请输入日志分类" size="small" />
        </el-form-item>

        <!-- 关键字 -->
        <el-form-item label="关键字">
          <el-input v-model="searchForm.keyword" placeholder="请输入日志关键字" size="small" />
        </el-form-item>

        <!-- 应用名称 -->
        <el-form-item label="应用名称">
          <el-input v-model="searchForm.app_name" placeholder="请输入应用名称" size="small" />
        </el-form-item>

        <!-- 时间范围 -->
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="timeRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DD HH:mm:ss"
            size="small"
            style="width: 300px"
          />
        </el-form-item>

        <!-- 搜索按钮 -->
        <el-form-item>
          <el-button type="primary" icon="Search" @click="handleSearch" size="small">搜索</el-button>
          <el-button icon="RefreshRight" @click="handleReset" size="small">重置</el-button>
          <el-button type="success" icon="Download" @click="handleExport" size="small">导出</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 日志统计 -->
    <el-row :gutter="10" class="stats-row">
      <el-col :span="12">
        <el-card shadow="never">
          <template #header>
            <span>日志级别统计</span>
          </template>
          <div class="chart-container">
            <el-empty v-if="!logLevelStats || logLevelStats.length === 0" description="暂无数据" />
            <el-progress
              v-for="item in logLevelStats"
              :key="item.level"
              :percentage="item.percentage"
              :color="getLevelColor(item.level)"
              :format="(percentage) => `${item.level}: ${item.count} (${percentage}%)`"
              :stroke-width="20"
              style="margin-bottom: 10px"
            />
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card shadow="never">
          <template #header>
            <span>日志数量统计</span>
          </template>
          <div class="chart-container">
            <el-empty v-if="!logStats" description="暂无数据" />
            <div v-else class="stats-info">
              <div class="stats-item">
                <span class="stats-label">总日志数:</span>
                <span class="stats-value">{{ logStats.total }}</span>
              </div>
              <div v-for="(count, level) in logStats.by_level" :key="level" class="stats-item">
                <span class="stats-label" :class="getLevelColorClass(level)">{{ level }}:</span>
                <span class="stats-value">{{ count }}</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 日志列表 -->
    <el-card shadow="never" class="log-list-card">
      <el-table v-loading="loading" :data="logList" border style="width: 100%">
        <el-table-column prop="time" label="时间" min-width="200" />
        <el-table-column prop="level" label="级别" width="100">
          <template #default="scope">
            <span :class="getLevelColorClass(scope.row.level)">{{ scope.row.level }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="分类" width="150" />
        <el-table-column prop="app_name" label="应用" width="150" />
        <el-table-column prop="message" label="日志内容" min-width="300" show-overflow-tooltip>
          <template #default="scope">
            <el-button type="text" @click="showLogDetail(scope.row)">{{ scope.row.message }}</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-if="total > 0"
          :current-page="searchForm.page"
          :page-size="searchForm.page_size"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 日志详情弹窗 -->
    <el-dialog
      v-model="logDetailVisible"
      title="日志详情"
      width="80%"
      top="10vh"
      append-to-body
    >
      <el-descriptions :column="1" border>
        <el-descriptions-item label="时间">{{ logDetail.time }}</el-descriptions-item>
        <el-descriptions-item label="级别"><span :class="getLevelColorClass(logDetail.level)">{{ logDetail.level }}</span></el-descriptions-item>
        <el-descriptions-item label="分类">{{ logDetail.category }}</el-descriptions-item>
        <el-descriptions-item label="应用">{{ logDetail.app_name }}</el-descriptions-item>
        <el-descriptions-item label="环境">{{ logDetail.environment }}</el-descriptions-item>
        <el-descriptions-item label="主机">{{ logDetail.host || '-' }}</el-descriptions-item>
        <el-descriptions-item label="IP">{{ logDetail.ip || '-' }}</el-descriptions-item>
        <el-descriptions-item label="日志内容">{{ logDetail.message }}</el-descriptions-item>
        <el-descriptions-item v-if="logDetail.exception" label="异常信息">{{ logDetail.exception }}</el-descriptions-item>
        <el-descriptions-item v-if="logDetail.stacktrace" label="堆栈跟踪">
          <el-scrollbar style="height: 300px">
            <pre>{{ logDetail.stacktrace }}</pre>
          </el-scrollbar>
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="logDetailVisible = false">关闭</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
// 导入API
import { searchLogs, getLogLevelStats, getLogStats, exportLogs } from '@/api/monitor/log'
const searchForm = reactive({
  level: [],
  category: '',
  keyword: '',
  app_name: '',
  page: 1,
  page_size: 10,
  sort_field: 'time',
  sort_order: 'desc'
})

// 时间范围
const timeRange = ref([])

// 日志列表数据
const logList = ref([])

// 日志统计数据
const logStats = ref(null)

// 日志级别统计数据
const logLevelStats = ref([])

// 总记录数
const total = ref(0)

// 加载状态
const loading = ref(false)

// 日志详情
const logDetailVisible = ref(false)
const logDetail = ref({})

// 计算属性：格式化搜索条件
const formattedSearchForm = computed(() => {
  const params = { ...searchForm }
  
  // 处理时间范围
  if (timeRange.value && timeRange.value.length === 2) {
    params.start_time = timeRange.value[0]
    params.end_time = timeRange.value[1]
  }
  
  return params
})

// 获取日志数据
const getLogData = async () => {
  try {
    loading.value = true
    const response = await searchLogs(formattedSearchForm.value)
    logList.value = response.data.logs
    total.value = response.data.total
  } catch (error) {
    ElMessage.error('获取日志数据失败')
  } finally {
    loading.value = false
  }
}

// 获取日志统计数据
const getLogStatsData = async () => {
  try {
    const params = {}
    if (timeRange.value && timeRange.value.length === 2) {
      params.start_time = timeRange.value[0]
      params.end_time = timeRange.value[1]
    }
    const response = await getLogStats(params)
    logStats.value = response.data
  } catch (error) {
    ElMessage.error('获取日志统计数据失败')
  }
}

// 获取日志级别统计数据
const getLogLevelStatsData = async () => {
  try {
    const params = {}
    if (timeRange.value && timeRange.value.length === 2) {
      params.start_time = timeRange.value[0]
      params.end_time = timeRange.value[1]
    }
    const response = await getLogLevelStats(params)
    logLevelStats.value = response.data
  } catch (error) {
    ElMessage.error('获取日志级别统计数据失败')
  }
}

// 搜索
const handleSearch = () => {
  searchForm.page = 1
  getLogData()
  getLogStatsData()
  getLogLevelStatsData()
}

// 重置
const handleReset = () => {
  searchForm.level = []
  searchForm.category = ''
  searchForm.keyword = ''
  searchForm.app_name = ''
  timeRange.value = []
  searchForm.page = 1
  searchForm.page_size = 10
  getLogData()
  getLogStatsData()
  getLogLevelStatsData()
}

// 分页大小变化
const handleSizeChange = (size) => {
  searchForm.page_size = size
  searchForm.page = 1
  getLogData()
}

// 当前页码变化
const handleCurrentChange = (current) => {
  searchForm.page = current
  getLogData()
}

// 显示日志详情
const showLogDetail = (row) => {
  logDetail.value = { ...row }
  logDetailVisible.value = true
}

// 导出日志
const handleExport = async () => {
  try {
    // 弹出选择导出格式的对话框
    const { value, action } = await ElMessageBox.prompt(
      '请选择导出格式：json 或 csv',
      '导出日志',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputValue: 'json',
        inputValidator: (value) => {
          if (!['json', 'csv'].includes(value.toLowerCase())) {
            return '请输入有效的格式：json 或 csv'
          }
        }
      }
    )

    if (action !== 'confirm') {
      return
    }

    const exportFormat = value.toLowerCase()
    
    // 调用导出API
    const response = await exportLogs(formattedSearchForm.value, exportFormat)
    
    // 创建下载链接
    const blob = new Blob([response.data], {
      type: exportFormat === 'json' ? 'application/json' : 'text/csv'
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    
    // 从响应头中获取文件名
    const contentDisposition = response.headers['content-disposition']
    let filename = 'logs_export.json'
    if (contentDisposition) {
      filename = contentDisposition.split('filename=')[1]?.replace(/"/g, '') || filename
    }
    
    link.download = filename
    document.body.appendChild(link)
    link.click()
    
    // 清理
    setTimeout(() => {
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    }, 100)
    
    ElMessage.success('日志导出成功')
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error('日志导出失败')
    }
  }
}

// 获取日志级别颜色
const getLevelColor = (level) => {
  const colorMap = {
    ERROR: '#F56C6C',
    WARNING: '#E6A23C',
    INFO: '#67C23A',
    DEBUG: '#909399',
    TRACE: '#409EFF'
  }
  return colorMap[level] || '#909399'
}

// 获取日志级别样式类
const getLevelColorClass = (level) => {
  const classMap = {
    ERROR: 'log-level-error',
    WARNING: 'log-level-warning',
    INFO: 'log-level-info',
    DEBUG: 'log-level-debug',
    TRACE: 'log-level-trace'
  }
  return classMap[level] || 'log-level-default'
}

// 初始化
onMounted(() => {
  getLogData()
  getLogStatsData()
  getLogLevelStatsData()
})
</script>

<style scoped>
.app-container {
  padding: 20px;
}

.search-card {
  margin-bottom: 20px;
}

.stats-row {
  margin-bottom: 20px;
}

.chart-container {
  height: 200px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.stats-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.stats-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stats-label {
  font-weight: 500;
}

.stats-value {
  font-size: 18px;
  font-weight: bold;
}

.pagination-container {
  margin-top: 20px;
  text-align: right;
}

/* 日志级别颜色样式 */
.log-level-error {
  color: #F56C6C;
  font-weight: bold;
}

.log-level-warning {
  color: #E6A23C;
  font-weight: bold;
}

.log-level-info {
  color: #67C23A;
  font-weight: bold;
}

.log-level-debug {
  color: #909399;
  font-weight: bold;
}

.log-level-trace {
  color: #409EFF;
  font-weight: bold;
}

.log-level-default {
  color: #909399;
  font-weight: bold;
}
</style>
