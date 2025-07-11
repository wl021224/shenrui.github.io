<template>
  <div class="application-list">
    <el-table :data="applications" style="width: 100%">
      <el-table-column prop="jobTitle" label="职位名称" min-width="200">
        <template #default="{ row }">
          <router-link :to="`/job/detail?id=${row.jobId}`" class="job-link">
            {{ row.jobTitle }}
          </router-link>
        </template>
      </el-table-column>
      
      <el-table-column prop="company" label="公司名称" width="180" />
      
      <el-table-column prop="applyTime" label="投递时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.applyTime) }}
        </template>
      </el-table-column>
      
      <el-table-column prop="status" label="状态" width="120">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">
            {{ getStatusText(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button 
            link
            type="primary" 
            @click="viewDetail(row)"
          >
            查看详情
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="detailVisible"
      title="申请详情"
      width="50%"
    >
      <div v-if="currentApplication" class="application-detail">
        <div class="detail-section">
          <h4>职位信息</h4>
          <p><strong>职位名称：</strong>{{ currentApplication.jobTitle }}</p>
          <p><strong>公司名称：</strong>{{ currentApplication.company }}</p>
          <p><strong>投递时间：</strong>{{ formatDate(currentApplication.applyTime) }}</p>
          <p><strong>当前状态：</strong>
            <el-tag :type="getStatusType(currentApplication.status)">
              {{ getStatusText(currentApplication.status) }}
            </el-tag>
          </p>
        </div>

        <div class="detail-section" v-if="currentApplication.feedback">
          <h4>反馈信息</h4>
          <p>{{ currentApplication.feedback }}</p>
        </div>

        <div class="detail-section" v-if="currentApplication.interviewInfo">
          <h4>面试信息</h4>
          <p><strong>面试时间：</strong>{{ formatDate(currentApplication.interviewInfo.time) }}</p>
          <p><strong>面试地点：</strong>{{ currentApplication.interviewInfo.location }}</p>
          <p><strong>注意事项：</strong>{{ currentApplication.interviewInfo.notes }}</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { formatDate } from '@/utils/date'

const props = defineProps({
  applications: {
    type: Array,
    required: true
  }
})

const detailVisible = ref(false)
const currentApplication = ref(null)

const getStatusType = (status) => {
  const statusMap = {
    pending: 'info',
    interviewing: 'warning',
    accepted: 'success',
    rejected: 'danger'
  }
  return statusMap[status] || 'info'
}

const getStatusText = (status) => {
  const statusMap = {
    pending: '待处理',
    interviewing: '面试中',
    accepted: '已通过',
    rejected: '未通过'
  }
  return statusMap[status] || '未知'
}

const viewDetail = (application) => {
  currentApplication.value = application
  detailVisible.value = true
}
</script>

<style scoped>
.application-list {
  margin-top: 20px;
}

.job-link {
  color: #409eff;
  text-decoration: none;
}

.job-link:hover {
  text-decoration: underline;
}

.application-detail {
  padding: 20px;
}

.detail-section {
  margin-bottom: 24px;
}

.detail-section h4 {
  margin-bottom: 12px;
  color: #333;
  font-size: 16px;
}

.detail-section p {
  margin: 8px 0;
  color: #666;
}

.detail-section strong {
  color: #333;
  margin-right: 8px;
}
</style> 