<template>
    <div class="log-management">
      <div class="section-header">
        <h2 class="section-title">操作日志管理</h2>
      </div>
          
      <el-table 
        :data="logList" 
        border 
        style="width: 100%" 
        v-loading="loading"
      >
        <el-table-column prop="id" label="日志ID" width="80" />
        <el-table-column prop="method_name" label="方法名称" width="120" />
        <el-table-column prop="parameters" label="参数" width="150" show-overflow-tooltip />
        <el-table-column prop="return_value" label="返回值" width="150" show-overflow-tooltip />
        <el-table-column label="操作时间" width="180">
          <template #default="scope">
            {{ scope.row.operation_time || '无' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="scope">
            <el-tag type="success" v-if="scope.row.status === 1 || scope.row.status === '成功'">
              成功
            </el-tag>
            <el-tag type="danger" v-else>
              失败
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="error_message" label="错误信息" width="120" show-overflow-tooltip />
        <el-table-column prop="user_id" label="用户ID" width="80" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="atk" label="IP地址" width="120" />
        <el-table-column prop="role_id" label="角色ID" width="80" />
        <el-table-column label="操作类型" width="120">
          <template #default="scope">
            <el-tag :type="getActionTagType(scope.row.action)">
              {{ scope.row.action || '未知操作' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-container">
        <el-pagination
          layout="prev, pager, next"
          :total="totalLogs"
          :page-size="batchSize"
          @current-change="handleLogPageChange"
          :current-page="currentPage">
        </el-pagination>
      </div>
    </div>
  </template>
  
  <script>
  import { ref, reactive, onMounted } from 'vue'
  import axios from 'axios'
  import { ElMessage } from 'element-plus'
  
  export default {
    name: 'LogManagement',
    props: {
      hrInfo: {
        type: Object,
        required: true
      }
    },
    setup(props) {
      const logList = ref([])
      const loading = ref(false)
      const totalLogs = ref(0)
      const currentPage = ref(1)
      const batchSize = ref(10)
  
      // 获取日志列表
      const fetchLogs = async (page = 1) => {
        loading.value = true
        try {
          const token = localStorage.getItem('token')
          
          // 获取HR的ID
          const hrId = props.hrInfo.hrId || props.hrInfo.id
          
          // HR的roleId固定为2
          const roleId = 2
          
          if (!hrId) {
            throw new Error('未能获取HR ID，请重新登录')
          }
          
          console.log(`正在查询HR日志，HR ID:${hrId}, 角色ID:${roleId}`)
          
          const response = await axios.get(`/api/log/getLogByUserIdAndRoleId?userId=${hrId}&roleId=${roleId}`, {
            headers: {
              'Authorization': token
            }
          })
          
          if (response.data.code === 1) {
            // 添加数据处理，确保格式正确
            const logs = (response.data.data || []).map(log => {
              // 打印出每条日志的原始数据，帮助调试
              console.log("原始日志数据:", log);
              
              // 检查并处理操作时间
              if (log.operation_time === null || log.operation_time === undefined) {
                log.operation_time = '无';
              }
              
              // 检查并处理操作类型
              if (log.action === null || log.action === undefined) {
                log.action = '未知操作';
              } else if (typeof log.action === 'number') {
                // 如果action是数字，将其转换为更友好的文本
                log.action = getActionTextByCode(log.action);
              }
              
              return log;
            });
            
            totalLogs.value = logs.length;
            
            // 计算当前页数据
            const start = (currentPage.value - 1) * batchSize.value;
            const end = start + batchSize.value;
            logList.value = logs.slice(start, end);
            
            console.log("处理后的HR日志数据:", logList.value);
          } else {
            throw new Error(response.data.msg || '获取日志列表失败');
          }
        } catch (error) {
          console.error('获取HR日志列表错误:', error);
          ElMessage.error('获取日志列表失败：' + (error.response?.data?.msg || error.message));
        } finally {
          loading.value = false;
        }
      }
      
      // 日志分页切换
      const handleLogPageChange = (page) => {
        currentPage.value = page;
        fetchLogs(page);
      }
      
      // 根据操作代码获取操作文本
      const getActionTextByCode = (code) => {
        switch(Number(code)) {
          case 0: return '更新招聘信息';
          case 1: return '操作成功';
          case 2: return '更新信息';
          case 3: return '删除';
          case 4: return '新增';
          case 5: return '登录';
          default: return '未知操作';
        }
      }
      
      // 获取操作类型标签样式
      const getActionTagType = (action) => {
        // 根据操作文本确定标签类型
        if (!action) return '';
        
        if (typeof action === 'number') {
          // 数字类型的action
          switch(Number(action)) {
            case 0: return 'warning';
            case 1: return 'success';
            case 2: return 'primary';
            case 3: return 'danger';
            case 4: return 'info';
            case 5: return 'success';
            default: return '';
          }
        } else {
          // 字符串类型的action
          const actionText = String(action).toLowerCase();
          if (actionText.includes('更新招聘') || actionText.includes('更新')) return 'warning';
          if (actionText.includes('成功') || actionText.includes('登录')) return 'success';
          if (actionText.includes('删除')) return 'danger';
          if (actionText.includes('新增')) return 'info';
          return '';
        }
      }
      
      onMounted(() => {
        fetchLogs();
      });
      
      return {
        logList,
        loading,
        totalLogs,
        currentPage,
        batchSize,
        handleLogPageChange,
        getActionTagType
      }
    }
  }
  </script>
  
  <style scoped>
  .log-management {
    padding: 20px;
    background-color: #fff;
    border-radius: 4px;
    box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  }
  
  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
  }
  
  .section-title {
    font-size: 18px;
    font-weight: 500;
    color: #303133;
    margin: 0;
  }
  
  .pagination-container {
    display: flex;
    justify-content: center;
    margin-top: 20px;
  }
  
  /* 调整表格内容溢出样式 */
  :deep(.el-table .cell) {
    word-break: break-word;
    line-height: 1.5;
  }
  
  :deep(.el-table--enable-row-hover .el-table__body tr:hover > td) {
    background-color: #f5f7fa;
  }
  
  :deep(.el-table td) {
    padding: 8px 0;
  }
  </style> 