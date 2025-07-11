<template>
    <div>
      <nav v-if="!$route.meta.hideNav">
        <Navbar />
      </nav>
      <router-view></router-view>
    </div>
  </template>
  
  <script>
  import Navbar from './components/Navbar.vue';
  export default {
    components: {
      Navbar,
  },
  };
  </script>

<style>
/* 全局样式 - 隐藏HR模块中的顶部导航栏 */
body:has(.layout-container) header,
body:has(.layout-container) .el-header,
body:has(.layout-container) nav:first-child,
body:has(.layout-container) .top-nav,
body:has(.layout-container) .main-header,
.layout-container ~ header,
.layout-container ~ nav,
.layout-container + header,
.layout-container + nav {
  display: none !important;
}

/* 如果在HR模块路径下，强制隐藏导航栏 */
body:has(a[href*="personalhr"]) header,
body:has(a[href*="personalhr"]) nav {
  display: none !important;
}
</style>