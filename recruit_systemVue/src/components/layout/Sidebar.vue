<template>
  <el-menu>
    <el-menu-item index="/dashboard">
      <el-icon><HomeFilled /></el-icon>
      <span>工作台</span>
    </el-menu-item>

    <!-- 职位管理菜单 -->
    <el-sub-menu index="position">
      <template #title>
        <el-icon><Document /></el-icon>
        <span>职位管理</span>
      </template>
      <el-menu-item index="/position/list">职位列表</el-menu-item>
      <!-- 只有checking为1时才显示发布职位选项 -->
      <el-menu-item 
        v-if="hrStore.hrInfo.checking === 1" 
        index="/position/post"
      >
        发布职位
      </el-menu-item>
    </el-sub-menu>

    <!-- 只有checking为0时才显示绑定公司菜单 -->
    <el-menu-item 
      v-if="hrStore.hrInfo.checking === 0" 
      index="/bind-company"
    >
      <el-icon><Office /></el-icon>
      <span>绑定公司</span>
    </el-menu-item>
  </el-menu>
</template>

<script setup>
import { useHrStore } from '@/store/hr'
import { HomeFilled, Document, Office } from '@element-plus/icons-vue'

const hrStore = useHrStore()
</script> 