<template>
  <div class="mine-page">
    <div class="top-card">
      <div class="user-header">
        <div class="avatar-wrap">
          <van-image
            round
            width="100%"
            height="100%"
            :src="getFullImgUrl(userInfo.avatar) || defaultAvatar"
            @error="onImgError"
          />
        </div>
        <div class="info">
          <div class="name-row">
            <span class="name">{{ userInfo.nickname || "加载中..." }}</span>
            <span v-if="userInfo.role === 1" class="role-tag admin"
              >管理员</span
            >
            <span v-else class="role-tag user">普通用户</span>
          </div>
          <div class="id">
            ID: {{ userInfo.id || "---" }} · {{ userInfo.bio || "暂无简介" }}
          </div>
        </div>
        <div class="edit-btn" @click="openEditPopup">编辑</div>
      </div>

      <div class="stats-row">
        <div class="stat-item" @click="goToMyList('records')">
          <div class="num">{{ stats.publish_count }}</div>
          <div class="label">我的发布</div>
        </div>
        <div class="stat-item">
          <div class="num">{{ stats.like_count }}</div>
          <div class="label">获赞</div>
        </div>
        <div class="stat-item" @click="goToMyList('collects')">
          <div class="num">{{ stats.collect_count }}</div>
          <div class="label">收藏</div>
        </div>
      </div>
    </div>

    <div class="menu-group">
      <div class="menu-item" @click="$router.push('/home/notification')">
        <div class="menu-left">
          <van-icon name="chat-o" class="icon green-icon" />
          <span>消息中心</span>
        </div>
        <div class="menu-right">
          <span v-if="unreadCount > 0" class="badge">{{
            unreadCount > 99 ? "99+" : unreadCount
          }}</span>
          <van-icon name="arrow" class="arrow" />
        </div>
      </div>

      <div class="menu-item" @click="goToMyList('records')">
        <div class="menu-left">
          <van-icon name="notes-o" class="icon green-icon" /><span
            >我的发布</span
          >
        </div>
        <van-icon name="arrow" class="arrow" />
      </div>
      <div class="menu-item" @click="goToMyList('likes')">
        <div class="menu-left">
          <van-icon name="like-o" class="icon green-icon" /><span
            >我的点赞</span
          >
        </div>
        <van-icon name="arrow" class="arrow" />
      </div>
      <div class="menu-item" @click="goToMyList('collects')">
        <div class="menu-left">
          <van-icon name="star-o" class="icon green-icon" /><span
            >我的收藏</span
          >
        </div>
        <van-icon name="arrow" class="arrow" />
      </div>
    </div>

    <div class="menu-group" v-if="userInfo.role === 1">
      <div class="menu-item" @click="goToAudit">
        <div class="menu-left">
          <van-icon name="shield-o" class="icon admin-icon" /><span
            >战绩审核</span
          >
        </div>
        <van-icon name="arrow" class="arrow" />
      </div>
      <div class="menu-item" @click="goToCategory">
        <div class="menu-left">
          <van-icon name="apps-o" class="icon admin-icon" /><span
            >分类管理</span
          >
        </div>
        <van-icon name="arrow" class="arrow" />
      </div>
      <div class="menu-item" @click="goToUsers">
        <div class="menu-left">
          <van-icon name="friends-o" class="icon admin-icon" /><span
            >用户管理</span
          >
        </div>
        <van-icon name="arrow" class="arrow" />
      </div>
    </div>

    <div class="menu-group">
      <div class="menu-item" @click="showPasswordPopup = true">
        <div class="menu-left">
          <van-icon name="lock" class="icon" /><span>修改密码</span>
        </div>
        <van-icon name="arrow" class="arrow" />
      </div>
    </div>

    <div class="logout-btn" @click="handleLogout">退出登录</div>

    <!-- 🌟 终极暗黑版：修改密码底部弹窗 -->
    <van-popup
      v-model:show="showPasswordPopup"
      position="bottom"
      round
      class="custom-pwd-popup"
    >
      <div class="pwd-container">
        <div class="pwd-header">
          <span class="cancel" @click="showPasswordPopup = false">取消</span>
          <span class="title">修改密码</span>
          <span
            class="save"
            @click="handleUpdatePassword"
            :class="{ loading: pwdLoading }"
          >
            {{ pwdLoading ? "保存中" : "保存" }}
          </span>
        </div>

        <div class="pwd-body">
          <div class="form-item">
            <label>原密码</label>
            <van-field
              v-model="pwdForm.oldPwd"
              type="password"
              placeholder="请输入原密码"
              :border="false"
            />
          </div>
          <div class="form-item">
            <label>新密码</label>
            <van-field
              v-model="pwdForm.newPwd"
              type="password"
              placeholder="请输入新密码 (6-20位)"
              :border="false"
            />
          </div>
        </div>
      </div>
    </van-popup>

    <!-- 编辑资料弹窗 -->
    <van-popup
      v-model:show="showEditPopup"
      position="bottom"
      round
      class="edit-popup"
    >
      <div class="edit-container">
        <div class="edit-header">
          <span class="cancel" @click="showEditPopup = false">取消</span>
          <span class="title">编辑资料</span>
          <span
            class="save"
            @click="handleSaveProfile"
            :class="{ loading: saving }"
            >{{ saving ? "保存中" : "保存" }}</span
          >
        </div>
        <div class="edit-body">
          <div class="avatar-section">
            <div class="avatar-preview">
              <van-image
                round
                width="100%"
                height="100%"
                fit="cover"
                :src="getFullImgUrl(editForm.avatar) || defaultAvatar"
                @error="onImgError"
              />
            </div>
            <van-uploader
              :after-read="onAvatarRead"
              :max-count="1"
              :max-size="5 * 1024 * 1024"
              @oversize="showToast('图片不能超过5MB')"
            >
              <van-button
                icon="photograph"
                size="small"
                round
                plain
                color="#07c160"
                >从相册上传</van-button
              >
            </van-uploader>
          </div>
          <div class="preset-section">
            <div class="preset-title">或者选择默认头像</div>
            <div class="preset-grid">
              <div
                class="preset-item"
                v-for="(url, index) in presetAvatars"
                :key="index"
                :class="{ active: editForm.avatar === url }"
                @click="selectPresetAvatar(url)"
              >
                <van-image
                  round
                  width="100%"
                  height="100%"
                  fit="cover"
                  :src="url"
                />
              </div>
            </div>
          </div>
          <div class="form-item">
            <label>昵称</label>
            <van-field
              v-model="editForm.nickname"
              placeholder="输入你的新昵称"
              :border="false"
            />
          </div>
          <div class="form-item">
            <label>简介</label>
            <van-field
              v-model="editForm.bio"
              type="textarea"
              rows="3"
              placeholder="介绍一下自己吧..."
              :border="false"
            />
          </div>
        </div>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { showToast } from "vant";
import {
  getUserProfileApi,
  updateProfileApi,
  updatePasswordApi,
} from "@/apis/user";
import { uploadImageApi } from "@/apis/record";
import { getUnreadCountApi } from "@/apis/notification";

const router = useRouter();
const defaultAvatar = "https://api.dicebear.com/7.x/adventurer/svg?seed=Felix";

const userInfo = ref({
  id: "",
  username: "",
  nickname: "",
  avatar: "",
  bio: "",
  role: 0,
});
const stats = ref({ publish_count: 0, like_count: 0, collect_count: 0 });

const unreadCount = ref(0);

// 密码弹窗状态
const showPasswordPopup = ref(false);
const pwdLoading = ref(false);
const pwdForm = reactive({ oldPwd: "", newPwd: "" });

// 资料弹窗状态
const showEditPopup = ref(false);
const saving = ref(false);
const editForm = reactive({ nickname: "", bio: "", avatar: "" });

const presetAvatars = [
  "https://api.dicebear.com/7.x/adventurer/svg?seed=Felix",
  "https://api.dicebear.com/7.x/adventurer/svg?seed=Bandit",
  "https://api.dicebear.com/7.x/adventurer/svg?seed=Peanut",
  "https://api.dicebear.com/7.x/adventurer/svg?seed=Bella",
  "https://api.dicebear.com/7.x/adventurer/svg?seed=Milo",
  "https://api.dicebear.com/7.x/adventurer/svg?seed=Zoe",
  "https://api.dicebear.com/7.x/bottts/svg?seed=Shadow",
  "https://api.dicebear.com/7.x/bottts/svg?seed=Spark",
];

const fetchProfile = async () => {
  try {
    const res = await getUserProfileApi();
    if (res.code === 200) {
      userInfo.value = res.data;
      stats.value = {
        publish_count: res.data.publish_count,
        like_count: res.data.like_count,
        collect_count: res.data.collect_count,
      };
    }
  } catch (error) {
    console.error(error);
  }
};

const fetchUnread = async () => {
  try {
    const res = await getUnreadCountApi();
    if (res.code === 200) unreadCount.value = res.data.count;
  } catch (error) {
    console.error(error);
  }
};

const handleUpdatePassword = async () => {
  if (!pwdForm.oldPwd || !pwdForm.newPwd) return showToast("请填写完整");
  if (pwdForm.newPwd.length < 6) return showToast("新密码不能少于6位");

  pwdLoading.value = true;
  try {
    const res = await updatePasswordApi({
      old_password: pwdForm.oldPwd,
      new_password: pwdForm.newPwd,
    });
    if (res.code === 200) {
      showToast(res.message);
      showPasswordPopup.value = false;
      // 延迟一下再退出，让用户看清提示
      setTimeout(() => {
        handleLogout();
      }, 1000);
    }
  } catch (error) {
    console.error(error);
  } finally {
    pwdLoading.value = false;
  }
};

const openEditPopup = () => {
  editForm.nickname = userInfo.value.nickname;
  editForm.bio = userInfo.value.bio || "";
  editForm.avatar = userInfo.value.avatar || "";
  showEditPopup.value = true;
};

const selectPresetAvatar = (url) => {
  editForm.avatar = url;
};

const onAvatarRead = async (file) => {
  file.status = "uploading";
  file.message = "上传中...";
  const formData = new FormData();
  formData.append("file", file.file);
  try {
    const res = await uploadImageApi(formData);
    if (res.code === 200) {
      file.status = "done";
      editForm.avatar = res.data.url;
      showToast("图片上传成功");
    }
  } catch (error) {
    file.status = "failed";
    file.message = "上传失败";
    showToast("头像上传失败");
  }
};

const handleSaveProfile = async () => {
  if (!editForm.nickname.trim()) return showToast("昵称不能为空");
  saving.value = true;
  try {
    const res = await updateProfileApi({
      nickname: editForm.nickname,
      bio: editForm.bio,
      avatar: editForm.avatar,
    });
    if (res.code === 200) {
      showToast("资料更新成功");
      showEditPopup.value = false;
      fetchProfile();
    }
  } catch (error) {
  } finally {
    saving.value = false;
  }
};

const goToMyList = (type) => router.push(`/home/my-list?type=${type}`);
const goToAudit = () =>
  userInfo.value.role === 1
    ? router.push("/home/admin/audit")
    : showToast("无权限");
const goToCategory = () =>
  userInfo.value.role === 1
    ? router.push("/home/admin/category")
    : showToast("无权限");
const goToUsers = () =>
  userInfo.value.role === 1
    ? router.push("/home/admin/users")
    : showToast("无权限");

const handleLogout = () => {
  localStorage.removeItem("token");
  localStorage.removeItem("token1");
  showToast({ type: "success", message: "已退出登录" });
  setTimeout(() => {
    router.replace("/login");
  }, 800);
};

const onImgError = (e) => {
  e.target.src = defaultAvatar;
};
const getFullImgUrl = (url) => {
  if (!url) return "";
  if (url.startsWith("http") || url.startsWith("data:")) return url;
  return `http://127.0.0.1:8000${url}`;
};

onMounted(() => {
  fetchProfile();
  fetchUnread();
});
</script>

<style scoped>
/* 保持原有基础样式 */
.mine-page {
  background-color: #121316;
  min-height: 100vh;
  padding: 15px;
  color: #ffffff;
  padding-bottom: 100px;
}
.top-card {
  background: linear-gradient(180deg, #2a2b30 0%, #1e1e1e 100%);
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 20px;
}
.user-header {
  display: flex;
  align-items: center;
  margin-bottom: 24px;
}
.avatar-wrap {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  border: 2px solid #07c160;
  overflow: hidden;
  box-shadow: 0 0 10px rgba(7, 193, 96, 0.2);
  flex-shrink: 0;
}
.avatar-wrap :deep(.van-image) {
  border-radius: 50%;
}
.info {
  flex: 1;
  margin-left: 14px;
  overflow: hidden;
}
.name-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}
.name {
  font-size: 18px;
  font-weight: bold;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 120px;
}
.role-tag {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
  flex-shrink: 0;
}
.role-tag.admin {
  color: #e59e54;
  border: 1px solid #e59e54;
  background-color: rgba(229, 158, 84, 0.1);
}
.role-tag.user {
  color: #07c160;
  border: 1px solid rgba(7, 193, 96, 0.4);
  background-color: rgba(7, 193, 96, 0.05);
}
.id {
  font-size: 12px;
  color: #888;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.edit-btn {
  font-size: 12px;
  color: #07c160;
  border: 1px solid #07c160;
  padding: 4px 12px;
  border-radius: 20px;
  background-color: rgba(7, 193, 96, 0.05);
  cursor: pointer;
  flex-shrink: 0;
}
.stats-row {
  display: flex;
  align-items: center;
}
.stat-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  cursor: pointer;
}
.num {
  font-size: 22px;
  font-weight: bold;
  color: #07c160;
  margin-bottom: 4px;
  font-family: Arial, sans-serif;
}
.label {
  font-size: 12px;
  color: #888;
}
.menu-group {
  background-color: #1e1e1e;
  border-radius: 16px;
  margin-bottom: 15px;
  overflow: hidden;
}
.menu-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #2a2a2a;
  cursor: pointer;
  transition: background-color 0.2s;
}
.menu-item:last-child {
  border-bottom: none;
}
.menu-item:active {
  background-color: #25262b;
}
.menu-left {
  display: flex;
  align-items: center;
  font-size: 15px;
  color: #ddd;
}
.icon {
  font-size: 18px;
  color: #888;
  margin-right: 12px;
}
.green-icon {
  color: #07c160;
}
.admin-icon {
  color: #e59e54;
}
.arrow {
  color: #555;
  font-size: 14px;
}
.menu-right {
  display: flex;
  align-items: center;
}
.badge {
  background-color: #ff4d4f;
  color: #fff;
  font-size: 10px;
  padding: 0 6px;
  height: 16px;
  line-height: 16px;
  border-radius: 8px;
  margin-right: 8px;
}
.logout-btn {
  background-color: #1e1e1e;
  color: #ff4d4f;
  text-align: center;
  padding: 14px 0;
  border-radius: 16px;
  font-size: 15px;
  margin-top: 20px;
  cursor: pointer;
}
.logout-btn:active {
  background-color: #252525;
}

/* 🌟 核心：全量暗黑风修改密码弹窗 */
:deep(.custom-pwd-popup) {
  background-color: #1a1b1f;
}
.pwd-container {
  display: flex;
  flex-direction: column;
  padding: 16px 20px 40px;
}
.pwd-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 20px;
  border-bottom: 1px solid #2a2b30;
  margin-bottom: 24px;
}
.pwd-header .title {
  font-size: 16px;
  font-weight: bold;
  color: #eee;
}
.pwd-header .cancel {
  color: #888;
  font-size: 14px;
  cursor: pointer;
  padding: 4px;
}
.pwd-header .save {
  color: #07c160;
  font-size: 14px;
  font-weight: bold;
  cursor: pointer;
  padding: 4px;
}
.pwd-header .save.loading {
  color: #555;
}
.pwd-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 编辑资料弹窗样式 */
:deep(.edit-popup) {
  background-color: #1a1b1f;
}
.edit-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  padding: 16px 20px 30px;
}
.edit-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 16px;
  border-bottom: 1px solid #2a2b30;
  margin-bottom: 20px;
}
.edit-header .title {
  font-size: 16px;
  font-weight: bold;
  color: #eee;
}
.edit-header .cancel {
  color: #888;
  font-size: 14px;
  cursor: pointer;
}
.edit-header .save {
  color: #07c160;
  font-size: 14px;
  font-weight: bold;
  cursor: pointer;
}
.edit-header .save.loading {
  color: #555;
}
.edit-body {
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow-y: auto;
}
.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}
.avatar-preview {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  border: 2px solid #333;
  overflow: hidden;
}
.preset-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.preset-title {
  font-size: 13px;
  color: #888;
  text-align: center;
  margin-top: 10px;
}
.preset-grid {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
}
.preset-item {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  border: 2px solid transparent;
  cursor: pointer;
  transition: all 0.2s;
  background-color: #2a2b30;
  overflow: hidden;
}
.preset-item.active {
  border-color: #07c160;
  box-shadow: 0 0 8px rgba(7, 193, 96, 0.4);
}
.form-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.form-item label {
  font-size: 14px;
  color: #aaa;
  padding-left: 4px;
}

/* 通用深色输入框 */
:deep(.van-field) {
  background-color: #121316;
  border-radius: 8px;
  padding: 14px 16px;
}
:deep(.van-field__control) {
  color: #fff;
  font-size: 14px;
}
:deep(.van-field__control::placeholder) {
  color: #555;
}
</style>
