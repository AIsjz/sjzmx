<template>
  <div class="audit-page">
    <div class="nav-bar">
      <van-icon
        name="arrow-left"
        size="20"
        color="#fff"
        @click="$router.back()"
      />
      <span class="title">战绩审核</span>
      <div style="width: 20px"></div>
    </div>

    <div class="list-container">
      <div v-if="loading" class="loading-box">
        <van-loading color="#07c160" size="24px">加载中...</van-loading>
      </div>

      <van-empty
        v-else-if="listData.length === 0"
        description="暂无待审核战绩"
        image="search"
      />

      <div v-else class="record-card" v-for="item in listData" :key="item.id">
        <div class="user-info">
          <van-image
            round
            width="34px"
            height="34px"
            :src="item.avatar || defaultAvatar"
            class="avatar"
          />
          <div class="user-text">
            <div class="name-row">
              <span class="username">{{ item.username }}</span>
            </div>
            <span class="time">{{ formatTime(item.create_time) }}</span>
          </div>
          <div class="mode-tag">{{ item.mode_name || "未知" }}</div>
        </div>

        <div class="content">
          <h3 class="title">{{ item.title }}</h3>
          <p class="desc">{{ item.description }}</p>
        </div>

        <div
          class="image-box"
          v-if="item.images && item.images.length > 0"
          :class="item.images.length > 1 ? 'multi-img' : 'single-img'"
        >
          <div
            class="img-wrapper"
            v-for="(img, index) in item.images"
            :key="index"
          >
            <img
              :src="getFullImgUrl(img)"
              alt="战绩截图"
              @error="handleImgError"
            />
          </div>
        </div>

        <div class="audit-actions">
          <van-button
            plain
            type="danger"
            size="small"
            round
            @click="handleAudit(item, 'reject')"
            >拒绝</van-button
          >
          <van-button
            type="success"
            size="small"
            round
            color="#07c160"
            @click="handleAudit(item, 'pass')"
            >通过</van-button
          >
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { showToast } from "vant";
import { getPendingRecordsApi, auditRecordApi } from "@/apis/record";

const defaultAvatar = "https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg";
const listData = ref([]);
const loading = ref(true);

const fetchPendingList = async () => {
  loading.value = true;
  try {
    const res = await getPendingRecordsApi();
    if (res.code === 200) listData.value = res.data || [];
  } catch (error) {
    if (error.response && error.response.status === 403)
      showToast("无权限访问");
    else showToast("加载失败");
  } finally {
    loading.value = false;
  }
};

const handleAudit = async (item, action) => {
  try {
    const res = await auditRecordApi(item.id, action);
    if (res.code === 200) {
      showToast(res.message);
      listData.value = listData.value.filter((r) => r.id !== item.id);
    }
  } catch (error) {
    console.error(error);
  }
};

const formatTime = (isoString) => {
  if (!isoString) return "";
  const date = new Date(isoString);
  return `${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")} ${String(date.getHours()).padStart(2, "0")}:${String(date.getMinutes()).padStart(2, "0")}`;
};

const getFullImgUrl = (url) => {
  if (url.startsWith("http")) return url;
  return `http://127.0.0.1:8000${url}`;
};

const handleImgError = (e) => {
  e.target.src = "https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg";
};

onMounted(() => {
  fetchPendingList();
});
</script>

<style scoped>
.audit-page {
  background-color: #121316;
  min-height: 100vh;
  color: #fff;
}
.nav-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background-color: #121316;
  position: sticky;
  top: 0;
  z-index: 10;
}
.nav-bar .title {
  font-size: 17px;
  font-weight: bold;
}
.loading-box {
  display: flex;
  justify-content: center;
  padding-top: 100px;
}
.list-container {
  padding: 10px 16px 80px 16px;
}
.record-card {
  background-color: #1a1b1f;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 16px;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}
.avatar {
  border: 1px solid #333;
}
.user-text {
  flex: 1;
}
.username {
  font-size: 14px;
  color: #ccc;
  margin-bottom: 4px;
}
.time {
  font-size: 11px;
  color: #666;
}
.mode-tag {
  font-size: 11px;
  color: #07c160;
  background-color: rgba(7, 193, 96, 0.05);
  padding: 2px 6px;
  border-radius: 4px;
  border: 1px solid rgba(7, 193, 96, 0.2);
}
.content {
  margin-bottom: 14px;
}
.title {
  font-size: 16px;
  font-weight: 600;
  color: #eee;
  margin: 0 0 8px 0;
  line-height: 1.4;
}
.desc {
  font-size: 13px;
  color: #888;
  margin: 0;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
}
.image-box {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}
.img-wrapper {
  height: 100px;
  border-radius: 8px;
  overflow: hidden;
  position: relative;
  background-color: #222;
}
.multi-img .img-wrapper {
  flex: 1;
}
.single-img .img-wrapper {
  width: 65%;
}
.img-wrapper img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.audit-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  border-top: 1px solid #222;
  padding-top: 16px;
}
</style>
