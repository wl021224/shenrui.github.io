import request from '@/utils/request'  // 假设你使用axios的封装

export default {
  // 获取简历列表
  getResumesByHrId(hrId) {
    return request({
      url: '/examine',
      method: 'get',
      params: { hrId }
    })
  },

  // 获取简历详情
  getResumeById(resumeId) {
    return request({
      url: '/resume/getResumeById',
      method: 'get',
      params: { resumeId }
    })
  },

  // 更新审核状态
  updateExamine(data) {
    return request({
      url: '/examine/updateExamine',
      method: 'put',
      data
    })
  }
} 