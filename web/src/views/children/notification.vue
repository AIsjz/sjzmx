<template>
  <div class="notify-page">
    <div class="nav-bar">
      <van-icon
        name="arrow-left"
        size="20"
        color="#fff"
        @click="$router.back()"
      />
      <span class="title">消息中心</span>
      <div class="read-all" @click="handleReadAll">全部已读</div>
    </div>

    <div class="list-container">
      <van-empty v-if="list.length === 0" description="暂无消息" />

      <div
        class="notify-item"
        v-for="item in list"
        :key="item.id"
        :class="{ unread: !item.is_read }"
        @click="goToRecord(item.record_id)"
      >
        <van-image
          round
          width="40px"
          height="40px"
          :src="getFullImgUrl(item.sender_avatar) || systemAvatar"
          class="avatar"
        />
        <div class="info">
          <div class="name">{{ item.sender_name }}</div>
          <div class="content">{{ item.content }}</div>
          <div class="time">{{ formatTime(item.create_time) }}</div>
        </div>
        <div class="red-dot" v-if="!item.is_read"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { showToast } from "vant";
import { getNotificationsApi, markAllReadApi } from "@/apis/notification";

const router = useRouter();
const list = ref([]);
const systemAvatar = "https://api.dicebear.com/7.x/bottts/svg?seed=System";

const fetchList = async () => {
  try {
    const res = await getNotificationsApi();
    if (res.code === 200) list.value = res.data || [];
  } catch (error) {
    console.error(error);
  }
};

const handleReadAll = async () => {
  try {
    const res = await markAllReadApi();
    if (res.code === 200) {
      showToast("已全部已读");
      fetchList();
    }
  } catch (error) {
    console.error(error);
  }
};

const goToRecord = (recordId) => {
  if (recordId) router.push(`/home/detail/${recordId}`);
};

const formatTime = (isoString) => {
  if (!isoString) return "";
  const date = new Date(isoString);
  return `${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")} ${String(date.getHours()).padStart(2, "0")}:${String(date.getMinutes()).padStart(2, "0")}`;
};

const getFullImgUrl = (url) => {
  if (!url) return "";
  if (url.startsWith("http")) return url;
  return `http://127.0.0.1:8000${url}`;
};

onMounted(() => {
  fetchList();
});
</script>

<style scoped>
.notify-page {
  background-color: #121316;
  min-height: 100vh;
  color: #fff;
}
.nav-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
}
.title {
  font-size: 17px;
  font-weight: bold;
}
.read-all {
  font-size: 13px;
  color: #07c160;
  cursor: pointer;
}
.list-container {
  padding: 10px 16px;
}
.notify-item {
  display: flex;
  gap: 12px;
  padding: 16px;
  border-radius: 12px;
  margin-bottom: 12px;
  background-color: #1a1b1f;
  position: relative;
  cursor: pointer;
}
.notify-item.unread {
  background-color: #1e2026;
  border: 1px solid rgba(7, 193, 96, 0.2);
}
.avatar {
  border: 1px solid #333;
  flex-shrink: 0;
}
.info {
  flex: 1;
}
.name {
  font-size: 14px;
  color: #eee;
  font-weight: bold;
  margin-bottom: 4px;
}
.content {
  font-size: 13px;
  color: #aaa;
  margin-bottom: 6px;
}
.time {
  font-size: 11px;
  color: #666;
}
.red-dot {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 8px;
  height: 8px;
  background-color: #ff4d4f;
  border-radius: 50%;
}
</style>
