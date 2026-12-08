<template>
  <div class="user-manage-page">
    <div class="nav-bar">
      <van-icon
        name="arrow-left"
        size="20"
        color="#fff"
        @click="$router.back()"
      />
      <span class="title">用户管理</span>
      <div style="width: 20px"></div>
    </div>

    <div class="list-container">
      <div v-if="loading" class="loading-box">
        <van-loading color="#07c160" size="24px">加载中...</van-loading>
      </div>

      <van-empty v-else-if="userList.length === 0" description="暂无用户" />

      <div v-else class="user-card" v-for="user in userList" :key="user.id">
        <div class="user-info">
          <van-image
            round
            width="40px"
            height="40px"
            :src="getFullImgUrl(user.avatar)"
            class="avatar"
            @error="handleImgError"
          />
          <div class="info">
            <div class="name-row">
              <span class="name">{{ user.nickname }}</span>
              <span v-if="user.role === 1" class="role-tag admin">管理员</span>
              <span v-if="user.status === 0" class="role-tag banned"
                >封禁中</span
              >
            </div>
            <div class="username">@{{ user.username }}</div>

            <div class="ban-time" v-if="user.status === 0">
              <template v-if="user.ban_until">
                {{ formatTime(user.ban_until) }} 解封
              </template>
              <template v-else> 永久封禁 </template>
            </div>
          </div>

          <div class="action-btn" v-if="user.role !== 1">
            <div
              v-if="user.status === 1"
              class="btn-ban"
              @click="openBanSheet(user)"
            >
              封禁
            </div>
            <div v-else class="btn-unban" @click="handleUnban(user)">解封</div>
          </div>
        </div>
      </div>
    </div>

    <van-popup
      v-model:show="showBanSheet"
      position="bottom"
      round
      class="ban-popup"
    >
      <div class="ban-panel">
        <div class="ban-header">选择封禁时长</div>
        <div class="ban-options">
          <div
            v-for="(action, index) in banActions"
            :key="index"
            class="ban-option"
            :class="{ danger: action.days === 0 }"
            @click="onSelectBanDuration(action)"
          >
            {{ action.name }}
          </div>
        </div>
        <div class="ban-cancel" @click="showBanSheet = false">取消</div>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { showToast, showConfirmDialog } from "vant";
import { getAllUsersApi, banUserApi } from "@/apis/user";

const userList = ref([]);
const loading = ref(true);

const showBanSheet = ref(false);
const currentBanUser = ref(null);
const banActions = [
  { name: "封禁 1 天", days: 1 },
  { name: "封禁 3 天", days: 3 },
  { name: "封禁 7 天", days: 7 },
  { name: "封禁 30 天", days: 30 },
  { name: "永久封禁", days: 0 },
];

const fetchUsers = async () => {
  loading.value = true;
  try {
    const res = await getAllUsersApi();
    if (res.code === 200) userList.value = res.data || [];
  } catch (error) {
    if (error.response && error.response.status === 403)
      showToast("无权限访问");
    else showToast("加载失败");
  } finally {
    loading.value = false;
  }
};

const openBanSheet = (user) => {
  currentBanUser.value = user;
  showBanSheet.value = true;
};

const onSelectBanDuration = async (action) => {
  showBanSheet.value = false;
  if (!currentBanUser.value) return;
  try {
    const res = await banUserApi(currentBanUser.value.id, action.days);
    if (res.code === 200) {
      showToast(res.message);
      fetchUsers();
    }
  } catch (error) {}
};

const handleUnban = async (user) => {
  try {
    await showConfirmDialog({
      title: "解封用户",
      message: `确定要解封用户「${user.nickname}」吗？`,
      confirmButtonColor: "#07c160",
    });
    const res = await banUserApi(user.id, -1);
    if (res.code === 200) {
      showToast("解封成功");
      fetchUsers();
    }
  } catch (error) {}
};

const formatTime = (isoString) => {
  if (!isoString) return "";
  const date = new Date(isoString);
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, "0");
  const d = String(date.getDate()).padStart(2, "0");
  const h = String(date.getHours()).padStart(2, "0");
  const min = String(date.getMinutes()).padStart(2, "0");
  return `${y}-${m}-${d} ${h}:${min}`;
};

const getFullImgUrl = (url) => {
  if (!url) return "https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg";
  if (url.startsWith("http")) return url;
  return `http://127.0.0.1:8000${url}`;
};
const handleImgError = (e) => {
  e.target.src = "https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg";
};

onMounted(() => {
  fetchUsers();
});
</script>

<style scoped>
.user-manage-page {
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

.user-card {
  background-color: #1a1b1f;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 12px;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}
.avatar {
  border: 1px solid #333;
  flex-shrink: 0;
}
.info {
  flex: 1;
  overflow: hidden;
}

.name-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}
.name {
  font-size: 15px;
  color: #eee;
  font-weight: bold;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 100px;
}
.username {
  font-size: 12px;
  color: #666;
}

.ban-time {
  font-size: 11px;
  color: #ff4d4f;
  margin-top: 6px;
  background-color: rgba(255, 77, 79, 0.1);
  display: inline-block;
  padding: 2px 6px;
  border-radius: 4px;
}

.role-tag {
  font-size: 10px;
  padding: 1px 4px;
  border-radius: 4px;
}
.role-tag.admin {
  color: #e59e54;
  border: 1px solid #e59e54;
}
.role-tag.banned {
  color: #ff4d4f;
  border: 1px solid #ff4d4f;
  background-color: rgba(255, 77, 79, 0.1);
}

.action-btn {
  flex-shrink: 0;
}
.btn-ban {
  font-size: 12px;
  color: #ff4d4f;
  border: 1px solid rgba(255, 77, 79, 0.4);
  background-color: rgba(255, 77, 79, 0.1);
  padding: 6px 14px;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.2s;
}
.btn-ban:active {
  background-color: rgba(255, 77, 79, 0.2);
}
.btn-unban {
  font-size: 12px;
  color: #07c160;
  border: 1px solid rgba(7, 193, 96, 0.4);
  background-color: rgba(7, 193, 96, 0.1);
  padding: 6px 14px;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.2s;
}
.btn-unban:active {
  background-color: rgba(7, 193, 96, 0.2);
}

.ban-popup {
  background-color: transparent !important;
}
.ban-panel {
  background-color: #121316;
  padding: 16px;
  padding-bottom: calc(16px + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 12px;
  border-radius: 20px 20px 0 0;
}
.ban-header {
  text-align: center;
  color: #666;
  font-size: 13px;
  padding-bottom: 8px;
}
.ban-options {
  display: flex;
  flex-direction: column;
  gap: 1px;
  background-color: #2a2b30;
  border-radius: 16px;
  overflow: hidden;
}
.ban-option {
  background-color: #1a1b1f;
  padding: 16px 0;
  text-align: center;
  font-size: 16px;
  color: #eee;
  cursor: pointer;
  transition: background-color 0.1s;
}
.ban-option:active {
  background-color: #2a2b30;
}
.ban-option.danger {
  color: #ff4d4f;
  font-weight: bold;
}
.ban-cancel {
  background-color: #1a1b1f;
  padding: 16px 0;
  text-align: center;
  font-size: 16px;
  color: #888;
  border-radius: 16px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.1s;
}
.ban-cancel:active {
  background-color: #2a2b30;
}
</style>
