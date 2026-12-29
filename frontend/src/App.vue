<template>
  <div class="min-h-screen flex flex-col bg-slate-50 text-slate-900 font-sans">
    <HeaderPA />
    <main class="flex-1">
      <router-view />
    </main>
    <FooterPA />
  </div>
</template>

<script setup>
import HeaderPA from './components/HeaderPA.vue'
import FooterPA from './components/FooterPA.vue'
</script>
