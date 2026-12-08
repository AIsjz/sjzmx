<template>
  <div class="home-index">
    <div class="top-header">
      <div class="header-placeholder"></div>
      <h2 class="page-title">三角洲战绩广场</h2>
      <van-icon name="search" size="20" color="#fff" class="search-icon" />
    </div>

    <div class="filter-scroll">
      <div
        class="filter-item"
        v-for="item in filterList"
        :key="item.value"
        :class="{ active: currentFilter === item.value }"
        @click="changeFilter(item.value)"
      >
        {{ item.text }}
      </div>
    </div>

    <div class="list-container">
      <van-list
        v-model:loading="loading"
        :finished="finished"
        finished-text="没有更多战绩了"
        @load="onLoad"
        :immediate-check="false"
      >
        <div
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
                <span v-if="item.status === 0" class="audit-tag">审核中</span>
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

          <div class="footer">
            <div class="action-icons">
              <span
                class="icon-item"
                :class="{ liked: item.is_liked }"
                @click.stop="handleLike(item)"
              >
                <van-icon :name="item.is_liked ? 'like' : 'like-o'" size="15" />
                {{ item.likes_count }}
              </span>
              <span class="icon-item" @click.stop="openComment(item)">
                <van-icon name="chat-o" size="15" /> {{ item.comments_count }}
              </span>
              <span
                class="icon-item"
                :class="{ collected: item.is_collected }"
                @click.stop="handleCollect(item)"
              >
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
      </van-list>
    </div>

    <van-back-top
      target=".main-content"
      right="20"
      bottom="90"
      class="custom-back-top"
    />

    <!-- 评论弹窗 -->
    <van-popup
      v-model:show="showCommentPopup"
      position="bottom"
      round
      :style="{ height: '65%' }"
      class="custom-comment-popup"
    >
      <div class="comment-wrapper">
        <div class="c-header">
          <span class="c-title"
            >评论 ({{ currentRecord?.comments_count || 0 }})</span
          >
          <div class="c-close" @click="showCommentPopup = false">
            <van-icon name="cross" size="16" color="#888" />
          </div>
        </div>
        <div class="c-list">
          <div v-if="comments.length === 0" class="c-empty">
            <van-icon name="chat-o" size="40" color="#333" />
            <p>暂无评论，快来抢沙发吧</p>
          </div>
          <div v-for="c in comments" :key="c.id" class="c-item">
            <van-image
              round
              width="32px"
              height="32px"
              :src="c.avatar || defaultAvatar"
              class="c-avatar"
            />
            <div class="c-body">
              <div class="c-name">{{ c.username }}</div>
              <div class="c-text">{{ c.content }}</div>
            </div>
          </div>
        </div>
        <div class="c-input-bar">
          <div class="input-wrap">
            <van-field
              v-model="commentText"
              placeholder="说点什么..."
              :border="false"
              class="c-field"
              @keyup.enter="submitComment"
            />
          </div>
          <van-button
            color="#07c160"
            size="small"
            round
            class="c-send-btn"
            @click="submitComment"
            >发送</van-button
          >
        </div>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { showToast } from "vant";
import {
  getRecordListApi,
  getMapListApi,
  toggleLikeApi,
  toggleCollectApi,
  getCommentsApi,
  addCommentApi,
} from "@/apis/record";

const router = useRouter();
const defaultAvatar = "https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg";

const filterList = ref([{ text: "全部", value: "all" }]);
const currentFilter = ref("all");

const listData = ref([]);
const loading = ref(false);
const finished = ref(false);
const page = ref(1);
const size = ref(10);

const showCommentPopup = ref(false);
const currentRecord = ref(null);
const comments = ref([]);
const commentText = ref("");

const fetchMaps = async () => {
  try {
    const res = await getMapListApi();
    if (res.code === 200 && res.data) {
      filterList.value = [{ text: "全部", value: "all" }, ...res.data];
    }
  } catch (error) {
    console.error(error);
  }
};

const onLoad = async () => {
  try {
    const res = await getRecordListApi({
      page: page.value,
      size: size.value,
      mode_name: currentFilter.value === "all" ? "" : currentFilter.value,
    });
    if (res.code === 200) {
      const newData = res.data || [];
      if (page.value === 1) {
        listData.value = newData;
      } else {
        listData.value = [...listData.value, ...newData];
      }
      if (newData.length < size.value) {
        finished.value = true;
      } else {
        page.value++;
      }
    }
  } catch (error) {
    console.error("获取列表失败:", error);
    finished.value = true;
  } finally {
    loading.value = false;
  }
};

const changeFilter = (val) => {
  if (currentFilter.value === val) return;
  currentFilter.value = val;
  page.value = 1;
  finished.value = false;
  listData.value = [];
  loading.value = true;
  onLoad();
};

const goToDetail = (item) => {
  if (item.status === 0) return showToast("战绩审核中，暂不可见");
  router.push(`/home/detail/${item.id}`);
};

const handleLike = async (item) => {
  try {
    const res = await toggleLikeApi(item.id);
    if (res.code === 200) {
      item.is_liked = res.data.is_liked;
      item.likes_count += res.data.is_liked ? 1 : -1;
    }
  } catch (error) {
    console.error(error);
  }
};

const handleCollect = async (item) => {
  try {
    const res = await toggleCollectApi(item.id);
    if (res.code === 200) {
      item.is_collected = res.data.is_collected;
    }
  } catch (error) {
    console.error(error);
  }
};

const openComment = async (item) => {
  currentRecord.value = item;
  showCommentPopup.value = true;
  comments.value = [];
  try {
    const res = await getCommentsApi(item.id);
    if (res.code === 200) comments.value = res.data;
  } catch (error) {
    console.error(error);
  }
};

const submitComment = async () => {
  if (!commentText.value.trim()) return showToast("请输入内容");
  try {
    const res = await addCommentApi(currentRecord.value.id, {
      content: commentText.value,
    });
    if (res.code === 200) {
      showToast("评论成功");
      commentText.value = "";
      currentRecord.value.comments_count += 1;
      openComment(currentRecord.value);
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
  fetchMaps();
  loading.value = true;
  onLoad();
});
</script>

<style scoped>
/* 保持原有所有样式 */
.home-index {
  background-color: #121316;
  min-height: 100vh;
  padding: 0 16px;
  color: #fff;
}
.top-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 0 18px 0;
}
.header-placeholder {
  width: 20px;
}
.page-title {
  margin: 0;
  font-size: 18px;
  font-weight: 500;
  text-align: center;
  flex: 1;
  letter-spacing: 1px;
}
.search-icon {
  cursor: pointer;
}
.filter-scroll {
  display: flex;
  gap: 10px;
  overflow-x: auto;
  padding-bottom: 24px;
  scrollbar-width: none;
}
.filter-scroll::-webkit-scrollbar {
  display: none;
}
.filter-item {
  padding: 8px 16px;
  background-color: #1a1b1f;
  border-radius: 20px;
  font-size: 13px;
  color: #888;
  white-space: nowrap;
  transition: all 0.2s;
  cursor: pointer;
  display: flex;
  align-items: center;
}
.filter-item.active {
  background-color: #2a2b30;
  color: #07c160;
}
.loading-box {
  display: flex;
  justify-content: center;
  padding: 40px 0;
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
  cursor: pointer;
  transition: color 0.2s;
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

:deep(.custom-back-top) {
  width: 40px;
  height: 40px;
  background-color: #1e1f24;
  border: 1px solid #333;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}
:deep(.custom-back-top .van-icon) {
  color: #07c160;
}

:deep(.custom-comment-popup) {
  background-color: #1a1b1f;
  color: #fff;
}
.comment-wrapper {
  display: flex;
  flex-direction: column;
  height: 100%;
  background-color: #1a1b1f;
}
.c-header {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 18px 0;
  border-bottom: 1px solid #2a2b30;
}
.c-title {
  font-size: 15px;
  font-weight: 600;
  color: #eee;
}
.c-close {
  position: absolute;
  right: 20px;
  padding: 4px;
}
.c-list {
  flex: 1;
  overflow-y: auto;
  padding: 16px 20px;
}
.c-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 60px;
}
.c-empty p {
  color: #666;
  font-size: 13px;
  margin-top: 12px;
}
.c-item {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}
.c-avatar {
  border: 1px solid #333;
  flex-shrink: 0;
}
.c-body {
  flex: 1;
  border-bottom: 1px solid rgba(255, 255, 255, 0.03);
  padding-bottom: 12px;
}
.c-name {
  font-size: 13px;
  color: #888;
  margin-bottom: 6px;
}
.c-text {
  font-size: 14px;
  color: #ddd;
  line-height: 1.5;
  word-break: break-all;
}
.c-input-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  padding-bottom: calc(12px + env(safe-area-inset-bottom));
  background-color: #1a1b1f;
  border-top: 1px solid #2a2b30;
}
.input-wrap {
  flex: 1;
  background-color: #121316;
  border-radius: 20px;
  padding: 2px 16px;
  display: flex;
  align-items: center;
}
:deep(.c-field) {
  background: transparent;
  padding: 6px 0;
  color: #fff;
  font-size: 14px;
}
:deep(.c-field .van-field__control) {
  color: #fff;
}
.c-send-btn {
  width: 64px;
  height: 32px;
  font-weight: 600;
  letter-spacing: 1px;
  border: none;
}
</style>
