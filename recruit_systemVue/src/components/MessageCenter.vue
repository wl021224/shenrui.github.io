<template>
  <div class="message-center">
    <div class="page-header">
      <h2>消息中心</h2>
      <div class="header-actions">
        <el-button type="primary" @click="markAllRead">全部标记为已读</el-button>
        <el-button type="danger" @click="clearMessages">清空消息</el-button>
      </div>
    </div>

    <el-tabs v-model="activeTab" @tab-click="handleTabClick">
      <el-tab-pane label="全部消息" name="all">
        <message-list :messages="filteredMessages" @update="handleMessageUpdate" />
      </el-tab-pane>
      <el-tab-pane label="未读消息" name="unread">
        <message-list :messages="filteredMessages" @update="handleMessageUpdate" />
      </el-tab-pane>
      <el-tab-pane label="已读消息" name="read">
        <message-list :messages="filteredMessages" @update="handleMessageUpdate" />
      </el-tab-pane>
    </el-tabs>

    <!-- 分页 -->
    <div class="pagination-container">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>
  </div>
</template>

<script>
import MessageList from './MessageList.vue'

export default {
  name: 'MessageCenter',
  components: {
    MessageList
  },
  data() {
    return {
      activeTab: 'all',
      messages: [],
      currentPage: 1,
      pageSize: 20,
      total: 0,
      loading: false
    }
  },
  computed: {
    filteredMessages() {
      if (this.activeTab === 'all') return this.messages
      const isRead = this.activeTab === 'read'
      return this.messages.filter(msg => msg.isRead === isRead)
    }
  },
  methods: {
    async loadMessages() {
      this.loading = true
      try {
        const response = await this.$api.getMessages({
          page: this.currentPage,
          pageSize: this.pageSize,
          type: this.activeTab
        })
        this.messages = response.data.items
        this.total = response.data.total
      } catch (error) {
        this.$message.error('加载失败：' + error.message)
      } finally {
        this.loading = false
      }
    },
    async markAllRead() {
      try {
        await this.$api.markAllMessagesRead()
        this.$message.success('已全部标记为已读')
        this.loadMessages()
      } catch (error) {
        this.$message.error('操作失败：' + error.message)
      }
    },
    async clearMessages() {
      try {
        await this.$confirm('确定要清空所有消息吗？', '提示', {
          type: 'warning'
        })
        await this.$api.clearMessages()
        this.$message.success('消息已清空')
        this.loadMessages()
      } catch (error) {
        if (error !== 'cancel') {
          this.$message.error('操作失败：' + error.message)
        }
      }
    },
    handleMessageUpdate() {
      this.loadMessages()
    },
    handleTabClick() {
      this.currentPage = 1
      this.loadMessages()
    },
    handleSizeChange(val) {
      this.pageSize = val
      this.loadMessages()
    },
    handleCurrentChange(val) {
      this.currentPage = val
      this.loadMessages()
    }
  },
  created() {
    this.loadMessages()
  }
}
</script>

<style scoped>
.message-center {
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

.header-actions {
  display: flex;
  gap: 10px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style> 