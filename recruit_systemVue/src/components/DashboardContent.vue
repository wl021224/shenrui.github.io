<template>
  <div class="dashboard-content">
    <div class="welcome-section">
      <h2 class="welcome-title">欢迎回来，{{ hrInfo.nickname || hrInfo.name || '用户' }}!</h2>
      <p class="welcome-subtitle">这里是您的工作台，查看最新的动态和任务。</p>
    </div>

    <div class="stats-cards">
      <div class="stats-card" @click="navigateToPositions">
        <div class="stats-card-content">
          <div class="stats-card-title">新职位</div>
          <div class="stats-card-number">{{ newPositionsCount }}</div>
        </div>
        <div class="stats-card-icon positions-icon">
          <el-icon><Document /></el-icon>
        </div>
      </div>
      
      <div class="stats-card" @click="navigateToResumes">
        <div class="stats-card-content">
          <div class="stats-card-title">新简历</div>
          <div class="stats-card-number">{{ newResumesCount }}</div>
        </div>
        <div class="stats-card-icon resumes-icon">
          <el-icon><Files /></el-icon>
        </div>
      </div>
      
      <div class="stats-card" @click="navigateToTasks">
        <div class="stats-card-content">
          <div class="stats-card-title">待办任务</div>
          <div class="stats-card-number">{{ pendingTasksCount }}</div>
        </div>
        <div class="stats-card-icon tasks-icon">
          <el-icon><Calendar /></el-icon>
        </div>
      </div>
    </div>

    <div class="profile-card" @click="showEditDialog">
      <div class="profile-header">
        <h3>个人信息</h3>
      </div>
      <div class="profile-content">
        <div class="profile-item">
          <span class="profile-label">昵称：</span>
          <span class="profile-value">{{ hrInfo.nickname || '未设置' }}</span>
        </div>
        <div class="profile-item">
          <span class="profile-label">手机号：</span>
          <span class="profile-value">{{ hrInfo.phone || '未设置' }}</span>
        </div>
        <div class="profile-item">
          <span class="profile-label">邮箱：</span>
          <span class="profile-value">{{ hrInfo.email || '未设置' }}</span>
        </div>
      </div>
    </div>

    <div class="tasks-section">
      <h3 class="section-title">待办任务</h3>
      <el-table
        :data="pendingTasks"
        style="width: 100%"
        v-loading="loadingTasks"
      >
        <el-table-column prop="title" label="任务" min-width="180" />
        <el-table-column prop="dueDate" label="截止日期" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.dueDate) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="scope">
            <el-button
              size="small"
              @click="completeTask(scope.row)"
            >
              完成
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="pendingTasks.length === 0 && !loadingTasks" description="暂无待办任务" />
    </div>
    <el-dialog 
      v-model="editDialogVisible" 
      title="修改个人信息" 
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="editForm" :rules="formRules" ref="editFormRef" label-width="80px">
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="editForm.nickname" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="editForm.phone" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="editForm.email" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive,onMounted, computed, watch} from 'vue'
import { Document, Files, Calendar } from '@element-plus/icons-vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

export default {
  name: 'DashboardContent',
  components: {
    Document,
    Files,
    Calendar
  },
  props: {
    hrInfo: {
      type: Object,
      required: true
    }
  },
  setup(props) {
    
    // 统计数据 - 初始值设为0
    const newPositionsCount = ref(0)
    const newResumesCount = ref(0)
    const pendingTasksCount = ref(3)
    
    // 个人信息修改相关
    const editDialogVisible = ref(false)
    const editForm = reactive({
      nickname: '',
      phone: '',
      email: ''
    })
    const editFormRef = ref(null)
    
    // 表单验证规则
    const formRules = {
      phone: [
        { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的手机号码', trigger: 'blur' }
      ],
      email: [
        { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
      ]
    }

    // 显示修改对话框
    const showEditDialog = () => {
      editForm.nickname = props.hrInfo.nickname || ''
      editForm.phone = props.hrInfo.phone || ''
      editForm.email = props.hrInfo.email || ''
      editDialogVisible.value = true
    }

    // 提交修改
    const submitEdit = async () => {
      try {
        const valid = await editFormRef.value.validate()
        const hrId=parseInt(props.hrInfo.hrId);
        console.log('提交修改', editForm,hrId)
        if (!valid) return
        const response = await axios.put('/api/hr/hrUpdatexx', {}, {
          params: {
            hrId: parseInt(props.hrInfo.hrId),
            nickname: editForm.nickname,
            phone: editForm.phone,
            email: editForm.email
          },
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        });
        if (response.data.code === 1) {
          ElMessage.success('信息更新成功')
          editDialogVisible.value = false
          window.location.reload();
        }
      } catch (error) {
        ElMessage.error('更新失败：' + (error.response?.data?.message || error.message))
      }
    }

    // 本地HR信息状态
    const localHrInfo = ref({
      hrId: null,
      companyId: null
    })

    // 标记HR信息是否已加载
    const hrInfoLoaded = ref(false)
    
    // 更新本地HR信息
    const updateLocalHrInfo = () => {
      if (props.hrInfo && props.hrInfo.hrId) {
        localHrInfo.value = {
          hrId: props.hrInfo.hrId,
          companyId: props.hrInfo.companyId,
          name: props.hrInfo.name
        }
        hrInfoLoaded.value = true
        console.log('本地HR信息已更新:', localHrInfo.value)
      }
    }
    
    // 待办任务
    const pendingTasks = ref([
      { id: 1, title: '审核新投递简历', dueDate: '2023-10-15' },
      { id: 2, title: '联系候选人', dueDate: '2023-10-16' },
      { id: 3, title: '更新公司信息', dueDate: '2023-10-17' }
    ])
    const loadingTasks = ref(false)
    
    // 加载统计数据
    const loadStatistics = async () => {
      const token = localStorage.getItem('token')
      if (!token || !hrInfoLoaded.value) {
        console.log('等待HR信息加载完成...')
        return
      }
      
      const hrId = localHrInfo.value.hrId
      const companyId = localHrInfo.value.companyId
      
      if (!hrId) {
        console.error('HR ID不存在，无法加载职位数据')
        return
      }
      
      console.log('开始加载HR职位统计，HR ID:', hrId, '公司ID:', companyId)
      
      try {
        // 修改为与JobManagement组件相同的请求方式
        const positionResponse = await axios.get('/api/position', {
          headers: {
            'Authorization': token
          }
        })
        
        if (positionResponse.data.code === 1) {
          const allPositions = positionResponse.data.data || []
          console.log('API返回的原始职位数据:', allPositions)
          
          // 先筛选出当前HR的职位
          const hrPositions = allPositions.filter(pos => 
            pos.hrId === hrId || 
            (pos.hrId === null && pos.companyId === companyId) // 处理hrId为null但属于同公司的情况
          )
          console.log(`获取到HR(ID:${hrId})的职位总数:`, hrPositions.length)
          
          if (hrPositions.length > 0) {
            console.log('职位数据示例:', hrPositions[0])
          }
          
          // 统计status为null的职位数量
          const nullStatusPositions = hrPositions.filter(pos => pos.status === null || pos.status === '(Null)')
          newPositionsCount.value = nullStatusPositions.length
          
          console.log('status为null的职位:', {
            数量: nullStatusPositions.length,
            职位列表: nullStatusPositions.map(p => ({ 
              id: p.id, 
              name: p.title || p.positionName,
              status: p.status
            }))
          })
        } else {
          console.error('获取职位列表失败:', positionResponse.data)
        }
        
        // 获取待处理简历数量
      
        const resumeResponse = await axios.get('/api/administrator/getAllExamine', {
          headers: {
          
            'Authorization': token
          }
        })
        
        if (resumeResponse.data.code === 1) {
          const examines = resumeResponse.data.data || []

          
          // 过滤未读且待处理的简历
          newResumesCount.value = examines.filter(exam => 
            exam.isRead === 0 &&
            exam.companyId === companyId &&
             (exam.isAgree === 0 || exam.isAgree === null || exam.isAgree === undefined)
          ).length
          console.log('获取到未读简历数量:', newResumesCount.value)
        }
      } catch (error) {
        console.error('加载统计数据失败:', error)
      }
    }
    
    // 日期格式化
    const formatDate = (dateString) => {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleDateString('zh-CN')
    }
    
    // 完成任务
    const completeTask = (task) => {
      pendingTasks.value = pendingTasks.value.filter(t => t.id !== task.id)
      pendingTasksCount.value--
      ElMessage.success('任务已完成')
    }
    
    // 导航函数
    const navigateToPositions = () => {
      // 发送导航事件到父组件
      window.dispatchEvent(new CustomEvent('navigateToMenu', {
        detail: { menu: '2-2' } // 职位列表页
      }))
    }
    
    const navigateToResumes = () => {
      // 发送导航事件到父组件
      window.dispatchEvent(new CustomEvent('navigateToMenu', {
        detail: { menu: '3-1' } // 待处理简历页
      }))
    }
    
    const navigateToTasks = () => {
      // 滚动到任务部分
      document.querySelector('.tasks-section').scrollIntoView({ behavior: 'smooth' })
    }
    
    // 监听HR信息变化
    watch(() => props.hrInfo, (newHrInfo) => {
      if (newHrInfo && newHrInfo.hrId) {
        updateLocalHrInfo()
        // 只在HR信息更新后加载统计数据
        loadStatistics()
      }
    }, { immediate: true, deep: true })
    
    // 组件挂载时，仅设置定时器
    onMounted(() => {
      // 设置定时刷新，但只在HR信息加载完成后执行
      const refreshInterval = setInterval(() => {
        if (hrInfoLoaded.value) {
          loadStatistics()
        }
      }, 60000)
      
      // 组件卸载时清除定时器
      return () => {
        clearInterval(refreshInterval)
      }
    })
    
    return {
      editDialogVisible,
      editForm,
      formRules,
      editFormRef,
      showEditDialog,
      submitEdit,
      newPositionsCount,
      newResumesCount,
      pendingTasksCount,
      pendingTasks,
      loadingTasks,
      formatDate,
      completeTask,
      navigateToPositions,
      navigateToResumes,
      navigateToTasks
    }
  }
}
</script>

<style scoped>
.dashboard-content {
  padding: 24px;
}

/* 强制隐藏顶部导航栏 */
:deep(body > header),
:deep(#app > header),
:deep(.app-header),
:deep(.el-header),
:deep(.main-header),
:deep(nav:first-child) {
  display: none !important;
}

/* 强制隐藏导航栏 - 更具体的选择器 */
:deep([class*="nav"]:not(.side-nav):not(.el-menu)),
:deep([class*="header"]:not(.page-header)),
:deep([class*="top"]:not(.top-section)) {
  display: none !important;
}

.welcome-section {
  margin-bottom: 32px;
}

.welcome-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.welcome-subtitle {
  font-size: 14px;
  color: #606266;
  margin: 0;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.stats-card {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  padding: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s;
}

.stats-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 16px 0 rgba(0, 0, 0, 0.1);
}

.stats-card-content {
  display: flex;
  flex-direction: column;
}

.stats-card-title {
  font-size: 16px;
  color: #606266;
  margin-bottom: 12px;
}

.stats-card-number {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.stats-card-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  border-radius: 8px;
  font-size: 22px;
  color: #fff;
}

.positions-icon {
  background-color: #409eff;
}

.resumes-icon {
  background-color: #67c23a;
}

.tasks-icon {
  background-color: #e6a23c;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 16px 0;
}

.tasks-section {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  padding: 24px;
}
.profile-card {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  padding: 24px;
  margin-bottom: 32px;
  cursor: pointer;
  transition: all 0.3s;
}
.profile-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.profile-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.profile-header h3 {
  font-size: 18px;
  color: #303133;
  margin: 0;
}

.profile-item {
  display: flex;
  margin-bottom: 12px;
  font-size: 14px;
}

.profile-label {
  color: #606266;
  width: 80px;
  flex-shrink: 0;
}

.profile-value {
  color: #303133;
  flex-grow: 1;
}
/* 响应式设计 */
@media screen and (max-width: 768px) {
  .dashboard-content {
    padding: 16px;
  }
  
  .stats-cards {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  .profile-card {
    padding: 16px;
  }
}
</style> 