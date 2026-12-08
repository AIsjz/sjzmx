<template>
  <main class="login-page">
    <div class="spacer-top" />
    <section class="content">
      <header class="brand">
        <svg class="brand-logo" viewBox="55 62 442 386" aria-hidden="true">
          <path
            fill="#14f29b"
            d="M277 62 L277 150 L158 388 L89 388 Z M89 388 L462 388 L497 448 L55 448 Z M318 140 L462 388 L397 388 L310 245 L284 290 L330 290 L230 376 L264 314 L220 314 Z"
          />
        </svg>
        <h1 class="brand-title">三角洲行动</h1>
        <p class="brand-sub">战绩广场 · DELTA SHARE</p>
      </header>

      <form
        class="login-form"
        novalidate
        @submit.prevent="onSubmit"
        autocomplete="off"
      >
        <div class="field-item">
          <van-field
            v-model.trim="form.username"
            label="用户名"
            placeholder="请输入用户名"
            autocomplete="off"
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
            ref="passwordRef"
            v-model="form.password"
            type="password"
            label="密　码"
            placeholder="请输入密码"
            autocomplete="new-password"
            :border="false"
            :class="{ 'is-error': errors.password }"
            @update:model-value="errors.password = ''"
          />
          <p v-if="errors.password" class="field-error" role="alert">
            {{ errors.password }}
          </p>
        </div>

        <!-- 🌟 修复：建议加上 type="button"，防止在某些移动端浏览器触发表单默认提交 -->
        <van-button
          class="login-btn"
          block
          type="button"
          :loading="loading"
          loading-text="登录中..."
          @click="onSubmit"
        >
          登 录
        </van-button>
      </form>

      <p class="register">
        没有账号？<a href="javascript:;" @click="goRegister">立即注册</a>
      </p>
    </section>
    <div class="spacer-bottom" />
    <footer class="slogan">TAKE WHAT'S YOURS</footer>
  </main>
</template>

<script setup>
import { reactive, ref, onMounted, nextTick } from "vue";
import { useRouter } from "vue-router"; // 🌟 修复：使用 useRouter 获取路由器实例
import { showToast } from "vant";
import { loginApi } from "@/apis/user";

const router = useRouter(); // 🌟 实例化 router
const form = reactive({ username: "", password: "" });
const errors = reactive({ username: "", password: "" });
const loading = ref(false);
const passwordRef = ref(null);

onMounted(() => {
  form.password = "";
  nextTick(() => {
    setTimeout(() => {
      if (passwordRef.value) {
        const inputEl = passwordRef.value.$el.querySelector("input");
        if (inputEl) inputEl.value = "";
      }
      form.password = "";
    }, 100);
  });
});

const validate = () => {
  errors.username = form.username ? "" : "请输入用户名";
  errors.password = form.password ? "" : "请输入密码";
  return !errors.username && !errors.password;
};

const onSubmit = async () => {
  if (!validate()) return;
  loading.value = true;
  try {
    let res = await loginApi(form);
    if (res.code === 200) {
      showToast(res.message);
      localStorage.setItem("token1", res.data.token);
      // 🌟 修复：使用实例的 push 方法
      router.push("/home");
    } else {
      showToast(res.message);
    }
  } catch (error) {
    console.error("登录异常:", error);
    let errorMsg = "登录失败，请稍后重试";
    if (error.message) {
      errorMsg = error.message;
    } else if (
      error.response &&
      error.response.data &&
      error.response.data.message
    ) {
      errorMsg = error.response.data.message;
    }
    showToast({
      message: errorMsg,
      duration: 3000,
    });
  } finally {
    loading.value = false;
  }
};

const goRegister = () => {
  router.push("/register");
};
</script>

<style scoped>
/* 样式保持原样 */
.login-page {
  min-height: 100vh;
  min-height: 100dvh;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: calc(6vw + env(safe-area-inset-top)) 8vw
    calc(8vw + env(safe-area-inset-bottom));
  box-sizing: border-box;
  color: #f2f4f5;
  background:
    radial-gradient(
      120% 60% at 90% 0%,
      rgba(28, 74, 50, 0.55) 0%,
      transparent 60%
    ),
    radial-gradient(
      80% 45% at 0% 95%,
      rgba(70, 45, 22, 0.45) 0%,
      transparent 65%
    ),
    #181b1f;
}
.spacer-top {
  flex: 1.2 0 6vw;
}
.spacer-bottom {
  flex: 3 0 10vw;
}
.content {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.brand {
  display: flex;
  flex-direction: column;
  align-items: center;
}
.brand-logo {
  width: 17.067vw;
  height: 14.933vw;
}
.brand-title {
  margin: 8.533vw 0 0;
  font-size: 6.133vw;
  font-weight: 800;
  letter-spacing: 1.6vw;
  text-indent: 1.6vw;
}
.brand-sub {
  margin: 3.733vw 0 0;
  font-size: 2.933vw;
  letter-spacing: 0.8vw;
  color: #7d858c;
}
.login-form {
  width: 100%;
  margin-top: 12vw;
  display: flex;
  flex-direction: column;
  gap: 6vw;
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
.login-form :deep(.van-cell) {
  height: 12vw;
  padding: 0 3.733vw;
  align-items: center;
  background: #232730;
  border: 1px solid #343843;
  border-radius: 2.133vw;
  transition: border-color 0.2s;
}
.login-form :deep(.van-cell.is-error) {
  border-color: #e5484d;
}
.login-form :deep(.van-field__label) {
  width: 10.667vw;
  margin-right: 3.733vw;
  color: #9aa1a8;
  font-size: 3.467vw;
  white-space: nowrap;
}
.login-form :deep(.van-field__control) {
  color: #f2f4f5;
  font-size: 3.733vw;
}
.login-form :deep(.van-field__control::placeholder) {
  color: #5a616a;
}
.login-btn {
  height: 12.8vw;
  margin-top: 3vw;
  border: none;
  border-radius: 2.133vw;
  background: #138a48;
  color: #fff;
  font-size: 4vw;
  font-weight: 700;
  letter-spacing: 1.067vw;
  box-shadow: 0 1.6vw 4.8vw rgba(19, 138, 72, 0.3);
}
.login-btn:active {
  background: #10773e;
}
.register {
  margin: 7.467vw 0 0;
  font-size: 3.467vw;
  color: #7d858c;
}
.register a {
  color: #1fa35a;
  text-decoration: none;
}
.slogan {
  font-size: 2.667vw;
  letter-spacing: 1.067vw;
  color: #3e444b;
}
</style>
