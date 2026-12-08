<template>
  <div class="home-container">
    <div class="main-content">
      <router-view />
    </div>

    <!-- 🌟 只有不在详情页时，才显示底部导航栏 -->
    <template v-if="!$route.meta.hideTabbar">
      <van-tabbar
        route
        active-color="#07c160"
        inactive-color="#888"
        :border="false"
        class="custom-tabbar"
      >
        <van-tabbar-item replace to="/home/index" icon="wap-home-o"
          >首页</van-tabbar-item
        >
        <van-tabbar-item
          replace
          to="/home/add"
          class="add-placeholder"
        ></van-tabbar-item>
        <van-tabbar-item replace to="/home/mine" icon="user-o"
          >我的</van-tabbar-item
        >
      </van-tabbar>

      <div class="floating-add-btn" @click="$router.push('/home/add')">
        <van-icon name="plus" size="26" color="#fff" />
      </div>
    </template>
  </div>
</template>

<style scoped>
.home-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #121316;
}
.main-content {
  flex: 1;
  overflow-y: auto;
  padding-bottom: 60px;
}
.custom-tabbar {
  background-color: #1a1b20 !important;
  height: 60px;
  border-top: 1px solid #2a2b30;
}
:deep(.van-tabbar-item) {
  background-color: transparent !important;
}
:deep(.van-tabbar-item--active) {
  background-color: transparent !important;
}
:deep(.van-tabbar-item__icon) {
  font-size: 22px;
  margin-bottom: 4px;
}
:deep(.add-placeholder) {
  opacity: 0;
  pointer-events: none;
}
.floating-add-btn {
  position: fixed;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  width: 54px;
  height: 54px;
  background: linear-gradient(135deg, #07c160, #05a050);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(7, 193, 96, 0.4);
  border: 4px solid #1a1b20;
  z-index: 999;
  cursor: pointer;
}
.floating-add-btn:active {
  transform: translateX(-50%) scale(0.95);
}
</style>
