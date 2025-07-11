<template>
  <div v-if="hrInfo.checking === 0" class="bind-company-container">
    <div class="page-header">
      <h2>绑定公司</h2>
      <p class="description">请选择您所属的公司，或创建新公司</p>
    </div>

    <el-card class="search-card">
      <div class="header-actions">
        <div class="search-section">
          <el-input
            v-model="searchQuery"
            placeholder="搜索公司名称"
            class="search-input"
            clearable
            @input="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </div>
        <el-button type="primary" @click="showCreateCompanyForm">创建新公司</el-button>
      </div>

      <div class="companies-list" v-loading="loading">
        <template v-if="filteredCompanies.length > 0">
          <el-row :gutter="20">
            <el-col 
              :xs="24" 
              :sm="12" 
              :md="8" 
              v-for="company in paginatedCompanies" 
              :key="company.companyId"
            >
              <div 
                class="company-item"
                :class="{ 'selected': selectedCompany && selectedCompany.companyId === company.companyId }"
                @click="selectCompany(company)"
              >
                <div class="company-info">
                  <h3>{{ company.companyName }}</h3>
                  <div class="company-details">
                    <p>
                      <el-icon><User /></el-icon>
                      <span>规模：{{ company.companySize }}</span>
                    </p>
                    <p>
                      <el-icon><OfficeBuilding /></el-icon>
                      <span>类型：{{ company.companyType }}</span>
                    </p>
                    <p>
                      <el-icon><Location /></el-icon>
                      <span>地址：{{ company.location }}</span>
                    </p>
                  </div>
                </div>
              </div>
            </el-col>
          </el-row>

          <!-- 分页器 -->
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="currentPage"
              v-model:page-size="pageSize"
              :page-sizes="[9, 18, 36, 72]"
              :total="filteredCompanies.length"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
            />
          </div>
        </template>
        <el-empty v-else description="未找到匹配的公司" />
      </div>
    </el-card>

    <el-card v-if="selectedCompany" class="selected-company-card">
      <div class="selected-company-header">
        <h3>已选择公司：{{ selectedCompany.companyName }}</h3>
      </div>
      <div class="selected-company-actions">
        <el-button @click="selectedCompany = null">取消选择</el-button>
        <el-button type="primary" @click="handleBindCompany">确认绑定</el-button>
      </div>
    </el-card>

    <!-- 创建公司对话框 -->
    <el-dialog
      v-model="createCompanyVisible"
      title="创建新公司"
      width="500px"
    >
      <el-form :model="companyForm" label-width="100px">
        <el-form-item label="公司名称" required>
          <el-input v-model="companyForm.companyName" />
        </el-form-item>
        <el-form-item label="公司规模">
          <el-input v-model="companyForm.companySize" />
        </el-form-item>
        <el-form-item label="公司类型">
          <el-input v-model="companyForm.companyType" />
        </el-form-item>
        <el-form-item label="公司地址">
          <el-input v-model="companyForm.location" />
        </el-form-item>
        <el-form-item label="公司描述">
          <el-input type="textarea" v-model="companyForm.description" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="createCompanyVisible = false">取消</el-button>
          <el-button type="primary" @click="registerCompany">确认创建</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
  <div v-else class="company-bound-message">
    <el-result
      icon="success"
      title="公司已绑定"
      sub-title="您已成功绑定公司，可以发布职位了"
    >
      <template #extra>
        <div class="action-buttons">
          <el-button type="primary" @click="goToPostJob">去发布职位</el-button>
          <el-button type="danger" @click="$emit('unbind')">解绑公司</el-button>
        </div>
      </template>
    </el-result>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'
import { User, OfficeBuilding, Location, Document, Search } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'

export default {
  name: 'BindCompany',
  components: {
    User,
    OfficeBuilding,
    Location,
    Document,
    Search
  },
  props: {
    hrInfo: {
      type: Object,
      required: true
    }
  },
  emits: ['bind-success', 'refresh', 'unbind'],
  
  setup(props, { emit }) {
    const router = useRouter()
    const loading = ref(false)
    const companies = ref([])
    const selectedCompany = ref(null)
    const createCompanyVisible = ref(false)
    
    // 新公司表单数据
    const companyForm = ref({
      companyName: '',
      companySize: '',
      companyType: '',
      location: '',
      description: ''
    })

    // 搜索和分页相关的响应式变量
    const searchQuery = ref('')
    const currentPage = ref(1)
    const pageSize = ref(9)

    // 根据搜索条件过滤公司
    const filteredCompanies = computed(() => {
      if (!searchQuery.value) {
        return companies.value
      }
      return companies.value.filter(company => 
        company.companyName.toLowerCase().includes(searchQuery.value.toLowerCase())
      )
    })

    // 获取当前页的公司数据
    const paginatedCompanies = computed(() => {
      const start = (currentPage.value - 1) * pageSize.value
      const end = start + pageSize.value
      return filteredCompanies.value.slice(start, end)
    })

    // 处理搜索
    const handleSearch = () => {
      currentPage.value = 1 // 重置到第一页
    }

    // 处理页码改变
    const handleCurrentChange = (val) => {
      currentPage.value = val
    }

    // 处理每页显示数量改变
    const handleSizeChange = (val) => {
      pageSize.value = val
      currentPage.value = 1 // 重置到第一页
    }

    // 获取所有公司列表
    const loadCompanies = async () => {
      loading.value = true
      try {
        const res = await axios.get('/api/administrator/getAllCompany', {
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        })
        
        console.log('API Response:', res.data)
        
        if (res.data.code === 1) {
          // 数据已经是数组格式，直接使用
          companies.value = res.data.data.map(company => ({
            companyId: company.companyId,
            companyName: company.companyName,
            companySize: company.companySize || '未设置',
            companyType: company.companyType || '未设置',
            location: company.location || '未设置',
            description: company.description || '未设置',
            checking: company.checking,
            picture: company.picture
          }))

          console.log('Processed companies:', companies.value)
        }
      } catch (error) {
        console.error('Load companies error:', error)
        ElMessage.error('加载公司列表失败：' + (error.response?.data?.msg || error.message))
      } finally {
        loading.value = false
      }
    }

    // 注册新公司
    const registerCompany = async () => {
      try {
        // 表单验证
        if (!companyForm.value.companyName) {
          ElMessage.warning('请输入公司名称')
          return
        }

        const res = await axios.post('/api/hr/registerCompany', companyForm.value, {
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        })

        if (res.data.code === 200) {
          ElMessage({
            message: '公司注册成功',
            type: 'success'
          })
          createCompanyVisible.value = false
          // 清空表单
          companyForm.value = {
            companyName: '',
            companySize: '',
            companyType: '',
            location: '',
            description: ''
          }
          await loadCompanies() // 重新加载公司列表
        }
      } catch (error) {
        console.error('Register company error:', error)
        ElMessage.error('注册公司失败：' + (error.response?.data?.msg || error.message))
      }
    }

    // 处理绑定公司
    const handleBindCompany = async () => {
      if (!selectedCompany.value) {
        ElMessage.warning('请先选择要绑定的公司')
        return
      }

      try {
        // 确认绑定
        await ElMessageBox.confirm(
          `确定要绑定公司 "${selectedCompany.value.companyName}" 吗？绑定后将可以发布该公司的职位。`,
          '确认绑定',
          {
            confirmButtonText: '确认绑定',
            cancelButtonText: '取消',
            type: 'warning'
          }
        )

        const requestData = {
          hrId: props.hrInfo.hrId,
          companyId: Number(selectedCompany.value.companyId),
          checking: 1
        }

        console.log('Binding company with data:', requestData)

        // 标记当前操作为绑定公司
        window.__currentOperation = {
          type: 'bindCompany',
          bindingCompany: true
        };

        try {
          // 清除之前可能存在的所有消息
          document.querySelectorAll('.el-message').forEach(el => el.remove());
          
          const res = await axios.put('/api/hr/hrUpdate', requestData, {
            headers: {
              'Authorization': localStorage.getItem('token')
            }
          })

          if (res.data.code === 1) {
            // 删除所有现有消息
            document.querySelectorAll('.el-message').forEach(el => el.remove());
            
            // 直接显示绑定成功消息
            ElMessage({
              message: '绑定成功',
              type: 'success'
            });
            
            // 通知父组件
            emit('bind-success', selectedCompany.value.companyId)
            emit('refresh')
          } else {
            ElMessage.error(res.data.msg || '绑定失败，请重试')
          }
        } finally {
          // 无论成功失败，3秒后重置操作类型
          setTimeout(() => {
            window.__currentOperation = {
              type: null,
              bindingCompany: false
            };
          }, 3000);
        }
      } catch (error) {
        if (error === 'cancel') {
          return
        }
        console.error('Bind company error:', error)
        ElMessage.error('绑定公司失败：' + (error.response?.data?.msg || error.message))
      }
    }

    // 显示创建公司表单
    const showCreateCompanyForm = () => {
      createCompanyVisible.value = true
    }

    // 选择公司
    const selectCompany = (company) => {
      selectedCompany.value = company
      console.log('Selected company:', company)
    }

    // 跳转到发布职位页面
    const goToPostJob = () => {
      router.push('/')
      setTimeout(() => {
        // 使用timeout确保路由已更新，然后通知父组件选择职位管理下的发职位菜单项
        const event = new CustomEvent('navigateToMenu', { 
          detail: { menu: '2-1' } 
        })
        window.dispatchEvent(event)
      }, 100)
    }

    onMounted(() => {
      loadCompanies()
    })

    return {
      loading,
      companies,
      selectedCompany,
      createCompanyVisible,
      companyForm,
      searchQuery,
      currentPage,
      pageSize,
      filteredCompanies,
      paginatedCompanies,
      handleSearch,
      handleCurrentChange,
      handleSizeChange,
      handleBindCompany,
      showCreateCompanyForm,
      registerCompany,
      selectCompany,
      goToPostJob
    }
  }
}
</script>

<style scoped>
.bind-company-container {
  padding: 20px;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0;
  font-size: 24px;
  color: #333;
}

.description {
  margin-top: 8px;
  color: #666;
}

.companies-list {
  margin-top: 20px;
}

.company-item {
  height: 100%;
  padding: 20px;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  margin-bottom: 20px;
  cursor: pointer;
  transition: all 0.3s;
  background-color: white;
  min-height: 180px; /* 设置最小高度 */
}

.company-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #722ed1;
}

.company-item.selected {
  border-color: #722ed1;
  background-color: rgba(114, 46, 209, 0.05);
}

.company-info h3 {
  margin: 0 0 16px 0;
  font-size: 18px;
  color: #333;
  font-weight: 500;
  line-height: 1.4;
}

.company-details {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.company-details p {
  margin: 0;
  display: flex;
  align-items: center;
  color: #666;
  font-size: 14px;
}

.company-details .el-icon {
  margin-right: 8px;
  font-size: 16px;
  color: #722ed1;
}

.selected-company-card {
  margin-top: 20px;
}

.selected-company-header {
  margin-bottom: 20px;
}

.selected-company-header h3 {
  margin: 0;
  color: #333;
  font-size: 18px;
}

.selected-company-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.search-section {
  flex: 1;
  max-width: 300px;
  margin-right: 16px;
}

.search-input {
  width: 100%;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

/* 响应式布局优化 */
@media screen and (max-width: 768px) {
  .header-actions {
    flex-direction: column;
    gap: 16px;
  }

  .search-section {
    max-width: 100%;
    margin-right: 0;
  }

  .el-pagination {
    flex-wrap: wrap;
    justify-content: center;
  }
}

.company-bound-message {
  padding: 40px;
  text-align: center;
}
</style> 