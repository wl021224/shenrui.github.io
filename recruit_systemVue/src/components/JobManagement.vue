<template>
  <div class="job-management">
    <!-- 发布职位表单 -->
    <div v-if="activeTab === '1'" class="publish-job">
      <el-form :model="jobForm" :rules="rules" ref="jobFormRef">
        <el-form-item label="职位名称" prop="title">
          <el-input v-model="jobForm.title" />
        </el-form-item>
        <el-form-item label="薪资范围" prop="salary">
          <el-input v-model="jobForm.salary" />
        </el-form-item>
        <el-form-item label="工作地点" prop="address">
          <el-input v-model="jobForm.address" />
        </el-form-item>
        <el-form-item label="学历要求" prop="education">
          <el-input v-model="jobForm.education" />
        </el-form-item>
        <el-form-item label="职位描述" prop="description">
          <el-input type="textarea" v-model="jobForm.description" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="submitJob" :disabled="!cuHr.checking">发布职位</el-button>
        </el-form-item>
      </el-form>

      <!-- 在发布职位页面也显示在线职位列表 -->
      <div class="job-list-section">
        <h3>当前在线职位</h3>
        <el-table
          v-loading="loading"
          :data="jobList"
          style="width: 100%"
        >
          <el-table-column prop="title" label="职位名称" />
          <el-table-column prop="salary" label="薪资范围" />
          <el-table-column prop="address" label="工作地点" />
          <el-table-column prop="education" label="学历要求" />
          <el-table-column label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getStatusTagType(scope.row)">
                {{ getStatusText(scope.row) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="上线状态" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.checking === 1 ? 'success' : 'info'">
                {{ scope.row.checking === 1 ? '已上线' : '已下线' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="220">
            <template #default="scope">
              <div class="button-group">
                <el-button 
                  type="primary" 
                  size="small"
                  @click="editJob(scope.row)">
                  编辑
                </el-button>
                <el-button 
                  type="warning" 
                  size="small"
                  @click="toggleJobStatus(scope.row)">
                  下线
                </el-button>
                <el-button 
                  type="danger" 
                  size="small"
                  @click="deleteJob(scope.row.id)">
                  删除
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- 在线职位列表 -->
    <div v-if="activeTab === '2'" class="job-list">
      <el-table
        v-loading="loading"
        :data="jobList"
        style="width: 100%"
      >
        <el-table-column prop="title" label="职位名称" />
        <el-table-column prop="salary" label="薪资范围" />
        <el-table-column prop="address" label="工作地点" />
        <el-table-column prop="education" label="学历要求" />
        <el-table-column label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusTagType(scope.row)">
              {{ getStatusText(scope.row) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="上线状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.checking === 1 ? 'success' : 'info'">
              {{ scope.row.checking === 1 ? '已上线' : '已下线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220">
          <template #default="scope">
            <div class="button-group">
              <el-button 
                type="primary" 
                size="small"
                @click="editJob(scope.row)">
                编辑
              </el-button>
              <el-button 
                type="warning" 
                size="small"
                @click="toggleJobStatus(scope.row)">
                下线
              </el-button>
              <el-button 
                type="danger" 
                size="small"
                @click="deleteJob(scope.row.id)">
                删除
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 已下线职位 -->
    <div v-if="activeTab === '3'" class="offline-jobs">
      <el-table
        v-loading="loading"
        :data="offlineJobList"
        style="width: 100%"
      >
        <el-table-column prop="title" label="职位名称" />
        <el-table-column prop="salary" label="薪资范围" />
        <el-table-column prop="address" label="工作地点" />
        <el-table-column prop="education" label="学历要求" />
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <div class="button-group">
              <el-button 
                type="success" 
                size="small"
                @click="toggleJobStatus(scope.row)">
                上线
              </el-button>
              <el-button 
                type="danger" 
                size="small"
                @click="deleteJob(scope.row.id)">
                删除
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 编辑对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑职位"
      width="50%"
      :before-close="handleClose">
      <el-form 
        ref="editFormRef"
        :model="editForm"
        :rules="rules"
        label-width="100px">
        <el-form-item label="职位名称" prop="title">
          <el-input v-model="editForm.title" />
        </el-form-item>
        <el-form-item label="薪资范围" prop="salary">
          <el-input v-model="editForm.salary" />
        </el-form-item>
        <el-form-item label="工作地点" prop="address">
          <el-input v-model="editForm.address" />
        </el-form-item>
        <el-form-item label="学历要求" prop="education">
          <el-input v-model="editForm.education" />
        </el-form-item>
        <el-form-item label="职位描述" prop="description">
          <el-input 
            type="textarea" 
            v-model="editForm.description"
            :rows="4" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleClose">取消</el-button>
          <el-button type="primary" @click="submitEdit">
            确认
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { useHrStore } from '@/store/hr'
import { watch } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

export default {
  name: 'JobManagement',
  setup() {
    const hrStore = useHrStore()

    // 监听 HR 信息变化
    watch(() => hrStore.hrInfo, (newHrInfo) => {
      console.log('HR信息已更新', newHrInfo)
    }, { deep: true })

    return {
      hrStore
    }
  },
  props: {
    activeTab: {
      type: String,
      required: true
    }
  },
  data() {
    return {
      jobForm: {
        title: '',
        salary: '',
        address: '',
        education: '',
        description: ''
      },
      jobList: [],
      offlineJobList: [],
      pageNum: 1,
      pageSize: 10,
      total: 0,
      editDialogVisible: false,
      editForm: {
        id: null,
        title: '',
        salary: '',
        address: '',
        education: '',
        description: '',
        companyId: null,
        checking: 1
      },
      rules: {
        title: [{ required: true, message: '请输入职位名称', trigger: 'blur' }],
        salary: [{ required: true, message: '请输入薪资范围', trigger: 'blur' }],
        address: [{ required: true, message: '请输入工作地点', trigger: 'blur' }],
        education: [{ required: true, message: '请输入学历要求', trigger: 'blur' }],
        description: [{ required: true, message: '请输入职位描述', trigger: 'blur' }]
      },
      cuHr:'',
      loading: false
    }
  },
  methods: {
    async loadJobs() {
      try {
        const hrResponse = await axios.get('/api/hr/hrInfo', {
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        })
        console.log('=========HR Info response:', hrResponse.data)

        if (hrResponse.data.code === 1) {
          this.cuHr = hrResponse.data.data
          const currentHrInfo = hrResponse.data.data
          const companyId = currentHrInfo.companyId
          console.log('=========HR Info response:', companyId)

          if (!companyId) {
            ElMessage.warning('请先绑定公司')
            this.jobList = []
            this.offlineJobList = []
            this.total = 0
            return
          }

          const response = await axios.get('/api/position/findPositionByCompanyId', {
            params: {
              id: companyId
            },
            headers: {
              'Authorization': localStorage.getItem('token')
            }
          })
          console.log('=========Job List response:', response.data)
          if (response.data.code === 1) {
            const list = response.data.data || []
            
            // 规范化状态值（将字符串转为数字）
            const normalizedList = list.map(job => ({
              ...job,
              status: typeof job.status === 'string' ? parseInt(job.status) : job.status,
              checking: typeof job.checking === 'string' ? parseInt(job.checking) : job.checking
            }))
            
            // 根据checking状态分类职位
            // 在线职位：checking=1（已上线）
            this.jobList = normalizedList.filter(job => 
              job.checking === 1 && !job.isDelete  // 上线的职位
            )
            
            // 已下线职位：checking=0（已下线）
            this.offlineJobList = normalizedList.filter(job => 
              job.checking === 0 && !job.isDelete // 所有下线的职位
            )
            
            if (this.activeTab === '2') {
              this.total = this.jobList.length
            } else if (this.activeTab === '3') {
              this.total = this.offlineJobList.length
            }
          } else {
            ElMessage.error(response.data.msg || '获取职位列表失败')
          }
        }
      } catch (error) {
        console.error('加载职位失败:', error)
        ElMessage.error('加载职位列表失败：' + error.message)
      } finally {
        this.loading = false
      }
    },

    async submitJob() {
      try {
        // 先获取最新的 HR 信息
        const hrResponse = await axios.get('/api/hr/hrInfo', {
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        })

        if (hrResponse.data.code === 1) {
          const currentHrInfo = hrResponse.data.data
          const companyId = currentHrInfo.companyId
          const hrId = currentHrInfo.hr_id

          if (!companyId) {
            ElMessage.warning('请先绑定公司')
            return
          }

          const cData = await axios.get('/api/administrator/getCompanyById', {
            params: {
              id: companyId
            },
            headers: {
              'Authorization': localStorage.getItem('token')
            }
          })
          if (cData.data.code === 1) {
            const company = cData.data.data
            await this.$refs.jobFormRef.validate()
          const jobData = {
            ...this.jobForm,
            companyId: companyId,
            checking: 0,  // 新发布的职位为待审核状态
            status: 0,     // 初始状态
            company: company,
            hiringManager: currentHrInfo.nickname,
            hrId:hrId
          }
          
          console.log('提交的职位数据:', jobData)
          
          const response = await axios.post('/api/position/addPosition', jobData, {
            headers: {
              'Authorization': localStorage.getItem('token')
            }
          })
          
          if (response.data.code === 1) {
            ElMessage({
              message: '职位发布成功，等待管理员审核',
              type: 'success'
            })
            this.jobForm = {
              title: '',
              salary: '',
              address: '',
              education: '',
              description: ''
            }
            await this.loadJobs()
          } else {
            ElMessage.error(response.data.msg || '发布失败')
          }
          }
        }
      } catch (error) {
        console.error('职位发布失败:', error)
        ElMessage.error('职位发布失败：' + error.message)
      }
    },

    async editJob(row) {
      try {
        // 如果是已下线状态，不允许编辑
        if (row.checking === 2) {
          ElMessage.warning('已下线的职位不允许修改，请先上线后再修改')
          return
        }
        
        // 先获取最新的 HR 信息
        const hrResponse = await axios.get('/api/hr/hrInfo', {
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        })

        if (hrResponse.data.code === 1) {
          const currentHrInfo = hrResponse.data.data
          const companyId = currentHrInfo.companyId

          this.editForm = { 
            ...row,
            companyId: companyId  // 使用最新的公司ID
          }
          console.log('编辑的职位数据:', this.editForm)
          this.editDialogVisible = true
        }
      } catch (error) {
        console.error('获取职位信息失败:', error)
        ElMessage.error('获取职位信息失败：' + error.message)
      }
    },

    // 关闭对话框
    handleClose() {
      this.$refs.editFormRef?.resetFields()
      this.editDialogVisible = false
    },

    // 提交编辑
    async submitEdit() {
      try {
        await this.$refs.editFormRef.validate()
        
        // 编辑时设置status为0，表示需要管理员审核
        // checking保持不变
        const updatedPosition = {
          ...this.editForm,
          status: 0,  // 设置为待审核状态
          checking: this.editForm.checking  // 保持原来的上下线状态
        }
        
        console.log('提交编辑的数据:', updatedPosition)

        const response = await axios.put('/api/position/updatePosition', updatedPosition, {
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        })
        
        if (response.data.code === 1) {
          ElMessage({
            message: '职位更新成功，等待管理员审核',
            type: 'success'
          })
          this.handleClose()
          await this.loadJobs()
        } else {
          ElMessage.error(response.data.msg || '更新失败')
        }
      } catch (error) {
        if (error.name === 'ValidationError') {
          ElMessage.warning('请填写完整的表单信息')
        } else {
          console.error('职位更新失败:', error)
          ElMessage.error('职位更新失败：' + error.message)
        }
      }
    },

    async deleteJob(id) {
      try {
        const response = await this.$axios.delete('api/position/deletePosition', {
          params: { id }
        })
        if (response.data.code === 1) {
          ElMessage({
            message: '职位删除成功',
            type: 'success'
          })
          this.loadJobs()
        }
      } catch (error) {
        ElMessage.error('职位删除失败：' + error.message)
      }
    },

    async toggleJobStatus(job) {
      try {
        const hrResponse = await axios.get('/api/hr/hrInfo', {
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        })

        if (hrResponse.data.code === 1) {
          const currentHrInfo = hrResponse.data.data
          const companyId = currentHrInfo.companyId

          let updatedJob;
          
          if(job.checking === 1) {
            // 如果职位当前是上线状态，则下线
            updatedJob = {
              ...job,
              companyId: companyId,
              checking: 0,  // 下线状态
              // status不变，保持原有审核状态
              status: typeof job.status === 'string' ? parseInt(job.status) : job.status
            }
            ElMessage({
              message: '职位已下线',
              type: 'success'
            })
          } else if(job.checking === 0) {
            // 如果职位当前是下线状态，则上线
            updatedJob = {
              ...job,
              companyId: companyId,
              checking: 1,  // 上线状态
              status: typeof job.status === 'string' ? parseInt(job.status) : job.status  // 保持原有审核状态
            }
            ElMessage({
              message: '职位已上线',
              type: 'success'
            })
          } else {
            // 处理其他状态的职位
            ElMessage.warning('该职位无法更改状态')
            return
          }
          
          console.log('更新的职位数据:', updatedJob)

          const response = await axios.put('/api/position/updatePosition', updatedJob, {
            headers: {
              'Authorization': localStorage.getItem('token')
            }
          })

          if (response.data.code === 1) {
            await this.loadJobs()
          } else {
            ElMessage.error(response.data.msg || '更新失败')
          }
        }
      } catch (error) {
        console.error('更新职位状态失败:', error)
        ElMessage.error('更新职位状态失败：' + error.message)
      }
    },

    // 根据职位状态获取标签类型
    getStatusTagType(job) {
      // Convert string status to number if needed
      const status = typeof job.status === 'string' ? parseInt(job.status) : job.status
      if (status === 1) return 'success'
      if (status === 2) return 'danger'
      return 'warning'
    },
    
    // 根据职位状态获取状态文本
    getStatusText(job) {
      // Convert string status to number if needed
      const status = typeof job.status === 'string' ? parseInt(job.status) : job.status
      if (status === 1) return '已通过'
      if (status === 2) return '已拒绝'
      return '待审核'
    },

    // 获取职位列表时根据不同角色显示不同的职位
    async loadPositions() {
      try {
        const token = localStorage.getItem('token')
        const response = await axios.get('/api/position', {
          headers: { 'Authorization': token }
        })
        
        if (response.data.code === 1) {
          // 获取所有职位
          const allPositions = response.data.data || []
          
          // 规范化状态值（将字符串转为数字）
          const normalizedPositions = allPositions.map(position => ({
            ...position,
            status: typeof position.status === 'string' ? parseInt(position.status) : position.status,
            checking: typeof position.checking === 'string' ? parseInt(position.checking) : position.checking
          }))
          
          // 根据当前标签页筛选职位
          this.positions = normalizedPositions.filter(position => {
            if (this.activeTab === '1') { // 发布职位页面
              return !position.isDelete
            } else if (this.activeTab === '2') { // 在线职位
              return position.checking === 1 && !position.isDelete
            } else if (this.activeTab === '3') { // 已下线职位
              return position.checking === 0 && !position.isDelete
            }
            return false
          })
          
          // 检查是否有过期职位并自动下线
          this.checkExpiredPositions()
        }
      } catch (error) {
        console.error('Load positions error:', error)
        ElMessage.error('加载职位列表失败：' + error.message)
      }
    },
    
    // 检查过期职位并自动下线
    checkExpiredPositions() {
      const now = new Date()
      const expiredPositions = []
      
      this.positions.forEach(position => {
        if (position.timeFrame && position.status === 1) {
          const deadline = new Date(position.timeFrame)
          if (deadline < now) {
            expiredPositions.push(position)
            this.setPositionOffline(position)
          }
        }
      })
      
      if (expiredPositions.length > 0) {
        ElMessage.warning(`${expiredPositions.length}个职位已过期并自动下线`)
      }
    },
    
    // 设置职位上线
    async setPositionOnline(position) {
      try {
        const token = localStorage.getItem('token')
        const updatedPosition = { 
          ...position, 
          checking: 1,  // 上线状态
          status: position.status // 保持原有审核状态
        }
        
        const response = await axios.put('/api/position/updatePosition', updatedPosition, {
          headers: { 'Authorization': token }
        })
        
        if (response.data.code === 1) {
          ElMessage.success('职位已上线')
          await this.loadJobs()
        } else {
          ElMessage.error(response.data.msg || '操作失败')
        }
      } catch (error) {
        console.error('设置职位上线失败:', error)
        ElMessage.error('操作失败: ' + error.message)
      }
    },
    
    // 设置职位下线
    async setPositionOffline(position) {
      try {
        const token = localStorage.getItem('token')
        const updatedPosition = { 
          ...position, 
          checking: 0  // 下线状态
        }
        
        const response = await axios.put('/api/position/updatePosition', updatedPosition, {
          headers: { 'Authorization': token }
        })
        
        if (response.data.code === 1) {
          ElMessage.success('职位已下线')
          await this.loadJobs()
        } else {
          ElMessage.error(response.data.msg || '操作失败')
        }
      } catch (error) {
        console.error('设置职位下线失败:', error)
        ElMessage.error('操作失败: ' + error.message)
      }
    },
  },
  watch: {
    activeTab: {
      immediate: true,
      handler() {
        this.loadJobs()
      }
    },
    // 监听公司ID变化
    'hrStore.hrInfo.companyId': {
      handler(newCompanyId) {
        if (newCompanyId) {
          this.loadJobs()
        }
      }
    }
  }
}
</script>

<style scoped>
.job-management {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
}

/* 按钮组样式 */
.button-group {
  display: flex;
  gap: 8px;  /* 按钮之间的间距 */
  justify-content: center;  /* 居中对齐 */
}

/* 表格样式 */
.el-table {
  margin-top: 20px;
  border-radius: 4px;
  overflow: hidden;
}

/* 分页样式 */
.el-pagination {
  margin-top: 20px;
  text-align: right;
  padding: 10px 0;
}

/* 按钮悬停效果 */
.el-button {
  transition: all 0.3s ease;
}

.el-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

/* 表格行悬停效果 */
.el-table__row:hover {
  background-color: #f5f7fa !important;
}

/* 表格头部样式 */
.el-table th {
  background-color: #f5f7fa !important;
  color: #606266;
  font-weight: bold;
}

/* 表格单元格内容垂直居中 */
.el-table .cell {
  display: flex;
  align-items: center;
  height: 40px;
}

/* 对话框样式 */
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 20px;
}

:deep(.el-dialog) {
  border-radius: 8px;
}

:deep(.el-dialog__header) {
  margin-right: 0;
  padding: 20px;
  border-bottom: 1px solid #dcdfe6;
}

:deep(.el-dialog__body) {
  padding: 20px;
}

:deep(.el-dialog__footer) {
  padding: 10px 20px 20px;
  border-top: 1px solid #dcdfe6;
}

:deep(.el-form-item) {
  margin-bottom: 20px;
}

:deep(.el-input__wrapper) {
  box-shadow: none;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
}

:deep(.el-input__wrapper:hover) {
  border-color: #409eff;
}

:deep(.el-textarea__inner) {
  min-height: 120px !important;
}
</style> 