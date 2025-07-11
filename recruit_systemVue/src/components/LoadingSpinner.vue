<template>
    <div class="loader">
      <div class="loader-inner">
        <div v-for="(line, index) in lines" :key="index" class="loader-line-wrap" :style="{ animationDelay: `${-50 * (index + 1)}ms` }">
          <div class="loader-line" :style="{ borderColor: line.color, height: `${90 - 14 * index}px`, width: `${90 - 14 * index}px`, top: `${7 + 7 * index}px` }"></div>
        </div>
      </div>
      <!-- Move the message below the loader -->
      <p class="loader-message">{{ message }}</p>
    </div>
  </template>
  
  <script setup lang="ts">
  const props = defineProps<{
    message: string;
  }>();
  
  const lines = [
    { color: 'hsl(0, 80%, 60%)' },
    { color: 'hsl(60, 80%, 60%)' },
    { color: 'hsl(120, 80%, 60%)' },
    { color: 'hsl(180, 80%, 60%)' },
    { color: 'hsl(240, 80%, 60%)' }
  ];
  </script>
  
  <style scoped>
  .loader {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 99999;
    display: flex;
    justify-content: center;
    align-items: center;
    flex-direction: column;
  }
  
  .loader-inner {
    position: relative; /* 改为相对定位 */
    width: 100px;
    height: 60px;
  }
  
  .loader-line-wrap {
    animation: spin 2000ms cubic-bezier(.175, .885, .32, 1.275) infinite;
    position: absolute;
    width: 100px;
    height: 50px;
    left: 0;
    overflow: hidden;
    transform-origin: 50% 100%;
  }
  
  .loader-line {
    border: 4px solid transparent;
    border-radius: 50%;
    position: absolute;
    width: 100px;
    height: 100px;
    margin: 0 auto;
    left: 0;
    right: 0;
    top: 0;
  }
  
  .loader-message {
    margin-top: 40px; /* 增加 margin-top 的值 */
    font-family: 'SimHei', '黑体', sans-serif; /* 使用黑体 */
    font-weight: bold; /* 加粗 */
    color: black; /* 文字颜色为黑色 */
    font-size: 24px;
    text-align: center; /* 确保文字居中 */
  }
  
  @keyframes spin {
    0%,
    15% {
      transform: rotate(0);
    }
  
    100% {
      transform: rotate(360deg);
    }
  }
  </style>