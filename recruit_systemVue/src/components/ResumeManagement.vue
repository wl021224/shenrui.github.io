<template>
  <div class="resume-management">
    <div class="page-header">
      <h2></h2>
      <div class="header-actions">
        <el-button type="primary" @click="importResumes">导入简历</el-button>
        <el-button type="success" @click="exportSelected">导出所选</el-button>
      </div>
    </div>

    <!-- 使用统一的简历列表组件 -->
    <div class="resume-list">
      <h2 class="list-title">
        {{ tabTitles[activeTab] }}
        <el-badge 
          v-if="activeTab === '1' && resumeData.length > 0" 
          :value="resumeData.length" 
          class="pending-badge"
        />
      </h2>
      
      <el-table
        v-loading="loading"
        :data="paginatedData"
        style="width: 100%"
        border
        stripe
        highlight-current-row
      >
        <el-table-column prop="userId" label="用户ID" width="120">
          <template #default="scope">
            <div class="name-cell">
              {{ scope.row.userId }}
              <el-tag 
                v-if="scope.row.isRead === 0" 
                size="small" 
                type="danger"
                effect="dark"
              >
                未读
              </el-tag>
              <el-tag 
                v-else 
                size="small" 
                type="info"
                effect="plain"
              >
                已读
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="content" label="应聘职位信息" min-width="200" show-overflow-tooltip>
          <template #default="scope">
            <span>{{ scope.row.content || '暂无职位信息' }}</span>
          </template>
        </el-table-column>
        <el-table-column :prop="timeField" :label="timeLabel" width="180">
          <template #default="scope">
            {{ formatDate(scope.row[timeField]) }}
          </template>
        </el-table-column>
        <el-table-column 
          v-if="activeTab === '3'" 
          prop="feedback" 
          label="拒绝原因"
          min-width="180"
          show-overflow-tooltip
        />
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="scope">
            <div class="button-group">
              <el-button 
                :type="scope.row.isRead === 0 ? 'primary' : 'info'" 
                size="small"
                @click="viewResumeDetail(scope.row)"
              >
                {{ scope.row.isRead === 0 ? '查看详情' : '再次查看' }}
              </el-button>
              <el-button 
                v-if="activeTab === '1'"
                type="success" 
                size="small"
                @click="handleApprove(scope.row)"
              >
                通过
              </el-button>
              <el-button 
                v-if="activeTab === '1'"
                type="danger" 
                size="small"
                @click="showRejectDialog(scope.row)"
              >
                拒绝
            </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-if="resumeData.length > 0"
        v-model:current-page="pagination.currentPage"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="resumeData.length"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        class="pagination"
      />
      <el-empty v-else :description="emptyText" />
    </div>

    <!-- 简历详情对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="简历详情"
      width="70%"
      :before-close="handleDialogClose"
    >
      <div v-if="currentResume" class="resume-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="姓名">{{ currentResume.uname }}</el-descriptions-item>
          <el-descriptions-item label="应聘职位信息">{{ currentResume.content }}</el-descriptions-item>
          
          <!-- 基本信息 -->
          <el-descriptions-item label="性别" v-if="currentResume.resumeDetail?.sex">
            {{ currentResume.resumeDetail.sex === 1 ? '男' : '女' }}
          </el-descriptions-item>
          <el-descriptions-item label="年龄" v-if="currentResume.resumeDetail?.age">
            {{ currentResume.resumeDetail.age }}
          </el-descriptions-item>
          <el-descriptions-item label="现居地" v-if="currentResume.resumeDetail?.currentAddress">
            {{ currentResume.address }}
          </el-descriptions-item>
          <el-descriptions-item label="社会面貌" v-if="currentResume.resumeDetail?.politicalStatus">
            {{ currentResume.politicalStatus }}
          </el-descriptions-item>
          <el-descriptions-item label="联系电话" v-if="currentResume.resumeDetail?.phone">
            {{ currentResume.resumeDetail.phone }}
          </el-descriptions-item>
          <el-descriptions-item label="电子邮箱" v-if="currentResume.resumeDetail?.email">
            {{ currentResume.resumeDetail.email }}
          </el-descriptions-item>
        </el-descriptions>
        <el-descriptions :column="1" border>
          <!-- 教育经历 -->
          <el-descriptions-item label="教育经历"  v-if="currentResume.resumeDetail?.educationExperiences">
            {{ currentResume.education }}
          </el-descriptions-item>
          
          <!-- 技能和详细描述 -->
          <el-descriptions-item label="技能描述" v-if="currentResume.resumeDetail?.professionalSkills">
            {{ currentResume.professionalSkills }}
          </el-descriptions-item>

          <el-descriptions-item label="工作经验" v-if="currentResume.resumeDetail?.workExperiences">
              {{ currentResume.workExperience }}
          </el-descriptions-item>

          <el-descriptions-item label="项目经历" v-if="currentResume.resumeDetail?.projectExperiences">
              {{ currentResume.projectExperience }}
          </el-descriptions-item>

          <el-descriptions-item label="学校荣誉" v-if="currentResume.resumeDetail?.schoolHonors">
              {{ currentResume.schoolHonors }}
          </el-descriptions-item>

          <el-descriptions-item label="自我评价" v-if="currentResume.resumeDetail?.personalEvaluation">
              {{ currentResume.personalEvaluation }}
          </el-descriptions-item>
        </el-descriptions>
        
        <!-- 待处理简历的操作按钮 -->
        <div v-if="activeTab === '1'" class="resume-actions">
          <el-button type="success" @click="handleApprove(currentResume)">通过</el-button>
          <el-button type="danger" @click="showRejectDialog(currentResume)">拒绝</el-button>
            </div>
      </div>
    </el-dialog>

    <!-- 拒绝原因对话框 -->
    <el-dialog
      v-model="rejectDialogVisible"
      title="填写拒绝原因"
      width="40%"
      append-to-body
    >
      <el-form :model="rejectForm">
        <el-form-item label="拒绝原因">
          <el-input
            v-model="rejectForm.reason"
            type="textarea"
            rows="4"
            placeholder="请输入拒绝原因"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="rejectDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleReject(currentResume)">确认</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { useRouter } from 'vue-router'

export default {
  name: 'ResumeManagement',
  props: {
    activeTab: {
      type: String,
      required: true
    },
    hrInfo: {
      type: Object,
      required: true
    }
  },

  setup(props) {
    console.log('ResumeManagement组件初始化，接收到的HR信息:', {
      hrId: props.hrInfo?.hrId,
      companyId: props.hrInfo?.companyId,
      name: props.hrInfo?.name
    })

    // 本地HR信息状态
    const localHrInfo = ref({
      hrId: props.hrInfo?.hrId,
      companyId: props.hrInfo?.companyId,
      name: props.hrInfo?.name
    })

    // 从token中解析HR信息
    const getHrIdFromToken = () => {
      const token = localStorage.getItem('token')
      if (!token) return null
      
      try {
        const parts = token.split('.')
        if (parts.length !== 3) return null
        
        const payload = JSON.parse(atob(parts[1]))
        console.log('Token payload:', payload)
        
        const hrId = payload.claims?.hrId
        console.log('从Token中解析出的HR ID:', hrId)
        return hrId
      } catch (error) {
        console.error('解析token失败:', error)
        return null
      }
    }

    // 验证HR信息
    const validateHrInfo = () => {
      // 首先检查本地状态中的hrId
      if (localHrInfo.value.hrId !== undefined && localHrInfo.value.hrId !== null) {
        return true
      }
      
      // 如果本地状态中没有hrId，尝试从props中获取
      if (props.hrInfo?.hrId !== undefined && props.hrInfo?.hrId !== null) {
        localHrInfo.value.hrId = props.hrInfo.hrId
        return true
      }
      
      // 如果props中也没有hrId，尝试从token中获取
      const hrIdFromToken = getHrIdFromToken()
      if (hrIdFromToken !== null) {
        localHrInfo.value.hrId = hrIdFromToken
        return true
      }
      
      console.error('无法获取有效的HR ID')
      return false
    }

    // 获取当前有效的HR ID
    const getCurrentHrId = () => {
      return localHrInfo.value.hrId ?? props.hrInfo?.hrId ?? getHrIdFromToken()
    }

    // 基础状态
    const loading = ref(false)
    const dialogVisible = ref(false)
    const rejectDialogVisible = ref(false)
    const currentResume = ref(null)
    const rejectForm = ref({ reason: '' })
    const lastLoadTime = ref(0)
    const loadInterval = 30000 // 30秒更新一次
    const router = useRouter() // 添加router实例
    
    // 添加定时器引用
    let refreshTimer = null
    
    // 统一的分页状态
    const pagination = ref({
      currentPage: 1,
      pageSize: 10
    })

    // 简历数据
    const resumeData = ref([])

    // 常量配置
    const tabTitles = {
      '1': '待处理简历',
      '2': '通过简历',
      '3': '拒绝的简历'
    }

    // 计算属性
    const timeField = computed(() => {
      switch(props.activeTab) {
        case '1': return 'submitTime'
        case '2': return 'approveTime'
        case '3': return 'rejectTime'
        default: return 'submitTime'
      }
    })

    const timeLabel = computed(() => {
      switch(props.activeTab) {
        case '1': return '投递时间'
        case '2': return '通过时间'
        case '3': return '拒绝时间'
        default: return '时间'
      }
    })

    const emptyText = computed(() => {
      return `暂无${tabTitles[props.activeTab]}`
    })

    // 分页数据
    const paginatedData = computed(() => {
      const start = (pagination.value.currentPage - 1) * pagination.value.pageSize
      const end = start + pagination.value.pageSize
      return resumeData.value.slice(start, end)
    })

    // 添加日期格式化函数
    const formatDate = (date) => {
      if (!date) return ''
      const d = new Date(date)
      if (isNaN(d.getTime())) return ''
      return d.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    // 检查是否需要重新加载数据
    const shouldReload = () => {
      return Date.now() - lastLoadTime.value > loadInterval
    }

    // 获取token的统一方法
    const getToken = () => {
      const piniaTokenStr = localStorage.getItem('pinia-token');
      if (!piniaTokenStr) {
        return null;
      }
      
      try {
        const piniaToken = JSON.parse(piniaTokenStr);
        return piniaToken.token;
      } catch (e) {
        console.error('解析pinia-token失败:', e);
        return null;
      }
    };

    // 添加缺失的函数：根据tab值获取对应的状态值
    const getStatusByTab = (tab) => {
      switch(tab) {
        case '1': return 0; // 待处理简历
        case '2': return 1; // 通过简历
        case '3': return 2; // 拒绝的简历
        default: return 0;  // 默认返回待处理状态
      }
    };

    // 加载审核记录
    const loadResumes = async () => {
      console.log('=== 开始加载审核记录 ===')
      
      if (!props.hrInfo?.hrId) {
        console.error('HR ID不存在，无法加载数据')
        return
      }
      
      loading.value = true
      
      try {
        // 使用统一方法获取token
        const token = getToken()
        
        if (!token) {
          console.error('Token不存在，请重新登录')
          return
        }
        
        // 获取当前tab对应的状态值
        const status = getStatusByTab(props.activeTab)
        console.log(`正在加载HR ID ${props.hrInfo.hrId} 的审核记录，状态: ${status}`)
        
        // 使用 /api/examine/list 接口获取所有审核记录
        const response = await axios.get('/api/administrator/getAllExamine', {
          headers: {
            'Authorization': token
          }
        })
        
        console.log('审核记录API响应:', response.data)
        
        if (response.data.code === 200 || response.data.code === 1) {
          let data = response.data.data || []
          
          // 确保data是数组
          if (!Array.isArray(data)) {
            data = []
          }
          
          //在前端进行数据过滤
          data = data.filter(item => {
            // 过滤属于当前HR的记录
            const isCurrentHr = item.companyId === props.hrInfo.companyId
            
            // 根据当前tab过滤状态
            const matchesStatus = status === 0 
              ? item.isAgree === 0 || item.isAgree === null || item.isAgree === undefined // 待处理
              : item.isAgree === status // 已通过或已拒绝
            
            return isCurrentHr && matchesStatus
          })
          processAuditData(data)
        } else {
          console.error('获取审核记录失败:', response.data.msg)
          ElMessage.error(response.data.msg || '获取审核记录失败')
        }
      } catch (error) {
        console.error('加载审核记录出错:', error)
        ElMessage.error('加载数据失败: ' + error.message)
      } finally {
        loading.value = false
      }
    }

    // 添加数据处理函数
    const processAuditData = (data) => {
      console.log('处理审核数据:', data)
      
      // 更新上次加载时间
      lastLoadTime.value = Date.now()
      
      // 确保数据是数组
      if (!Array.isArray(data)) {
        resumeData.value = []
        return
      }

      // 处理并转换数据格式
      resumeData.value = data
      .map(item => {
        return {
          examineId: item.id,
          userId: item.userId || item.user_id,
          content: item.content || '暂无职位信息',
          resumeId: item.resumeId || item.resume_id,
          isRead: item.isRead || item.is_read || 0,
          isAgree: item.isAgree || item.is_agree || 0,
          checking: item.checking || 0,
          feedback: item.feedback || '',
          submitTime: item.createTime || item.create_time,
          approveTime: item.updateTime || item.update_time,
          rejectTime: item.updateTime || item.update_time,
          // 保存原始数据，以便后续操作
          rawData: item
        }
      })
      
      console.log('处理后的数据:', resumeData.value)
    }

    // 更新审核状态的函数
    const updateExamineStatus = async (examine, updateData) => {
      const token = localStorage.getItem('token')
      if (!token) return false

      try {
        const response = await axios.put('/api/examine/updateExamine', updateData, {
          headers: {
            'Authorization': token
          }
        })

        console.log('更新状态接口返回:', response.data)
        return response.data.code === 1 // 使用后端的成功状态码 1
      } catch (error) {
        console.error('更新状态失败:', error)
        return false
      }
    }

    // 处理通过申请
    const handleApprove = async (resume) => {
      console.log('点击通过按钮，简历数据:', resume)
      const token = getToken();
      if (!token) {
        handleTokenExpired()
        return
      }

      try {
        if (!props.hrInfo || !props.hrInfo.hrId) {
          ElMessage.warning('HR信息不完整，无法处理审批')
          return
        }

        const updateData = {
          id: resume.examineId,
          isAgree: 1,
          hrId: props.hrInfo.hrId
        }

        console.log('提交审批数据:', updateData)

        const response = await axios.put('/api/examine/updateExamine', updateData, {
          headers: {
            'Authorization': token,
            'Content-Type': 'application/json'
          }
        })

        console.log('通过简历接口返回:', response.data)

        if (response.data.code === 1) {
          ElMessage.success('简历已通过')
          dialogVisible.value = false
          await loadResumes()
        } else {
          ElMessage.error(response.data.msg || '操作失败')
        }
      } catch (error) {
        console.error('审批失败:', error)
        ElMessage.error('审批失败：' + error.message)
      }
    }

    // 处理token过期的函数
    const handleTokenExpired = () => {
      ElMessage.error('登录已过期，请重新登录')
      localStorage.removeItem('token')
      localStorage.removeItem('pinia-token')
      localStorage.removeItem('userInfo')
      
      // 使用已初始化的router实例
      router.push('/login')
    }

    // 事件处理
    const handleSizeChange = (val) => {
      pagination.value.pageSize = val
      loadResumes()
    }
    
    const handleCurrentChange = (val) => {
      pagination.value.currentPage = val
    }

    const viewResumeDetail = async (resume) => {
      console.log('点击查看详情，简历数据:', resume)
      const token = getToken()
      if (!token) {
        console.error('Token不存在')
        handleTokenExpired()
        return
      }

      try {
        // 先更新已读状态
        if (!resume.isRead) {
          const updateData = {
            id: resume.examineId,
            isRead: 1,
            hrId: props.hrInfo.hrId
          }

          console.log('更新已读状态:', updateData)

          const response = await axios.put('/api/examine/updateExamine', updateData, {
            headers: {
              'Authorization': token,
              'Content-Type': 'application/json'
            }
          })

          console.log('更新已读状态接口返回:', response.data)

          if (response.data.code === 1) {
            resume.isRead = 1
          }
        }

        // 获取简历详细信息
        let resumeId = resume.rawData.resumeId;
        console.log('尝试获取简历ID:', resumeId)
        
        if (resumeId) {
          console.log('正在获取简历详细信息, resumeId:', resumeId)
          
          try {
            const resumeResponse = await axios.get('/api/resume/getResumeById', {
              params: { resumeId },
              headers: {
                'Authorization': token
              }
            })
            
            console.log('简历详情接口返回:', resumeResponse.data)
            
            if (resumeResponse.data.code === 1) {
              // 将简历详细信息合并到当前简历对象
              const resumeDetail = resumeResponse.data.data
              
              currentResume.value = {
                ...resume,
                // 添加从简历表获取的详细信息
                address: resumeDetail.currentAddress,
                education: resumeDetail.educationExperiences,
                workExperience: resumeDetail.workExperiences,
                projectExperience: resumeDetail.projectExperiences,
                personalEvaluation: resumeDetail.personalEvaluation,
                uname: resumeDetail.name,
                politicalStatus: resumeDetail.politicalStatus,
                professionalSkills: resumeDetail.professionalSkills,
                schoolHonors: resumeDetail.schoolHonors,
                // 保留原始数据以便在操作时使用
                resumeDetail: resumeDetail
              }
              
              console.log('合并后的简历详情:', currentResume.value)
            } else {
              console.warn('获取简历详情失败:', resumeResponse.data.msg)
              // 如果获取详情失败，仍然显示基本信息
              currentResume.value = resume
            }
          } catch (error) {
            console.error('获取简历详情出错:', error)
            currentResume.value = resume
            ElMessage.warning('获取简历详情失败，显示基本信息')
          }
        } else {
          console.warn('审核记录中没有简历ID，显示基本信息')
          currentResume.value = resume
        }

        dialogVisible.value = true
      } catch (error) {
        console.error('查看简历详情失败:', error)
        if (error.response) {
          console.error('错误响应:', error.response.data)
        }
        ElMessage.error('查看简历详情失败：' + error.message)
      }
    }

    const showRejectDialog = (resume) => {
      console.log('点击拒绝按钮，简历数据:', resume)
      currentResume.value = resume
      rejectForm.value.reason = ''
      rejectDialogVisible.value = true
    }

    const handleReject = async (resume) => {
      console.log('提交拒绝，简历数据:', resume)
      const token = getToken()
      if (!token) {
        console.error('Token不存在')
        handleTokenExpired()
        return
      }

      try {
        if (!props.hrInfo || !props.hrInfo.hrId) {
          console.error('HR信息不完整:', props.hrInfo)
          ElMessage.warning('HR信息不完整，无法处理拒绝')
          return
        }

        if (!rejectForm.value.reason) {
          ElMessage.warning('请填写拒绝原因')
          return
        }

        const updateData = {
          id: resume.examineId,
          isAgree: 2,
          isRead: 0, // 重置为未读，让用户能在消息中心看到
          feedback: rejectForm.value.reason,
          hrId: props.hrInfo.hrId
        }

        console.log('提交拒绝数据:', updateData)

        const response = await axios.put('/api/examine/updateExamine', updateData, {
          headers: {
            'Authorization': token,
            'Content-Type': 'application/json'
          }
        })
        
        console.log('拒绝简历接口返回:', response.data)

        if (response.data.code === 1) {
          ElMessage.success('已拒绝该简历')
          rejectDialogVisible.value = false
          rejectForm.value.reason = ''
          dialogVisible.value = false
          await loadResumes()
        } else {
          ElMessage.error(response.data.msg || '操作失败')
        }
      } catch (error) {
        console.error('拒绝失败:', error)
        if (error.response) {
          console.error('错误响应:', error.response.data)
        }
        ElMessage.error('拒绝失败：' + error.message)
      }
    }

    const handleDialogClose = () => {
      dialogVisible.value = false
      currentResume.value = null
    }

    // 占位功能
    const importResumes = () => ElMessage.info('导入简历功能开发中')
    const exportSelected = () => ElMessage.info('导出简历功能开发中')

    // 监听props变化
    watch(
      () => props.hrInfo,
      (newHrInfo) => {
        if (newHrInfo?.hrId !== undefined && newHrInfo?.hrId !== null) {
          localHrInfo.value.hrId = newHrInfo.hrId
          console.log('HR信息已更新:', localHrInfo.value)
          loadResumes()
        }
      },
      { immediate: true, deep: true }
    )

    // 监听标签变化
    watch(
      () => props.activeTab,
      (newTab) => {
        if (validateHrInfo()) {
          console.log('标签变更，重新加载数据:', newTab)
          pagination.value.currentPage = 1
          loadResumes()
        }
      }
    )

    // 组件挂载时
    onMounted(() => {
      console.log('ResumeManagement组件已挂载')
      if (validateHrInfo()) {
        console.log('启动定时刷新, hrId:', props.hrInfo.hrId)
        refreshTimer = setInterval(() => {
          if (shouldReload()) {
            console.log('执行定时刷新...')
            loadResumes()
          } else {
            console.log('距离上次加载时间不足，跳过刷新')
          }
        }, loadInterval)
      } else {
        console.warn('HR信息无效，不启动定时刷新')
      }
    })

    // 组件卸载时清理定时器
    onUnmounted(() => {
      console.log('组件卸载，清理定时器')
      if (refreshTimer) {
        clearInterval(refreshTimer)
        refreshTimer = null
      }
    })

    return {
      loading,
      dialogVisible,
      rejectDialogVisible,
      currentResume,
      rejectForm,
      pagination,
      resumeData,
      paginatedData,
      tabTitles,
      timeField,
      timeLabel,
      emptyText,
      formatDate,
      viewResumeDetail,
      handleApprove,
      showRejectDialog,
      handleReject,
      handleSizeChange,
      handleCurrentChange,
      importResumes,
      exportSelected,
      handleDialogClose
    }
  }
}
</script>

<style scoped>
.resume-management {
  padding: 24px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  display: none; /* 隐藏顶部导航栏 */
}

.resume-list {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  padding: 24px;
}

.list-title {
  margin: 0 0 24px 0;
  color: #303133;
  font-size: 20px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 12px;
}

.button-group {
  display: flex;
  gap: 8px;
  justify-content: flex-start;
  flex-wrap: nowrap;
}

.button-group .el-button {
  margin: 0;
  min-width: 76px;
}

.name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.name-cell .el-tag {
  margin: 0;
}

.pagination {
  margin-top: 24px;
  display: flex;
  justify-content: center;
}

.pending-badge :deep(.el-badge__content) {
  background-color: #722ed1;
  border: none;
}

/* 美化表格样式 */
:deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-table th) {
  background-color: #f5f7fa;
  color: #606266;
  font-weight: 600;
}

:deep(.el-table--striped .el-table__body tr.el-table__row--striped td) {
  background-color: #fafafa;
}

:deep(.el-table__body tr:hover > td) {
  background-color: #f0f2f5 !important;
}

/* 美化对话框样式 */
:deep(.el-dialog) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-dialog__header) {
  margin: 0;
  padding: 20px 24px;
  border-bottom: 1px solid #f0f0f0;
}

:deep(.el-dialog__body) {
  padding: 24px;
}

:deep(.el-dialog__footer) {
  padding: 16px 24px;
  border-top: 1px solid #f0f0f0;
}

.resume-detail {
  padding: 0;
}

.resume-actions {
  margin-top: 24px;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 美化描述列表样式 */
:deep(.el-descriptions) {
  padding: 16px;
  background-color: #fafafa;
  border-radius: 8px;
}

:deep(.el-descriptions__title) {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
}

:deep(.el-descriptions__label) {
  color: #606266;
  font-weight: 500;
}

:deep(.el-descriptions__content) {
  color: #303133;
}

/* 响应式布局 */
@media screen and (max-width: 768px) {
  .resume-management {
    padding: 16px;
  }

  .resume-list {
    padding: 16px;
  }

  .button-group {
    flex-wrap: wrap;
  }
}
</style>