<template>
  <div class="message-list">
    <el-empty v-if="!messages.length" description="暂无消息" />
    
    <div v-else class="message-items">
      <div 
        v-for="message in messages" 
        :key="message.id" 
        class="message-item"
        :class="{ unread: !message.isRead }">
        <div class="message-content">
          <div class="message-header">
            <span class="message-type">{{ getMessageType(message.type) }}</span>
            <span class="message-time">{{ formatTime(message.createTime) }}</span>
          </div>
          <div class="message-body">
            {{ message.content }}
          </div>
        </div>
        <div class="message-actions">
          <el-button 
            v-if="!message.isRead"
            size="small" 
            type="primary" 
            @click="markRead(message)">
            标记已读
          </el-button>
          <el-button 
            size="small" 
            type="danger" 
            @click="deleteMessage(message)">
            删除
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { formatDistanceToNow } from 'date-fns'
import { zhCN } from 'date-fns/locale'

export default {
  name: 'MessageList',
  props: {
    messages: {
      type: Array,
      required: true
    }
  },
  methods: {
    getMessageType(type) {
      const types = {
        system: '系统消息',
        resume: '简历消息',
        interview: '面试消息'
      }
      return types[type] || '其他消息'
    },
    formatTime(time) {
      return formatDistanceToNow(new Date(time), {
        addSuffix: true,
        locale: zhCN
      })
    },
    async markRead(message) {
      try {
        await this.$api.markMessageRead(message.id)
        this.$emit('update')
      } catch (error) {
        this.$message.error('操作失败：' + error.message)
      }
    },
    async deleteMessage(message) {
      try {
        await this.$confirm('确定要删除这条消息吗？', '提示', {
          type: 'warning'
        })
        await this.$api.deleteMessage(message.id)
        this.$emit('update')
      } catch (error) {
        if (error !== 'cancel') {
          this.$message.error('操作失败：' + error.message)
        }
      }
    }
  }
}
</script>

<style scoped>
.message-list {
  min-height: 200px;
}

.message-items {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.message-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.message-item.unread {
  background: #f0f9ff;
}

.message-content {
  flex: 1;
}

.message-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.message-type {
  color: #409EFF;
  font-weight: bold;
}

.message-time {
  color: #999;
  font-size: 12px;
}

.message-body {
  color: #333;
  line-height: 1.5;
}

.message-actions {
  display: flex;
  gap: 8px;
}
</style> 