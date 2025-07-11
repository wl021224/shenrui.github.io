<template>
  <div class="resume-detail">
    <!-- 基本信息 -->
    <el-card class="detail-section">
      <template #header>
        <div class="section-header">
          <h3>基本信息</h3>
        </div>
      </template>
      
      <el-descriptions :column="3" border>
        <el-descriptions-item label="姓名">{{ resume.name }}</el-descriptions-item>
        <el-descriptions-item label="性别">{{ resume.gender }}</el-descriptions-item>
        <el-descriptions-item label="年龄">{{ resume.age }}岁</el-descriptions-item>
        <el-descriptions-item label="学历">{{ resume.education }}</el-descriptions-item>
        <el-descriptions-item label="专业">{{ resume.major }}</el-descriptions-item>
        <el-descriptions-item label="工作年限">{{ resume.experience }}年</el-descriptions-item>
        <el-descriptions-item label="联系电话">{{ resume.phone }}</el-descriptions-item>
        <el-descriptions-item label="电子邮箱">{{ resume.email }}</el-descriptions-item>
        <el-descriptions-item label="期望薪资">{{ resume.expectedSalary }}</el-descriptions-item>
      </el-descriptions>
    </el-card>

    <!-- 教育经历 -->
    <el-card class="detail-section">
      <template #header>
        <div class="section-header">
          <h3>教育经历</h3>
        </div>
      </template>
      
      <el-timeline>
        <el-timeline-item
          v-for="edu in resume.education_history"
          :key="edu.id"
          :timestamp="edu.period"
          placement="top">
          <el-card>
            <h4>{{ edu.school }}</h4>
            <p>{{ edu.major }} | {{ edu.degree }}</p>
            <p v-if="edu.description">{{ edu.description }}</p>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </el-card>

    <!-- 工作经历 -->
    <el-card class="detail-section">
      <template #header>
        <div class="section-header">
          <h3>工作经历</h3>
        </div>
      </template>
      
      <el-timeline>
        <el-timeline-item
          v-for="work in resume.work_history"
          :key="work.id"
          :timestamp="work.period"
          placement="top">
          <el-card>
            <h4>{{ work.company }}</h4>
            <p>{{ work.position }}</p>
            <div class="work-content">
              <h5>工作内容：</h5>
              <p>{{ work.description }}</p>
            </div>
            <div class="work-achievement" v-if="work.achievement">
              <h5>主要成就：</h5>
              <p>{{ work.achievement }}</p>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </el-card>

    <!-- 项目经验 -->
    <el-card class="detail-section">
      <template #header>
        <div class="section-header">
          <h3>项目经验</h3>
        </div>
      </template>
      
      <el-timeline>
        <el-timeline-item
          v-for="project in resume.project_history"
          :key="project.id"
          :timestamp="project.period"
          placement="top">
          <el-card>
            <h4>{{ project.name }}</h4>
            <p>{{ project.role }}</p>
            <div class="project-content">
              <h5>项目描述：</h5>
              <p>{{ project.description }}</p>
            </div>
            <div class="project-responsibility">
              <h5>主要职责：</h5>
              <p>{{ project.responsibility }}</p>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </el-card>

    <!-- 技能特长 -->
    <el-card class="detail-section">
      <template #header>
        <div class="section-header">
          <h3>技能特长</h3>
        </div>
      </template>
      
      <div class="skills-container">
        <el-tag
          v-for="skill in resume.skills"
          :key="skill"
          class="skill-tag">
          {{ skill }}
        </el-tag>
      </div>
    </el-card>

    <!-- 自我评价 -->
    <el-card class="detail-section">
      <template #header>
        <div class="section-header">
          <h3>自我评价</h3>
        </div>
      </template>
      
      <p class="self-evaluation">{{ resume.self_evaluation }}</p>
    </el-card>
  </div>
</template>

<script>
export default {
  name: 'ResumeDetail',
  props: {
    resume: {
      type: Object,
      required: true
    }
  }
}
</script>

<style scoped>
.resume-detail {
  padding: 20px;
}

.detail-section {
  margin-bottom: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-header h3 {
  margin: 0;
  color: #303133;
}

h4 {
  margin: 0 0 8px;
  color: #409EFF;
  font-size: 16px;
}

h5 {
  margin: 12px 0 8px;
  color: #606266;
  font-size: 14px;
}

p {
  margin: 0;
  color: #606266;
  line-height: 1.6;
}

.work-content,
.work-achievement,
.project-content,
.project-responsibility {
  margin-top: 12px;
}

.skills-container {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.skill-tag {
  margin-right: 10px;
  margin-bottom: 10px;
}

.self-evaluation {
  white-space: pre-line;
  color: #606266;
  line-height: 1.8;
}

:deep(.el-timeline-item__node) {
  background-color: #409EFF;
}

:deep(.el-timeline-item__timestamp) {
  color: #909399;
}
</style> 