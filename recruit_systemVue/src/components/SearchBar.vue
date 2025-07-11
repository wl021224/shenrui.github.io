<template>
  <div class="search-bar">
    <button v-if="showBackButton" @click="back">返回</button>
    <input type="text" v-model="query" placeholder="搜索职位..." @keyup.enter="search">
    <button @click="search">搜索</button>
  </div>
</template>

<script>
export default {
  props: {
    showBackButton: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      query: ''
    };
  },
  methods: {
    search() {
      this.$emit('search', this.query);
    },
    back() {
      this.$emit('back');
    }
  }
};
</script>

<style scoped>
.search-bar {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.search-bar button {
  padding: 5px 10px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  margin-right: 10px;
}

.search-bar input {
  flex-grow: 1;
  padding: 5px 10px;
  border: 1px solid #ccc;
  border-radius: 4px;
  margin-right: 10px;
}
</style>
