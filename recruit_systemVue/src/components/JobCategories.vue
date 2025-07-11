<template>
  <div class="job-categories">
    <ul>
      <li v-for="(category, index) in categories" :key="index" @click="selectCategory(category)">
        <i :class="category.icon"></i> {{ category.name }}
      </li>
    </ul>
  </div>
</template>

<script>
export default {
  props: {
    categories: {
      type: Array,
      required: true
    }
  },
  methods: {
    selectCategory(category) {
      this.$emit('select-category', category);
    }
  }
};
</script>

<style scoped>
.job-categories ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.job-categories li {
  cursor: pointer;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 4px;
  margin-bottom: 5px;
  display: flex;
  align-items: center;
}

.job-categories i {
  margin-right: 10px;
}

.job-categories li:hover {
  background-color: #f8f9fa;
}
</style>