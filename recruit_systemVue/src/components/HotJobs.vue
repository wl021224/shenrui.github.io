<template>
    <section>
      <h2>Hot Jobs</h2>
      <ul>
        <li v-for="job in hotJobs" :key="job.title">
          <strong>{{ job.title }}</strong> - {{ job.location }}
        </li>
      </ul>
    </section>
  </template>
  
  <script>
  export default {
    name: 'HotJobs',
    props: {
      hotJobs: {
        type: Array,
        required: true
      }
    }
  };
  </script>
  
  <style scoped>
  section {
    margin-bottom: 20px;
  }
  
  h2 {
    margin-top: 0;
  }
  
  ul {
    list-style-type: none;
    padding-left: 0;
  }
  </style>