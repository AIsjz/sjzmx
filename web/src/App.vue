<template>
  <router-view />
  <!-- 三角洲 AI 客服：全站可唤起 / 收起 -->
  <ChatWidget />
</template>

<script setup>
import ChatWidget from './components/ChatWidget.vue'
</script>

<style>
/* 设置全局背景和文字颜色 */
body {
  margin: 0;
  padding: 0;
  background-color: #1a1b20; /* 暗黑背景 */
  color: #ffffff;
  font-family:
    -apple-system,
    BlinkMacSystemFont,
    "Helvetica Neue",
    Helvetica,
    Segoe UI,
    Arial,
    Roboto,
    "PingFang SC",
    "miui",
    "Hiragino Sans GB",
    "Microsoft Yahei",
    sans-serif;
}
</style>
