<template>
  <div class="add-page">
    <div class="nav-bar">
      <van-icon
        name="arrow-left"
        size="20"
        color="#fff"
        @click="$router.back()"
      />
      <span class="title">发布战绩</span>
      <span
        class="submit-btn"
        :class="{ disabled: submitting }"
        @click="onSubmit"
      >
        {{ submitting ? "提交中..." : "提交" }}
      </span>
    </div>

    <div class="form-container">
      <div class="form-card">
        <van-form @submit="onSubmit">
          <van-field
            v-model="formData.title"
            name="title"
            label="标题"
            placeholder="给这局起个标题 (5-50字)"
            :rules="[{ required: true, message: '请填写标题' }]"
          />
          <van-field
            v-model="formData.mode_name"
            is-link
            readonly
            name="mode"
            label="对局模式"
            placeholder="请选择对局模式"
            @click="showModePopup = true"
          />
          <van-field
            v-model="formData.operator_name"
            name="operator"
            label="使用干员"
            placeholder="输入干员名称"
          />
          <van-field
            v-model="formData.description"
            name="description"
            label="战绩描述"
            type="textarea"
            rows="3"
            autosize
            placeholder="说说这局的思路、装备、撤离情况..."
          />
        </van-form>
      </div>

      <div class="upload-card">
        <span class="upload-label">截图</span>
        <div class="uploader-box">
          <van-uploader
            v-model="fileList"
            :max-count="3"
            :after-read="afterRead"
            :before-delete="beforeDelete"
          >
            <div class="custom-upload-btn">
              <van-icon name="plus" size="20" color="#888" />
              <span>上传</span>
            </div>
          </van-uploader>
        </div>
      </div>

      <div class="tips">
        <p>· 最多上传 3 张截图，单张不超过 5MB</p>
        <p>· 提交后需管理员审核通过，才在首页公开</p>
      </div>
    </div>

    <!-- 自定义地图选择弹窗 -->
    <van-popup
      v-model:show="showModePopup"
      position="bottom"
      round
      class="custom-mode-popup"
    >
      <div class="mode-container">
        <div class="mode-header">
          <span class="cancel" @click="showModePopup = false">取消</span>
          <span class="title">选择对局模式</span>
          <div style="width: 32px"></div>
        </div>

        <!-- 🌟 修复：彻底重构列表样式 -->
        <div class="mode-list">
          <div
            class="mode-item"
            v-for="item in modeOptions"
            :key="item.value"
            :class="{ active: formData.mode_name === item.value }"
            @click="selectMode(item.value)"
          >
            <span class="mode-text">{{ item.text }}</span>
            <van-icon
              v-if="formData.mode_name === item.value"
              name="success"
              color="#07c160"
              size="18"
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
import { createRecordApi, uploadImageApi, getMapListApi } from "@/apis/record";

const router = useRouter();

const formData = reactive({
  title: "",
  mode_name: "",
  operator_name: "",
  description: "",
});

const showModePopup = ref(false);
const modeOptions = ref([]);

const fetchModes = async () => {
  try {
    const res = await getMapListApi();
    if (res.code === 200) modeOptions.value = res.data || [];
  } catch (error) {
    console.error(error);
  }
};

const selectMode = (val) => {
  formData.mode_name = val;
  showModePopup.value = false;
};

const fileList = ref([]);
const submitting = ref(false);

const afterRead = async (file) => {
  file.status = "uploading";
  file.message = "上传中...";
  const formDataImg = new FormData();
  formDataImg.append("file", file.file);
  try {
    const res = await uploadImageApi(formDataImg);
    if (res.code === 200) {
      file.status = "done";
      file.message = "";
      file.url = res.data.url;
    }
  } catch (error) {
    file.status = "failed";
    file.message = "上传失败";
  }
};

const beforeDelete = (file, detail) => {
  return true;
};

const onSubmit = async () => {
  if (!formData.title.trim()) return showToast("请输入标题");
  if (!formData.mode_name) return showToast("请选择对局模式");
  if (fileList.value.some((f) => f.status === "uploading"))
    return showToast("请等待图片上传完成");

  submitting.value = true;
  try {
    const images = fileList.value
      .filter((f) => f.status === "done" && f.url)
      .map((f) => f.url);
    const res = await createRecordApi({
      title: formData.title,
      mode_name: formData.mode_name,
      operator_name: formData.operator_name,
      description: formData.description,
      images: images,
    });
    if (res.code === 200) {
      showToast({ type: "success", message: "发布成功，等待审核" });
      setTimeout(() => {
        router.replace("/home/index");
      }, 1000);
    }
  } catch (error) {
    console.error("发布失败", error);
  } finally {
    submitting.value = false;
  }
};

onMounted(() => {
  fetchModes();
});
</script>

<style scoped>
/* 前面的页面样式保持不变 */
.add-page {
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
.nav-bar .title {
  font-size: 17px;
  font-weight: bold;
}
.nav-bar .submit-btn {
  font-size: 15px;
  color: #07c160;
  font-weight: bold;
  cursor: pointer;
}
.nav-bar .submit-btn.disabled {
  color: #555;
  cursor: not-allowed;
}
.form-container {
  padding: 10px 15px;
}
.form-card {
  background-color: #1e1f24;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 15px;
  padding: 5px 0;
}
:deep(.van-cell) {
  background-color: transparent !important;
  color: #fff;
  padding: 16px;
}
:deep(.van-cell::after) {
  display: none;
}
:deep(.van-field__label) {
  color: #aaa;
  width: 70px;
  font-size: 15px;
}
:deep(.van-field__control) {
  color: #fff;
  font-size: 14px;
  line-height: 1.5;
}
:deep(.van-field__control::placeholder) {
  color: #555;
}
:deep(.van-cell__right-icon) {
  color: #555;
}
.upload-card {
  background-color: #1e1f24;
  padding: 16px;
  border-radius: 12px;
  display: flex;
  align-items: flex-start;
}
.upload-label {
  width: 70px;
  color: #aaa;
  font-size: 15px;
  margin-top: 8px;
  flex-shrink: 0;
}
.uploader-box {
  flex: 1;
}
.custom-upload-btn {
  width: 80px;
  height: 80px;
  border: 1px dashed #444;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #666;
  font-size: 12px;
  gap: 4px;
}
.custom-upload-btn:active {
  background-color: #2a2b30;
}
:deep(.van-uploader__preview) {
  margin-right: 12px;
  margin-bottom: 0;
}
:deep(.van-uploader__preview-image) {
  width: 80px;
  height: 80px;
  border-radius: 8px;
}
:deep(.van-uploader__mask) {
  border-radius: 8px;
}
.tips {
  margin-top: 15px;
  padding: 0 5px;
}
.tips p {
  font-size: 12px;
  color: #555;
  margin: 6px 0;
  line-height: 1.5;
}

/* ========================================= */
/* 🌟 终极修复：iOS 原生风格地图选择弹窗 */
/* ========================================= */
:deep(.custom-mode-popup) {
  background-color: #1a1b1f;
}
.mode-container {
  display: flex;
  flex-direction: column;
  padding: 16px 20px 30px;
}
.mode-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 16px;
  border-bottom: 1px solid #2a2b30;
  margin-bottom: 12px;
}
.mode-header .title {
  font-size: 16px;
  font-weight: bold;
  color: #eee;
}
.mode-header .cancel {
  color: #888;
  font-size: 14px;
  cursor: pointer;
}

/* 列表容器，去掉大黑块 */
.mode-list {
  display: flex;
  flex-direction: column;
  max-height: 50vh;
  overflow-y: auto;
}

/* 每一项变成细条，带下划线分割 */
.mode-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 4px;
  border-bottom: 1px solid #2a2b30; /* 极细的底边 */
  font-size: 15px;
  color: #ccc;
  cursor: pointer;
  transition: all 0.2s;
}

/* 取消最后一条的下划线 */
.mode-item:last-child {
  border-bottom: none;
}

/* 选中状态：文字变绿，加粗，无背景色 */
.mode-item.active {
  color: #07c160;
  font-weight: bold;
}

/* 按下时的微弱背景反馈，类似 iOS */
.mode-item:active {
  background-color: rgba(255, 255, 255, 0.05);
}
</style>
