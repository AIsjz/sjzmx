<template>
  <main class="register-page">
    <button class="back-btn" type="button" aria-label="返回" @click="goBack">
      <van-icon name="arrow-left" />
    </button>
    <header class="head">
      <h1 class="title">创建账号</h1>
      <p class="sub">注册后可发布战绩、点赞与评论</p>
    </header>
    <form class="reg-form" novalidate @submit.prevent="onSubmit">
      <div class="field-item">
        <van-field
          v-model.trim="form.nickname"
          label="昵称"
          placeholder="2-12位，支持中文、字母、数字"
          autocomplete="nickname"
          maxlength="12"
          :border="false"
          :class="{ 'is-error': errors.nickname }"
          @update:model-value="errors.nickname = ''"
        />
        <p v-if="errors.nickname" class="field-error" role="alert">
          {{ errors.nickname }}
        </p>
      </div>
      <div class="field-item">
        <van-field
          v-model.trim="form.username"
          label="用户名"
          placeholder="4-20位字母数字下划线"
          autocomplete="username"
          maxlength="20"
          :border="false"
          :class="{ 'is-error': errors.username }"
          @update:model-value="errors.username = ''"
        />
        <p v-if="errors.username" class="field-error" role="alert">
          {{ errors.username }}
        </p>
      </div>
      <div class="field-item">
        <van-field
          v-model="form.password"
          type="password"
          label="密　码"
          placeholder="6-20位，不能纯数字"
          autocomplete="new-password"
          maxlength="20"
          :border="false"
          :class="{ 'is-error': errors.password }"
          @update:model-value="errors.password = ''"
        />
        <p v-if="errors.password" class="field-error" role="alert">
          {{ errors.password }}
        </p>
      </div>
      <div class="field-item">
        <van-field
          v-model="form.confirm"
          type="password"
          label="确认密码"
          placeholder="请再次输入密码"
          autocomplete="new-password"
          maxlength="20"
          :border="false"
          :class="{ 'is-error': errors.confirm }"
          @update:model-value="errors.confirm = ''"
        />
        <p v-if="errors.confirm" class="field-error" role="alert">
          {{ errors.confirm }}
        </p>
      </div>
      <van-button
        class="submit-btn"
        block
        native-type="submit"
        :loading="loading"
        loading-text="注册中..."
      >
        注 册
      </van-button>
    </form>
    <p class="to-login">
      已有账号？<a href="javascript:;" @click="goLogin">返回登录</a>
    </p>
    <footer class="agreement">
      注册即表示同意<a href="javascript:;" @click="openAgreement"
        >《用户协议》</a
      >
    </footer>
  </main>
</template>
<script setup>
import { registerApi } from "@/apis/user";
import { reactive, ref } from "vue";
import { showToast } from "vant";
import router from "@/router";
const form = reactive({
  nickname: "",
  username: "",
  password: "",
  confirm: "",
});
const errors = reactive({
  nickname: "",
  username: "",
  password: "",
  confirm: "",
});
const loading = ref(false);
const validate = () => {
  const { nickname, username, password, confirm } = form;
  if (!nickname) errors.nickname = "请输入昵称";
  else if (nickname.length < 2 || nickname.length > 12)
    errors.nickname = "昵称长度为 2-12 位";
  else errors.nickname = "";

  if (!username) errors.username = "请输入用户名";
  else if (!/^\w{4,20}$/.test(username))
    errors.username = "用户名需为4-20位字母、数字或下划线";
  else errors.username = "";

  if (!password) errors.password = "请输入密码";
  else if (password.length < 6 || password.length > 20)
    errors.password = "密码长度需为6-20位";
  else if (/^\d+$/.test(password)) errors.password = "密码不能为纯数字";
  else errors.password = "";

  if (!confirm) errors.confirm = "请再次输入密码";
  else if (confirm !== password) errors.confirm = "两次输入的密码不一致";
  else errors.confirm = "";

  return (
    !errors.nickname && !errors.username && !errors.password && !errors.confirm
  );
};
const onSubmit = async () => {
  if (!validate()) return;
  loading.value = true;
  try {
    const submitData = {
      nickname: form.nickname,
      username: form.username,
      password: form.password,
    };
    const res = await registerApi(submitData);
    showToast("注册成功");
    router.replace("/login");
  } catch (err) {
    showToast(err.response?.data?.message || "注册失败");
  } finally {
    loading.value = false;
  }
};

const goBack = () => {
  // router.back()
  history.back();
};
const goLogin = () => {
  router.replace('/login')
};
const openAgreement = () => {
  // router.push('/agreement')
  showToast("打开用户协议");
};
</script>
<style scoped>
.register-page {
  min-height: 100vh;
  min-height: 100dvh;
  display: flex;
  flex-direction: column;
  padding: max(5.333vw, 3vh) 8vw calc(10vw + env(safe-area-inset-bottom));
  box-sizing: border-box;
  color: #f2f4f5;
  background: #181b1f;
}
.back-btn {
  width: 9.067vw;
  height: 9.067vw;
  margin-left: -3.2vw;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: 50%;
  background: #2a2e35;
  color: #f2f4f5;
  font-size: 4.267vw;
  cursor: pointer;
}
.back-btn:active {
  background: #343843;
}
.head {
  margin-top: 6.4vw;
}
.title {
  margin: 0;
  font-size: 6.933vw;
  font-weight: 800;
  letter-spacing: 0.533vw;
}
.sub {
  margin: 3.2vw 0 0;
  font-size: 3.2vw;
  line-height: 1.5;
  color: #7d858c;
}
.reg-form {
  width: 100%;
  margin-top: 9.6vw;
  display: flex;
  flex-direction: column;
  gap: 4.8vw;
}
.field-item {
  display: flex;
  flex-direction: column;
  gap: 1.6vw;
}
.field-error {
  margin: 0;
  padding-left: 1.067vw;
  font-size: 3.2vw;
  line-height: 1.4;
  color: #e5484d;
}
.reg-form :deep(.van-cell) {
  height: 11.2vw;
  padding: 0 3.733vw;
  align-items: center;
  background: #232730;
  border: 1px solid #343843;
  border-radius: 2.133vw;
  transition: border-color 0.2s;
}
.reg-form :deep(.van-cell.is-error) {
  border-color: #e5484d;
}
.reg-form :deep(.van-field__label) {
  width: 13.333vw;
  margin-right: 2.4vw;
  color: #9aa1a8;
  font-size: 3.2vw;
  white-space: nowrap;
}
.reg-form :deep(.van-field__control) {
  color: #f2f4f5;
  font-size: 3.467vw;
}
.reg-form :deep(.van-field__control::placeholder) {
  color: #5a616a;
}
.submit-btn {
  height: 12.267vw;
  margin-top: 1.6vw;
  border: none;
  border-radius: 2.133vw;
  background: #138a48;
  color: #fff;
  font-size: 3.733vw;
  font-weight: 700;
  letter-spacing: 1.067vw;
  box-shadow: 0 1.6vw 4.8vw rgba(19, 138, 72, 0.3);
}
.submit-btn:active {
  background: #10773e;
}
.to-login {
  margin: 7.467vw 0 0;
  text-align: center;
  font-size: 3.2vw;
  color: #7d858c;
}
.to-login a {
  color: #1fa35a;
  text-decoration: none;
}
.agreement {
  margin-top: auto;
  text-align: center;
  font-size: 2.933vw;
  letter-spacing: 0.8vw;
  color: #4a5058;
}
.agreement a {
  color: inherit;
  text-decoration: none;
}
</style>
