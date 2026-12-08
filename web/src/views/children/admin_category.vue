<template>
  <div class="category-page">
    <div class="nav-bar">
      <van-icon
        name="arrow-left"
        size="20"
        color="#fff"
        @click="$router.back()"
      />
      <span class="title">分类管理</span>
      <div class="add-btn" @click="openAddDialog">
        <van-icon name="plus" size="18" color="#07c160" />
      </div>
    </div>

    <div class="list-container">
      <div v-if="loading" class="loading-box">
        <van-loading color="#07c160" size="24px">加载中...</van-loading>
      </div>

      <van-empty
        v-else-if="listData.length === 0"
        description="暂无分类，点击右上角添加"
      />

      <div v-else class="category-item" v-for="item in listData" :key="item.id">
        <div class="cat-info">
          <span class="cat-name">{{ item.name }}</span>
          <span class="cat-sort">排序权重: {{ item.sort_order }}</span>
        </div>
        <div class="cat-actions">
          <van-icon
            name="edit"
            size="20"
            color="#888"
            @click="openEditDialog(item)"
          />
          <van-icon
            name="delete-o"
            size="20"
            color="#ff4d4f"
            @click="handleDelete(item)"
          />
        </div>
      </div>
    </div>

    <!-- 添加/编辑 弹窗 -->
    <van-dialog
      v-model:show="showDialog"
      :title="isEdit ? '编辑分类' : '添加分类'"
      show-cancel-button
      @confirm="submitCategory"
      confirm-button-color="#07c160"
    >
      <div class="dialog-content">
        <van-field
          v-model="formData.name"
          label="分类名称"
          placeholder="如：长弓溪谷"
        />
        <van-field
          v-model.number="formData.sort_order"
          label="排序权重"
          type="digit"
          placeholder="数值越小越靠前"
        />
      </div>
    </van-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { showToast, showConfirmDialog } from "vant";
import {
  getAdminCategoriesApi,
  createCategoryApi,
  updateCategoryApi,
  deleteCategoryApi,
} from "@/apis/record";

const listData = ref([]);
const loading = ref(true);

// 弹窗状态
const showDialog = ref(false);
const isEdit = ref(false);
const currentEditId = ref(null);

const formData = reactive({
  name: "",
  sort_order: 0,
});

const fetchCategories = async () => {
  loading.value = true;
  try {
    const res = await getAdminCategoriesApi();
    if (res.code === 200) listData.value = res.data || [];
  } catch (error) {
    if (error.response && error.response.status === 403)
      showToast("无权限访问");
    else showToast("加载失败");
  } finally {
    loading.value = false;
  }
};

const openAddDialog = () => {
  isEdit.value = false;
  formData.name = "";
  formData.sort_order = 0;
  showDialog.value = true;
};

const openEditDialog = (item) => {
  isEdit.value = true;
  currentEditId.value = item.id;
  formData.name = item.name;
  formData.sort_order = item.sort_order;
  showDialog.value = true;
};

const submitCategory = async () => {
  if (!formData.name.trim()) return showToast("请输入分类名称");

  try {
    if (isEdit.value) {
      const res = await updateCategoryApi(currentEditId.value, {
        name: formData.name,
        sort_order: formData.sort_order,
      });
      if (res.code === 200) {
        showToast("修改成功");
        fetchCategories();
      }
    } else {
      const res = await createCategoryApi({
        name: formData.name,
        sort_order: formData.sort_order,
      });
      if (res.code === 200) {
        showToast("添加成功");
        fetchCategories();
      }
    }
  } catch (error) {
    /* 拦截器已提示 */
  }
};

const handleDelete = async (item) => {
  try {
    await showConfirmDialog({
      title: "删除分类",
      message: `确定要删除「${item.name}」吗？`,
      confirmButtonColor: "#ff4d4f",
    });
    const res = await deleteCategoryApi(item.id);
    if (res.code === 200) {
      showToast("删除成功");
      fetchCategories();
    }
  } catch (error) {
    /* 取消 */
  }
};

onMounted(() => {
  fetchCategories();
});
</script>

<style scoped>
.category-page {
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
.add-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(7, 193, 96, 0.1);
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
}
.add-btn:active {
  background: rgba(7, 193, 96, 0.2);
}

.loading-box {
  display: flex;
  justify-content: center;
  padding-top: 100px;
}
.list-container {
  padding: 10px 16px 80px 16px;
}

.category-item {
  background-color: #1a1b1f;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.cat-info {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.cat-name {
  font-size: 16px;
  color: #eee;
  font-weight: bold;
}
.cat-sort {
  font-size: 12px;
  color: #666;
}
.cat-actions {
  display: flex;
  gap: 16px;
  cursor: pointer;
}

/* 弹窗暗黑化 */
:deep(.van-dialog) {
  background-color: #1e1f24;
}
:deep(.van-dialog__header) {
  color: #fff;
  font-weight: bold;
}
:deep(.van-dialog__content) {
  background-color: #1e1f24;
  padding: 20px 0;
}
.dialog-content {
  padding: 0 10px;
}
:deep(.van-cell) {
  background-color: #121316 !important;
  color: #fff;
  margin-bottom: 10px;
  border-radius: 8px;
}
:deep(.van-field__label) {
  color: #aaa;
}
:deep(.van-field__control) {
  color: #fff;
}
:deep(.van-dialog__cancel) {
  background-color: #1e1f24 !important;
  color: #888 !important;
}
:deep(.van-dialog__confirm) {
  background-color: #1e1f24 !important;
}
</style>
