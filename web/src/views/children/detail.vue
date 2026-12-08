<template>
  <div class="detail-page">
    <!-- 顶部导航 -->
    <div class="nav-bar">
      <div class="nav-left" @click="$router.back()">
        <van-icon name="arrow-left" size="20" color="#fff" />
      </div>
      <span class="title">战绩详情</span>
      <div class="nav-right">
        <div
          v-if="recordInfo && recordInfo.is_mine"
          class="delete-circle"
          @click="handleDeleteRecord"
        >
          <van-icon name="delete-o" size="18" color="#ff4d4f" />
        </div>
      </div>
    </div>

    <div v-if="loading" class="loading-box">
      <van-loading color="#07c160" size="24px">加载中...</van-loading>
    </div>

    <div v-else-if="recordInfo" class="scroll-content">
      <!-- 用户信息 -->
      <div class="user-section">
        <van-image
          round
          width="44px"
          height="44px"
          :src="recordInfo.avatar || defaultAvatar"
          class="avatar"
        />
        <div class="user-text">
          <div class="username">{{ recordInfo.username }}</div>
          <div class="time">{{ formatTime(recordInfo.create_time) }}</div>
        </div>
        <div class="mode-tag">{{ recordInfo.mode_name }}</div>
      </div>

      <!-- 标题与正文 -->
      <div class="post-content">
        <h1 class="title">{{ recordInfo.title }}</h1>
        <p class="desc">{{ recordInfo.description }}</p>
      </div>

      <!-- 轮播图 -->
      <div
        class="swipe-container"
        v-if="recordInfo.images && recordInfo.images.length > 0"
      >
        <van-swipe
          class="my-swipe"
          :autoplay="0"
          indicator-color="#07c160"
          :show-indicators="recordInfo.images.length > 1"
        >
          <van-swipe-item
            v-for="(img, index) in recordInfo.images"
            :key="index"
          >
            <div class="img-wrapper">
              <img
                :src="getFullImgUrl(img)"
                alt="战绩截图"
                class="swipe-img"
                @error="handleImgError"
              />
            </div>
          </van-swipe-item>
        </van-swipe>
      </div>

      <!-- 互动数据 -->
      <div class="action-bar">
        <div
          class="action-item"
          :class="{ liked: recordInfo.is_liked }"
          @click="handleLike"
        >
          <van-icon :name="recordInfo.is_liked ? 'like' : 'like-o'" size="22" />
          <span>{{ recordInfo.likes_count }}</span>
        </div>
        <div
          class="action-item"
          :class="{ collected: recordInfo.is_collected }"
          @click="handleCollect"
        >
          <van-icon
            :name="recordInfo.is_collected ? 'star' : 'star-o'"
            size="22"
          />
          <span>{{ recordInfo.is_collected ? "已收藏" : "收藏" }}</span>
        </div>
      </div>

      <div class="divider"></div>

      <!-- 评论区 -->
      <div class="comment-section">
        <div class="c-header">
          共 {{ recordInfo.comments_count ?? 0 }} 条评论
        </div>
        <div v-if="comments.length === 0" class="c-empty">
          还没有评论，快来抢沙发吧~
        </div>

        <div v-else>
          <div
            v-for="parent in rootComments"
            :key="parent.id"
            class="c-item parent-item"
            @touchstart="onTouchStart(parent)"
            @touchend="onTouchEnd"
            @touchmove="onTouchEnd"
          >
            <van-image
              round
              width="32px"
              height="32px"
              :src="parent.avatar || defaultAvatar"
              class="c-avatar"
            />
            <!-- 🌟 修复：点击整个内容区域触发回复 -->
            <div class="c-body" @click.stop="startReply(parent)">
              <div class="c-name">{{ parent.username }}</div>
              <div class="c-text">{{ parent.content }}</div>
              <div class="c-bottom-row">
                <span class="c-time">{{ formatTime(parent.create_time) }}</span>
                <span class="reply-btn">回复</span>
              </div>

              <!-- 楼中楼列表 -->
              <div v-if="getReplies(parent.id).length > 0" class="reply-list">
                <div
                  v-for="reply in getReplies(parent.id)"
                  :key="reply.id"
                  class="reply-item"
                  @touchstart.stop="onTouchStart(reply)"
                  @touchend.stop="onTouchEnd"
                  @touchmove.stop="onTouchEnd"
                >
                  <van-image
                    round
                    width="24px"
                    height="24px"
                    :src="reply.avatar || defaultAvatar"
                    class="c-avatar"
                  />
                  <!-- 🌟 修复：点击回复内容区域触发回复 -->
                  <div
                    class="c-body"
                    @click.stop="startReply(reply, parent.id)"
                  >
                    <div class="c-name">
                      {{ reply.username }}
                      <span v-if="reply.reply_to_name" class="reply-to"
                        >回复 {{ reply.reply_to_name }}</span
                      >:
                    </div>
                    <div class="c-text">{{ reply.content }}</div>
                    <div class="c-bottom-row">
                      <span class="c-time">{{
                        formatTime(reply.create_time)
                      }}</span>
                      <span class="reply-btn">回复</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 长按菜单 -->
    <van-action-sheet
      v-model:show="showActionSheet"
      :actions="actionList"
      cancel-text="取消"
      close-on-click-action
      @select="onSelectAction"
    />

    <!-- 底部输入框 -->
    <div class="bottom-input-bar">
      <div class="input-wrap" :class="{ replying: replyTarget }">
        <div v-if="replyTarget" class="reply-tip">
          <span>回复 @{{ replyTarget.username }}</span>
          <van-icon name="cross" size="12" @click="cancelReply" />
        </div>
        <van-field
          v-model="commentText"
          :placeholder="replyTarget ? '回复中...' : '说点什么...'"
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
        :loading="isSubmitting"
        >发送</van-button
      >
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { showToast, showConfirmDialog } from "vant";
import request from "../../utils/request";
import { deleteCommentApi, deleteRecordApi } from "@/apis/record";

const route = useRoute();
const router = useRouter();
const defaultAvatar = "https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg";

const loading = ref(true);
const recordInfo = ref(null);
const comments = ref([]);
const commentText = ref("");
const isSubmitting = ref(false);

// 长按菜单
const showActionSheet = ref(false);
const currentLongPressComment = ref(null);
const actionList = ref([]);
let touchTimer = null;

// 楼中楼回复
const replyTarget = ref(null);
const replyParentId = ref(null);

const rootComments = computed(() => comments.value.filter((c) => !c.parent_id));
const getReplies = (pid) => comments.value.filter((c) => c.parent_id === pid);

const fetchDetail = async () => {
  const id = route.params.id;
  try {
    const res = await request.get(`/api/records/${id}`);
    if (res.code === 200) recordInfo.value = res.data;
    fetchComments(id);
  } catch (error) {
    showToast("获取详情失败");
  } finally {
    loading.value = false;
  }
};

const fetchComments = async (id) => {
  try {
    const res = await request.get(`/api/records/${id}/comments`);
    if (res.code === 200) comments.value = res.data;
  } catch (error) {
    console.error(error);
  }
};

const startReply = (comment, parentId = null) => {
  replyTarget.value = comment;
  replyParentId.value = parentId ?? comment.id;
  // 可选：点击回复时自动聚焦输入框（如果需要，可以加个 ref 来处理）
};

const cancelReply = () => {
  replyTarget.value = null;
  replyParentId.value = null;
};

const handleDeleteRecord = async () => {
  try {
    await showConfirmDialog({
      title: "删除战绩",
      message: "确定要删除这条战绩吗？删除后无法恢复。",
      confirmButtonColor: "#ff4d4f",
    });
    const res = await deleteRecordApi(recordInfo.value.id);
    if (res.code === 200) {
      showToast("删除成功");
      setTimeout(() => router.back(), 800);
    }
  } catch (error) {}
};

const handleImgError = (e) => {
  e.target.src = "https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg";
};

const onTouchStart = (comment) => {
  touchTimer = setTimeout(() => {
    currentLongPressComment.value = comment;
    actionList.value = [{ name: "复制文本", value: "copy" }];
    if (comment.is_mine) {
      actionList.value.push({
        name: "删除评论",
        value: "delete",
        color: "#ff4d4f",
      });
    }
    showActionSheet.value = true;
  }, 600);
};

const onTouchEnd = () => {
  if (touchTimer) {
    clearTimeout(touchTimer);
    touchTimer = null;
  }
};

const onSelectAction = (action) => {
  if (action.value === "copy") copyText(currentLongPressComment.value.content);
  else if (action.value === "delete")
    confirmDeleteComment(currentLongPressComment.value.id);
};

const copyText = (text) => {
  if (navigator.clipboard) {
    navigator.clipboard.writeText(text).then(() => showToast("已复制"));
  } else {
    const textArea = document.createElement("textarea");
    textArea.value = text;
    document.body.appendChild(textArea);
    textArea.select();
    document.execCommand("copy");
    document.body.removeChild(textArea);
    showToast("已复制");
  }
};

const confirmDeleteComment = async (commentId) => {
  try {
    await showConfirmDialog({
      title: "删除评论",
      message: "确定要删除这条评论吗？",
      confirmButtonColor: "#ff4d4f",
    });
    const res = await deleteCommentApi(recordInfo.value.id, commentId);
    if (res.code === 200) {
      showToast("删除成功");
      recordInfo.value.comments_count = Math.max(
        0,
        recordInfo.value.comments_count - 1,
      );
      fetchComments(recordInfo.value.id);
    }
  } catch (error) {}
};

const handleLike = async () => {
  try {
    const res = await request.post(`/api/records/${recordInfo.value.id}/like`);
    if (res.code === 200) {
      recordInfo.value.is_liked = res.data.is_liked;
      recordInfo.value.likes_count += res.data.is_liked ? 1 : -1;
    }
  } catch (error) {
    console.error(error);
  }
};

const handleCollect = async () => {
  try {
    const res = await request.post(
      `/api/records/${recordInfo.value.id}/collect`,
    );
    if (res.code === 200) {
      recordInfo.value.is_collected = res.data.is_collected;
      showToast(res.message);
    }
  } catch (error) {
    console.error(error);
  }
};

const submitComment = async () => {
  if (!commentText.value.trim()) return showToast("请输入内容");
  isSubmitting.value = true;
  try {
    const payload = {
      content: commentText.value,
      parent_id: replyParentId.value ?? null,
      reply_to_user_id: replyTarget.value ? replyTarget.value.id : null, // 后端接收被回复者 id
    };
    const res = await request.post(
      `/api/records/${recordInfo.value.id}/comment`,
      payload,
    );
    if (res.code === 200) {
      showToast("评论成功");
      commentText.value = "";
      cancelReply();
      recordInfo.value.comments_count += 1;
      fetchComments(recordInfo.value.id);
    }
  } catch (error) {
    console.error(error);
  } finally {
    isSubmitting.value = false;
  }
};

const formatTime = (isoString) => {
  if (!isoString) return "";
  const date = new Date(isoString);
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")} ${String(date.getHours()).padStart(2, "0")}:${String(date.getMinutes()).padStart(2, "0")}`;
};

const getFullImgUrl = (url) => {
  if (url.startsWith("http")) return url;
  return `http://127.0.0.1:8000${url}`;
};

onMounted(() => {
  fetchDetail();
});
</script>

<style scoped>
/* ===== 底部输入框及回复提示样式 ===== */
.bottom-input-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  width: 100%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  padding-bottom: calc(12px + env(safe-area-inset-bottom));
  background-color: #1a1b1f;
  border-top: 1px solid #2a2b30;
  box-sizing: border-box;
  z-index: 100;
}
.input-wrap {
  flex: 1;
  background-color: #121316;
  border-radius: 20px;
  padding: 2px 16px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 40px;
  transition: all 0.2s;
}
.input-wrap.replying {
  border-radius: 12px;
  background-color: #1e1f24;
  padding: 6px 12px;
}

.reply-tip {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #07c160;
  padding-bottom: 6px;
  border-bottom: 1px solid #333;
  margin-bottom: 4px;
}
.reply-tip .van-icon {
  color: #888;
  cursor: pointer;
}

:deep(.c-field) {
  background: transparent;
  padding: 8px 0;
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

/* ===== 评论内容区域点击样式 ===== */
.c-body {
  flex: 1;
  cursor: pointer; /* 提示用户可以点击 */
}
.c-body:hover {
  opacity: 0.9; /* 轻微反馈 */
}

/* 原有其他样式保持不变 */
.detail-page {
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
.nav-left {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: flex-start;
  cursor: pointer;
}
.title {
  font-size: 17px;
  font-weight: bold;
  flex: 1;
  text-align: center;
}
.nav-right {
  width: 36px;
  height: 36px;
  display: flex;
  justify-content: flex-end;
  align-items: center;
}
.delete-circle {
  width: 32px;
  height: 32px;
  background: rgba(255, 77, 79, 0.1);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}
.delete-circle:active {
  background: rgba(255, 77, 79, 0.2);
  transform: scale(0.9);
}
.loading-box {
  display: flex;
  justify-content: center;
  padding-top: 100px;
}
.scroll-content {
  padding: 0 20px 80px 20px;
}
.user-section {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}
.avatar {
  border: 1px solid #333;
}
.user-text {
  flex: 1;
}
.username {
  font-size: 16px;
  color: #eee;
  font-weight: bold;
  margin-bottom: 4px;
}
.time {
  font-size: 12px;
  color: #666;
}
.mode-tag {
  font-size: 12px;
  color: #07c160;
  border: 1px solid rgba(7, 193, 96, 0.3);
  padding: 2px 8px;
  border-radius: 4px;
}
.post-content {
  margin-bottom: 20px;
}
.title {
  font-size: 20px;
  font-weight: bold;
  line-height: 1.4;
  margin: 0 0 12px 0;
  color: #fff;
}
.desc {
  font-size: 15px;
  color: #aaa;
  line-height: 1.6;
  margin: 0;
  white-space: pre-wrap;
}
.swipe-container {
  margin-bottom: 20px;
  border-radius: 12px;
  overflow: hidden;
  background-color: #000;
}
.my-swipe {
  width: 100%;
  height: 400px;
}
.img-wrapper {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #000;
}
.swipe-img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
.action-bar {
  display: flex;
  gap: 30px;
  padding: 10px 0 20px 0;
}
.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  color: #888;
  font-size: 12px;
  cursor: pointer;
  transition: color 0.2s;
}
.action-item.liked {
  color: #07c160;
}
.action-item.collected {
  color: #e59e54;
}
.divider {
  height: 1px;
  background-color: #2a2b30;
  margin: 0 0 20px 0;
}
.comment-section {
  margin-bottom: 20px;
}
.c-header {
  font-size: 15px;
  font-weight: bold;
  margin-bottom: 16px;
  color: #eee;
}
.c-empty {
  text-align: center;
  color: #666;
  font-size: 13px;
  padding: 30px 0;
}
.c-item {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  user-select: none;
  -webkit-touch-callout: none;
}
.parent-item {
  border-bottom: 1px solid #222;
  padding-bottom: 16px;
}
.c-avatar {
  border: 1px solid #333;
  flex-shrink: 0;
}
.c-body {
  flex: 1;
}
.c-name {
  font-size: 13px;
  color: #888;
  margin-bottom: 6px;
}
.reply-to {
  color: #aaa;
  margin: 0 4px;
}
.c-text {
  font-size: 14px;
  color: #ddd;
  line-height: 1.5;
  margin-bottom: 6px;
  word-break: break-all;
}
.c-bottom-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.c-time {
  font-size: 11px;
  color: #555;
}
.reply-btn {
  font-size: 12px;
  color: #888;
  cursor: pointer;
}
.reply-btn:active {
  color: #07c160;
}
.reply-list {
  background-color: #1a1b1f;
  padding: 12px;
  border-radius: 8px;
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.reply-item {
  display: flex;
  gap: 10px;
}
</style>
