<template>
  <div class="layout-container">
    <el-container v-loading="loading">
      <!-- 左侧导航栏 -->
      <el-aside width="240px" class="side-nav" :class="{ collapsed: isCollapse }">
        <div class="company-logo">
          <img :src="hrInfo.companyLogo || '/default-company-logo.png'" alt="公司logo" class="logo-img">
          <div class="welcome-info">
            <h3 class="company-name">{{ hrInfo.company || '未设置公司' }}</h3>
            <p class="welcome-text">欢迎回来，{{ hrInfo.nickname || '用户' }}</p>
          </div>
        </div>
        
        <el-menu
          :default-active="activeMenu"
          class="nav-menu"
          :collapse="isCollapse"
          background-color="#001529"
          text-color="#8c8c8c"
          active-text-color="#fff"
          @select="handleMenuSelect"
        >
          <!-- 工作台 -->
          <el-menu-item index="1">
            <el-icon><Monitor /></el-icon>
            <span>工作台</span>
          </el-menu-item>

          <!-- 职位管理 - 只有绑定公司后才显示发职位 -->
          <el-sub-menu index="2">
            <template #title>
              <el-icon><Document /></el-icon>
              <span>职位管理</span>
            </template>
            <el-menu-item 
              index="2-1" 
              v-if="hrInfo.checking === 1"
            >
              发职位
              <el-tooltip 
                content="发布或修改职位后需要等待管理员审核通过" 
                placement="right"
              >
                <el-icon class="ml-2"><InfoFilled /></el-icon>
              </el-tooltip>
            </el-menu-item>
            <el-menu-item index="2-2">职位列表</el-menu-item>
            <el-menu-item index="2-3">已下线职位</el-menu-item>
          </el-sub-menu>

          <!-- 简历管理菜单项改为待处理简历、通过简历和拒绝的简历 -->
          <el-sub-menu index="3">
            <template #title>
              <el-icon><Files /></el-icon>
              <span>简历管理</span>
            </template>
            <el-menu-item index="3-1">
              待处理简历
              
              <el-badge 
                v-if="hrInfo.newResumes > 0" 
                :value="hrInfo.newResumes" 
                class="resume-badge" 
              />
            </el-menu-item>


            <el-menu-item index="3-2">通过简历</el-menu-item>
            <el-menu-item index="3-3">拒绝的简历</el-menu-item>
          </el-sub-menu>

          <!-- 只有未绑定公司时显示绑定公司选项 -->
          <el-menu-item 
            index="6" 
            v-if="hrInfo.checking === 0"
          >
            <el-icon><OfficeBuilding /></el-icon>
            <span>绑定公司</span>
          </el-menu-item>

          <el-menu-item 
            index="6" 
            v-if="hrInfo.checking === 1 && hrInfo.companyId"
          >
            <el-icon><OfficeBuilding /></el-icon>
            <span>解绑公司</span>
          </el-menu-item>
        </el-menu>
        <!-- 添加登出按钮 -->
        <div class="logout-container">
          <el-button 
            type="danger" 
            class="logout-button"
            @click="handleLogout"
          >
            <el-icon><SwitchButton /></el-icon>
            <span>退出登录</span>
          </el-button>
        </div>
      </el-aside>

      <!-- 主要内容区域 -->
      <el-main class="main-content">
        <!-- 传递 hrInfo 给 BindCompany 组件 -->
        <bind-company 
          v-if="activeMenu === '6'"
          :hr-info="hrInfo"
          @bind-success="handleBindSuccess"
          @refresh="loadInitialData"
        />
        <template v-else>
          <dashboard-content 
            v-if="activeMenu === '1'"
            :hr-info="hrInfo" 
          />
          <job-management 
            v-if="activeMenu.startsWith('2')"
            :active-tab="activeMenu.split('-')[1]"
            :hr-info="hrInfo" 
          />
          <resume-management 
            v-if="activeMenu.startsWith('3') && hrInfo.hrId"
            :active-tab="activeMenu.split('-')[1]"
            :hr-info="hrInfo"
            key="resume-management"
          />
          <message-center 
            v-if="activeMenu === '4'"
            :unread-count="unreadCount" />
          <profile-settings 
            v-if="activeMenu === '5'"
            :hr-info="hrInfo"
            @update="updateProfile" />
        </template>
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { Monitor, Document, Files, Message, User, OfficeBuilding, SwitchButton, InfoFilled } from '@element-plus/icons-vue'
import DashboardContent from './DashboardContent.vue'
import JobManagement from './JobManagement.vue'
import ResumeManagement from './ResumeManagement.vue'
import MessageCenter from './MessageCenter.vue'
import ProfileSettings from './ProfileSettings.vue'
import BindCompany from './BindCompany.vue'
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useHrStore } from '@/store/hr'
import axios from 'axios'
import { useRouter } from 'vue-router'

export default {
  name: 'Personalhr',
  components: {
    Monitor,
    Document,
    Files,
    Message,
    User,
    OfficeBuilding,
    SwitchButton,
    InfoFilled,
    DashboardContent,
    JobManagement,
    ResumeManagement,
    MessageCenter,
    ProfileSettings,
    BindCompany
  },
  setup() {
    const hrStore = useHrStore()
    const router = useRouter()
    const loading = ref(false)
    
    // 初始化本地状态，不从store获取
    const hrInfo = ref({
      companyLogo: '',
      company: '',
      name: '',
      nickname: '',
      avatar: '',
      newResumes: 0,
      jobCount: 0,
      checking: 0,
      companyId: null,
      hrId: null
    })

    return { 
      hrStore, 
      hrInfo,
      loading,
    }
  },
  data() {
    return {
      activeMenu: '1',
      isCollapse: false,
      unreadCount: 0,
      reviews: [],
      refreshInterval: null,
      messageObserver: null
    }
  },
  methods: {
    handleMenuSelect(index) {
      if (index === '6' && this.hrInfo.checking === 1 && this.hrInfo.companyId) {
        // 如果是已绑定公司的状态，且点击的是解绑公司选项
        this.handleUnbindCompany();
      } else {
        this.activeMenu = index;
      }
    },
    handleNavigateToMenu(event) {
      if (event.detail && event.detail.menu) {
        this.activeMenu = event.detail.menu
      }
    },
    // updateProfile(data) {
    //   // TODO: 需要接口 - 更新HR个人信息 PUT /api/hr/info
    //   Object.assign(this.hrInfo, data)
    //   ElMessage({
    //     message: '更新成功aaaaaaaaa',
    //     type: 'success'
    //   })
    // },
    async loadInitialData() {
      this.loading = true
      try {
        const hrData = await axios.get('/api/hr/hrInfo', {
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        })
        
        console.log('HR Info response:', hrData.data)
        
        if (hrData.data.code === 1) {
          const info = hrData.data.data
          
          // 确保所有必要的字段都被正确设置
          this.hrInfo = {
            ...this.hrInfo,
            ...info,
            checking: Number(info.checking || 0),
            companyId: info.companyId || null,
            hrId: info.hrId || info.id,
            name: info.name || info.username,
            // 初始化计数器为0，稍后通过前端计算更新
            newResumes: 0,
            jobCount: 0
          }

          console.log('Updated hrInfo:', this.hrInfo)

          // 如果已绑定公司且有公司ID，更新菜单
          if (this.hrInfo.checking === 1 && this.hrInfo.companyId) {
            // 如果当前在绑定公司页面，重定向到工作台
            if (this.activeMenu === '6') {
              this.activeMenu = '1'
            }
          } else if (this.hrInfo.checking === 0) {
            // 如果未绑定公司，确保显示绑定公司页面
            this.activeMenu = '6'
          }

          // 确保 hrInfo 已经更新后再触发子组件的更新
          await this.$nextTick()
        }
        const cData = await axios.get('/api/administrator/getCompanyById', {
          params: {
            id: this.hrInfo.companyId
          },
          headers: {
            'Authorization': localStorage.getItem('token')
          }
        })
        if (cData.data.code === 1) {
          this.hrInfo.company = cData.data.data
        }
      } catch (error) {
        console.error('Load HR info error:', error)
        ElMessage.error('加载数据失败：' + error.message)
      } finally {
        this.loading = false
      }
    },

    
    // 更新统计数据的方法
    updateStatistics(examineData = [], positionData = []) {
      if (Array.isArray(examineData)) {
        // 统计待处理的简历数量（isAgree为0或未设置的记录）
        this.hrInfo.newResumes = examineData.filter(item => 
          item.isAgree === 0 || item.isAgree === null || item.isAgree === undefined
        ).length
      }

      if (Array.isArray(positionData)) {
        // 统计在线的职位数量（status为1的记录）
        this.hrInfo.jobCount = positionData.filter(item => item.status === 1).length
      }

      console.log('统计数据已更新:', {
        newResumes: this.hrInfo.newResumes,
        jobCount: this.hrInfo.jobCount
      })
    },
    async handleBindSuccess(companyId) {
      console.log('Bind success with companyId:', companyId);
      
      // 标记为绑定公司操作，全局拦截器会处理消息替换
      window.__currentOperation = {
        type: 'bindCompany',
        bindingCompany: true
      };
      
      // 更新本地状态
      this.hrInfo = {
        ...this.hrInfo,
        companyId: Number(companyId),
        checking: 1
      };
      
      // 检查并替换可能显示的"更新成功"消息
      setTimeout(() => {
        // 清除所有现有消息，包括可能已经显示的"更新成功"
        document.querySelectorAll('.el-message').forEach(el => {
          const contentEl = el.querySelector('.el-message__content');
          if (contentEl && contentEl.textContent.includes('更新成功')) {
            el.remove();
            
            // 显示正确的消息
            ElMessage({
              message: '公司绑定成功',
              type: 'success'
            });
          }
        });
      }, 50);
      
      // 重新加载数据
      await this.loadInitialData();
      
      // 操作完成后重置操作类型
      setTimeout(() => {
        window.__currentOperation = {
          type: null,
          bindingCompany: false
        };
      }, 3000);
    },

    
    // 添加登出方法
    handleLogout() {
      ElMessageBox.confirm(
        '确定要退出登录吗？',
        '提示',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        // 清除token和其他存储的数据
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        
        // 显示退出成功消息
        ElMessage({
          message: '退出成功',
          type: 'success'
        })
        
        // 跳转到登录页面
        this.$router.push('/login')
      }).catch(() => {})
    },
    // 添加解绑公司的方法
    async handleUnbindCompany() {
      try {
        // 确认解绑
        await ElMessageBox.confirm(
          '确定要解绑当前公司吗？解绑后将无法发布该公司的职位。',
          '确认解绑',
          {
            confirmButtonText: '确认解绑',
            cancelButtonText: '取消',
            type: 'warning'
          }
        );

        const requestData = {
          hrId: this.hrInfo.hrId,
          companyId: null,
          checking: 0
        };

        console.log('Unbinding company with data:', requestData);

        // 设置全局操作类型为解绑公司
        window.__currentOperation = {
          type: 'unbindCompany',
          bindingCompany: false
        };

        try {
          // 清除之前可能存在的所有消息
          document.querySelectorAll('.el-message').forEach(el => el.remove());
          
          const res = await axios.put('/api/hr/jiehrUpdate', requestData, {
            headers: {
              'Authorization': localStorage.getItem('token')
            }
          });

          if (res.data.code === 1) {
            // 删除所有现有消息
            document.querySelectorAll('.el-message').forEach(el => el.remove());
            
            // 直接显示解绑成功消息
            ElMessage({
              message: '解绑成功',
              type: 'success'
            });
            
            // 更新本地状态
            this.hrInfo.companyId = null;
            this.hrInfo.checking = 0;
            this.hrInfo.company = '';
            
            // 显示绑定公司页面
            this.activeMenu = '6';
            
            // 重新加载数据
            await this.loadInitialData();
          } else {
            // 显示自定义错误消息
            ElMessage.error(res.data.msg || '解绑失败，请重试');
          }
        } finally {
          // 操作完成后重置操作类型
          setTimeout(() => {
            window.__currentOperation = {
              type: null,
              bindingCompany: false
            };
          }, 3000);
        }
      } catch (error) {
        if (error === 'cancel') {
          return;
        }
        console.error('Unbind company error:', error);
        ElMessage.error('解绑公司失败：' + (error.response?.data?.msg || error.message));
      }
    },
    // 设置消息监听器
    setupMessageObserver() {
      // 创建一个观察器实例
      const observer = new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
          if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
            // 检查新添加的节点
            mutation.addedNodes.forEach((node) => {
              if (node.classList && node.classList.contains('el-message')) {
                // 找到消息内容节点
                const contentNode = node.querySelector('.el-message__content');
                if (contentNode && contentNode.textContent.includes('更新成功')) {
                  // 根据当前上下文替换消息
                  if (this.activeMenu === '6' && !this.hrInfo.companyId) {
                    // 正在绑定公司
                    contentNode.textContent = '公司绑定成功';
                    // 确保使用成功样式
                    node.classList.remove('el-message--error', 'el-message--warning', 'el-message--info');
                    node.classList.add('el-message--success');
                    
                    // 修改图标
                    const iconNode = node.querySelector('.el-message__icon');
                    if (iconNode) {
                      iconNode.className = 'el-message__icon el-icon-success';
                    }
                  }
                }
              }
            });
          }
        });
      });
      
      // 开始观察文档
      observer.observe(document.body, {
        childList: true,
        subtree: true
      });
      
      // 保存观察器引用以便后续销毁
      this.messageObserver = observer;
    }
  },
  mounted() {
    // 组件挂载时加载数据
    this.loadInitialData()
    
    // 添加定时刷新，每分钟更新一次数据
    this.refreshInterval = setInterval(() => {
      this.loadInitialData()
    }, 60000)

    // 添加自定义事件监听器，处理从子组件发出的导航请求
    window.addEventListener('navigateToMenu', this.handleNavigateToMenu);
    
    // 添加一个消息监听器
    this.setupMessageObserver();
  },
  beforeUnmount() {
    // 组件卸载前清除定时器
    if (this.refreshInterval) {
      clearInterval(this.refreshInterval)
    }

    // 移除事件监听器
    window.removeEventListener('navigateToMenu', this.handleNavigateToMenu)

    // 销毁消息观察器
    if (this.messageObserver) {
      this.messageObserver.disconnect();
    }
  }
}
</script>

<style scoped>
.layout-container {
  display: flex;
  min-height: 100vh;
}

/* 隐藏顶部导航栏 - 更全面的选择器 */
:deep(.el-menu--horizontal),
:deep(.el-menu.el-menu--horizontal),
:deep(header),
:deep(nav),
:deep(.nav),
:deep(.header-nav),
:deep(.top-nav),
:deep(.main-header) {
  display: none !important;
}

/* 为确保导航栏被隐藏，添加全局样式 */
:global(.header-nav),
:global(header > nav),
:global(.app-header),
:global(.el-header) {
  display: none !important;
}

.side-nav {
  background-color: #001529;
  width: 240px;
  transition: all 0.3s;
  position: relative;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.side-nav.collapsed {
  width: 64px;
}

.company-logo {
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 12px;
  background: rgba(255, 255, 255, 0.02);
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.logo-img {
  width: 32px;
  height: 32px;
  border-radius: 4px;
}

.company-name {
  color: #fff;
  margin: 0;
  font-size: 16px;
  font-weight: 500;
}

.main-content {
  flex: 1;
  padding: 20px;
  background-color: #f0f2f5;
}

/* 选中状态 - 使用紫色主题 */
:deep(.el-menu-item.is-active) {
  background-color: #722ed1 !important;
  position: relative;
}

:deep(.el-menu-item.is-active::before) {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  width: 3px;
  height: 100%;
  background-color: #9254de;
}

:deep(.el-menu-item:hover) {
  background-color: rgba(114, 46, 209, 0.1) !important;
  color: #fff !important;
}

:deep(.el-menu) {
  border: none;
  --el-menu-active-color: #fff;
  --el-menu-text-color: #8c8c8c;
  --el-menu-hover-text-color: #fff;
  flex: 1;
  margin-bottom: 80px;
}

:deep(.el-menu-item), 
:deep(.el-sub-menu__title) {
  height: 50px;
  line-height: 50px;
  margin: 4px 0;
}

:deep(.el-sub-menu.is-opened) {
  background-color: rgba(255, 255, 255, 0.02);
}

:deep(.el-sub-menu__title:hover) {
  background-color: rgba(255, 255, 255, 0.02) !important;
  color: #fff !important;
}

.unread-badge {
  position: absolute;
  right: 20px;
}

:deep(.el-badge__content) {
  background-color: #722ed1;
  border: none;
}

@media screen and (max-width: 768px) {
  .side-nav {
    width: 64px;
  }
  
  .company-name {
    display: none;
  }
  
  .main-content {
    margin-left: 64px;
  }
}

.welcome-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.welcome-text {
  color: #8c8c8c;
  margin: 0;
  font-size: 12px;
}

/* 添加登出按钮样式 */
.logout-container {
  position: absolute;
  bottom: 20px;
  left: 0;
  width: 100%;
  padding: 0 16px;
  box-sizing: border-box;
}

.logout-button {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background-color: #f56c6c;
  border-color: #f56c6c;
  color: white;
  transition: all 0.3s;
}

.logout-button:hover {
  background-color: #f78989;
  border-color: #f78989;
  transform: translateY(-2px);
}
</style>
