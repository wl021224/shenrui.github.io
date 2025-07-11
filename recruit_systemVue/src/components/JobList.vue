<template>
  <div class="job-list">
    <ul>
      <li v-for="(job, index) in jobs" :key="index">
        <h3>{{ job.title }}</h3>
        <p>{{ job.location }}</p>
      </li>
    </ul>
  </div>
</template>

<script>
export default {
  props: {
    jobs: {
      type: Array,
      required: true
    }
  }
};
</script>

<style scoped>
.job-list ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.job-list li {
  border: 1px solid #ccc;
  border-radius: 4px;
  padding: 10px;
  margin-bottom: 10px;
}

.job-list h3 {
  margin-top: 0;
}
</style>