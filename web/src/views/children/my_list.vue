<template>
  <div class="my-list-page">
    <div class="nav-bar">
      <van-icon
        name="arrow-left"
        size="20"
        color="#fff"
        @click="$router.back()"
      />
      <span class="title">{{ pageTitle }}</span>
      <div style="width: 20px"></div>
    </div>

    <div class="list-container">
      <div v-if="loading" class="loading-box">
        <van-loading color="#07c160" size="24px">加载中...</van-loading>
      </div>

      <van-empty
        v-else-if="listData.length === 0"
        :description="`暂无${pageTitle}数据`"
        image="search"
      />

      <div
        v-else
        class="record-card"
        v-for="item in listData"
        :key="item.id"
        @click="goToDetail(item)"
      >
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
              <!-- 显示审核状态 -->
              <span v-if="item.status === 0" class="audit-tag">审核中</span>
            </div>
            <span class="time">{{ formatTime(item.create_time) }}</span>
          </div>
          <!-- 🌟 核心修复：补上地图标签 -->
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

        <div class="footer">
          <div class="action-icons">
            <span class="icon-item" :class="{ liked: item.is_liked }">
              <van-icon :name="item.is_liked ? 'like' : 'like-o'" size="15" />
              {{ item.likes_count }}
            </span>
            <span class="icon-item">
              <van-icon name="chat-o" size="15" /> {{ item.comments_count }}
            </span>
            <span class="icon-item" :class="{ collected: item.is_collected }">
              <van-icon
                :name="item.is_collected ? 'star' : 'star-o'"
                size="15"
              />
              {{ item.is_collected ? "已收藏" : "收藏" }}
            </span>
          </div>
          <div
            class="status-text"
            :class="item.status === 0 ? 'pending' : 'success'"
          >
            {{ item.status === 0 ? "等待审核" : "查看详情 >" }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { showToast } from "vant";
import { getMyRecordsApi, getMyLikesApi, getMyCollectsApi } from "@/apis/user";

const route = useRoute();
const router = useRouter();
const defaultAvatar = "https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg";

const pageTitle = ref("我的列表");
const listData = ref([]);
const loading = ref(true);

const fetchList = async () => {
  const type = route.query.type;
  try {
    let res = null;
    if (type === "records") {
      pageTitle.value = "我的发布";
      res = await getMyRecordsApi();
    } else if (type === "likes") {
      pageTitle.value = "我的点赞";
      res = await getMyLikesApi();
    } else if (type === "collects") {
      pageTitle.value = "我的收藏";
      res = await getMyCollectsApi();
    }
    if (res && res.code === 200) listData.value = res.data || [];
  } catch (error) {
    showToast("加载失败");
  } finally {
    loading.value = false;
  }
};

const goToDetail = (item) => {
  if (item.status === 0) return showToast("战绩审核中，暂不可见");
  router.push(`/home/detail/${item.id}`);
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
  fetchList();
});
</script>

<style scoped>
.my-list-page {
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
  cursor: pointer;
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
.name-row {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
}
.username {
  font-size: 14px;
  color: #ccc;
}
.time {
  font-size: 11px;
  color: #666;
}
.audit-tag {
  font-size: 10px;
  color: #888;
  border: 1px solid #444;
  padding: 0 4px;
  border-radius: 2px;
}
.mode-tag {
  font-size: 11px;
  color: #07c160;
  background-color: rgba(7, 193, 96, 0.05);
  padding: 2px 6px;
  border-radius: 4px;
  border: 1px solid rgba(7, 193, 96, 0.2);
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
  margin: 0 0 14px 0;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
}
.image-box {
  display: flex;
  gap: 8px;
  margin-bottom: 14px;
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
.footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-top: 1px solid #222;
  padding-top: 12px;
}
.action-icons {
  display: flex;
  gap: 16px;
}
.icon-item {
  font-size: 12px;
  color: #777;
  display: flex;
  align-items: center;
  gap: 4px;
}
.icon-item.liked {
  color: #07c160;
}
.icon-item.collected {
  color: #e59e54;
}
.status-text {
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 2px;
}
.pending {
  color: #e59e54;
}
.success {
  color: #666;
}
</style>
