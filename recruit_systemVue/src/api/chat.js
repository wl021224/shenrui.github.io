import request from '@/utils/request'

export function getContacts() {
  return request({
    url: '/chat/contacts',
    method: 'get'
  })
}

export function getMessages(chatId) {
  return request({
    url: `/chat/messages/${chatId}`,
    method: 'get'
  })
}

export function sendMessage(data) {
  return request({
    url: '/chat/message',
    method: 'post',
    data
  })
}

export function createOrGetChat(data) {
  return request({
    url: '/chat/create',
    method: 'post',
    data: {
      hrId: data.hrId,
      jobId: data.jobId,
      userId: data.userId
    }
  })
}

export function markMessagesAsRead(messageIds) {
  return request({
    url: '/chat/messages/read',
    method: 'post',
    data: { messageIds }
  })
}

// 获取所有聊天会话
export function getAllChatSession() {
  return request({
    url: '/chatSession/getAllChatSession',
    method: 'get'
  })
}

// 获取聊天消息
export function getChatMessage(senderId, receiverId) {
  return request({
    url: '/chatMessage/getChatMessage',
    method: 'get',
    params: { senderId, receiverId }
  })
}

// 发送聊天消息
export function addChatMessage(data) {
  return request({
    url: '/chatMessage/addChatMessage',
    method: 'post',
    data
  })
}

// 添加聊天会话
export function addChatSession(data) {
  return request({
    url: '/chatSession/addChatSession',
    method: 'post',
    data
  })
}

// 更新聊天会话
export function updateChatSession(data) {
  return request({
    url: '/chatSession/updateChatSession',
    method: 'put',
    data
  })
}