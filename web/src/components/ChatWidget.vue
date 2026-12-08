<template>
  <!-- 三角洲 AI 客服：全站可唤起 / 收起的悬浮聊天窗 -->
  <div class="cs-widget">
    <!-- ==================== 悬浮入口按钮 ==================== -->
    <div v-show="!visible" class="cs-fab" @click="openPanel">
      <van-icon name="service-o" size="24" color="#fff" />
      <span class="cs-fab-tag">AI</span>
    </div>

    <!-- ==================== 聊天面板 ==================== -->
    <div v-if="visible" class="cs-panel">
      <!-- 顶部标题栏 -->
      <div class="cs-header">
        <div class="cs-header-avatar">
          <van-icon name="service-o" size="20" color="#fff" />
        </div>
        <div class="cs-header-text">
          <div class="cs-header-title">三角洲 AI 客服</div>
          <div class="cs-header-sub">
            <i class="cs-dot" :class="online ? 'cs-dot-on' : 'cs-dot-off'"></i>
            {{ online ? "在线 · 战绩/玩法/账号问题都可以问" : "暂未接入模型服务" }}
          </div>
        </div>
        <div class="cs-header-actions">
          <van-icon
            name="replay"
            size="18"
            color="#9aa0a6"
            class="cs-icon-btn"
            @click="resetConversation"
          />
          <van-icon
            name="cross"
            size="18"
            color="#9aa0a6"
            class="cs-icon-btn"
            @click="closePanel"
          />
        </div>
      </div>

      <!-- 消息列表 -->
      <div ref="listRef" class="cs-body">
        <div
          v-for="item in messages"
          :key="item.id"
          class="cs-row"
          :class="item.role === 'user' ? 'cs-row-user' : 'cs-row-bot'"
        >
          <div v-if="item.role !== 'user'" class="cs-avatar">
            <van-icon name="service-o" size="16" color="#fff" />
          </div>
          <div class="cs-bubble-wrap">
            <div
              class="cs-bubble"
              :class="{
                'cs-bubble-user': item.role === 'user',
                'cs-bubble-error': item.error,
              }"
            >
              <template v-if="item.error">
                <div class="cs-error-title">
                  <van-icon name="warning-o" size="13" /> 服务暂时不可用
                </div>
              </template>
              <div class="cs-text" v-text="item.content"></div>
            </div>
            <div v-if="item.error" class="cs-retry" @click="retry(item)">重新提问</div>
          </div>
        </div>

        <!-- 打字中状态 -->
        <div v-if="sending" class="cs-row cs-row-bot">
          <div class="cs-avatar">
            <van-icon name="service-o" size="16" color="#fff" />
          </div>
          <div class="cs-bubble cs-bubble-typing">
            <i class="cs-typing-dot"></i>
            <i class="cs-typing-dot"></i>
            <i class="cs-typing-dot"></i>
            <span class="cs-typing-text">客服正在输入</span>
          </div>
        </div>

        <!-- 快捷提问（首轮展示） -->
        <div v-if="showQuick" class="cs-quick">
          <div class="cs-quick-title">你可能想问</div>
          <div
            class="cs-quick-item"
            v-for="(q, idx) in quickQuestions"
            :key="idx"
            @click="send(q)"
          >
            {{ q }}
          </div>
        </div>
      </div>

      <!-- 输入区 -->
      <div class="cs-footer">
        <input
          ref="inputRef"
          v-model="inputText"
          class="cs-input"
          type="text"
          enterkeyhint="send"
          placeholder="请输入你的问题..."
          :disabled="sending"
          @keyup.enter="send()"
        />
        <div
          class="cs-send"
          :class="{ 'cs-send-disabled': sending || !inputText.trim() }"
          @click="send()"
        >
          <van-icon name="arrow-up" size="16" color="#fff" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted } from "vue";
import { showToast } from "vant";
import {
  getCustomerServiceInfoApi,
  sendCustomerServiceMsgApi,
} from "../apis/chat";

// ==================== 本地兜底文案（后端不可用时也能正常打开面板） ====================
const DEFAULT_WELCOME =
  "你好，我是三角洲行动平台的 AI 客服小洲。\n战绩发布、审核进度、账号登录、玩法思路都可以问我。";
const DEFAULT_QUICK = [
  "战绩怎么发布？",
  "战绩审核要多久？",
  "登录过期了怎么办？",
  "烽火地带怎么玩？",
];

// ==================== 状态 ====================
const visible = ref(false);
const sending = ref(false);
const inputText = ref("");
const messages = ref([]); // { id, role: 'user' | 'assistant', content, error, retryText }
const quickQuestions = ref([...DEFAULT_QUICK]);
const welcome = ref(DEFAULT_WELCOME);
const online = ref(true);
const listRef = ref(null);
const inputRef = ref(null);
let seq = 0;

// 首轮（用户还没提问）才展示快捷问题
const showQuick = computed(
  () => !sending.value && messages.value.every((m) => m.role !== "user")
);

// ==================== 工具方法 ====================
function scrollToBottom() {
  nextTick(() => {
    const el = listRef.value;
    if (el) el.scrollTop = el.scrollHeight;
  });
}

function pushMessage(role, content, extra = {}) {
  messages.value.push({ id: ++seq, role, content, error: false, ...extra });
  scrollToBottom();
}

// 重置为一轮新对话
function resetConversation() {
  messages.value = [
    { id: ++seq, role: "assistant", content: welcome.value, error: false },
  ];
  inputText.value = "";
  scrollToBottom();
}

// ==================== 打开 / 关闭 ====================
function openPanel() {
  visible.value = true;
  if (messages.value.length === 0) resetConversation();
  scrollToBottom();
}

function closePanel() {
  visible.value = false;
}

// ==================== 拉取客服基础信息 ====================
async function loadInfo() {
  try {
    const res = await getCustomerServiceInfoApi();
    const data = (res && res.data) || {};
    if (data.welcome) welcome.value = data.welcome;
    if (Array.isArray(data.quick_questions) && data.quick_questions.length) {
      quickQuestions.value = data.quick_questions;
    }
    online.value = data.online !== false;
    // AI 未配置时先给出明确提示，避免用户白等
    if (data.notice) {
      pushMessage("assistant", data.notice, { error: true });
      online.value = false;
    }
  } catch (e) {
    // 后端未启动或接口异常：静默使用本地兜底文案，不打断用户
    online.value = false;
  }
}

// ==================== 发送消息 ====================
async function send(text) {
  const content = (typeof text === "string" ? text : inputText.value).trim();
  if (!content) {
    showToast("请输入你的问题");
    return;
  }
  if (sending.value) return;

  inputText.value = "";
  pushMessage("user", content);

  // 多轮上下文：取最近 20 条已成功的消息，最后一条是本轮提问要去掉
  const history = messages.value
    .filter((m) => !m.error && m.content && m.role !== "system")
    .slice(-20)
    .map((m) => ({ role: m.role, content: m.content }))
    .slice(0, -1);

  sending.value = true;
  scrollToBottom();

  try {
    const res = await sendCustomerServiceMsgApi({ message: content, history });
    const data = (res && res.data) || {};
    if (data.success) {
      pushMessage("assistant", data.reply || "抱歉，我这边没有获取到回复，请重新提问。");
    } else {
      online.value = false;
      pushMessage("assistant", data.reply || "AI 客服暂时不可用，请稍后重试。", {
        error: true,
        retryText: content,
      });
    }
  } catch (e) {
    const reason = (e && e.message) || "网络异常，请检查网络后重试";
    pushMessage("assistant", `发送失败：${reason}`, {
      error: true,
      retryText: content,
    });
  } finally {
    sending.value = false;
    scrollToBottom();
  }
}

// ==================== 失败重试 ====================
function retry(item) {
  const text = item.retryText;
  messages.value = messages.value.filter((m) => m.id !== item.id);
  if (text) send(text);
}

// ==================== 初始化 ====================
onMounted(() => {
  loadInfo();
});
</script>

<style scoped>
/* ==================== 悬浮按钮 ==================== */
.cs-fab {
  position: fixed;
  right: 16px;
  bottom: 92px;
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background: linear-gradient(135deg, #07c160, #05a050);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 6px 18px rgba(7, 193, 96, 0.35);
  border: 3px solid #1a1b20;
  z-index: 1000;
  cursor: pointer;
  transition: transform 0.15s ease;
}
.cs-fab:active {
  transform: scale(0.94);
}
.cs-fab-tag {
  position: absolute;
  top: -4px;
  right: -4px;
  background: #ff9f0a;
  color: #1a1b20;
  font-size: 10px;
  font-weight: 700;
  line-height: 1;
  padding: 3px 4px;
  border-radius: 8px;
}

/* ==================== 面板容器 ==================== */
.cs-panel {
  position: fixed;
  right: 16px;
  bottom: 92px;
  width: 380px;
  height: min(620px, calc(100vh - 130px));
  background: #1a1b20;
  border: 1px solid #2a2b30;
  border-radius: 16px;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.55);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  z-index: 1200;
}

/* ==================== 标题栏 ==================== */
.cs-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 14px;
  background: #202127;
  border-bottom: 1px solid #2a2b30;
  flex-shrink: 0;
}
.cs-header-avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: linear-gradient(135deg, #07c160, #05a050);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.cs-header-text {
  flex: 1;
  min-width: 0;
}
.cs-header-title {
  font-size: 15px;
  font-weight: 600;
  color: #fff;
  line-height: 1.3;
}
.cs-header-sub {
  font-size: 11px;
  color: #8b9099;
  margin-top: 2px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.cs-dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  margin-right: 4px;
  vertical-align: middle;
}
.cs-dot-on {
  background: #07c160;
}
.cs-dot-off {
  background: #ff9f0a;
}
.cs-header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}
.cs-icon-btn {
  padding: 4px;
  cursor: pointer;
}
.cs-icon-btn:active {
  opacity: 0.6;
}

/* ==================== 消息区 ==================== */
.cs-body {
  flex: 1;
  overflow-y: auto;
  padding: 14px 12px 8px;
  -webkit-overflow-scrolling: touch;
}
.cs-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-bottom: 14px;
}
.cs-row-user {
  justify-content: flex-end;
}
.cs-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: linear-gradient(135deg, #07c160, #05a050);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 2px;
}
.cs-bubble-wrap {
  max-width: 78%;
  display: flex;
  flex-direction: column;
}
.cs-row-user .cs-bubble-wrap {
  align-items: flex-end;
}
.cs-bubble {
  background: #26272e;
  color: #e8eaed;
  font-size: 13.5px;
  line-height: 1.6;
  padding: 10px 12px;
  border-radius: 12px 12px 12px 4px;
  word-break: break-word;
  white-space: pre-wrap;
}
.cs-bubble-user {
  background: linear-gradient(135deg, #07c160, #05a050);
  color: #fff;
  border-radius: 12px 12px 4px 12px;
}
.cs-bubble-error {
  background: rgba(255, 77, 79, 0.12);
  border: 1px solid rgba(255, 77, 79, 0.45);
  color: #ffb3b3;
}
.cs-error-title {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11.5px;
  color: #ff7875;
  margin-bottom: 4px;
}
.cs-text {
  white-space: pre-wrap;
}
.cs-retry {
  margin-top: 6px;
  font-size: 12px;
  color: #07c160;
  cursor: pointer;
  padding: 2px 2px;
}
.cs-retry:active {
  opacity: 0.6;
}

/* ==================== 打字中 ==================== */
.cs-bubble-typing {
  display: flex;
  align-items: center;
  gap: 4px;
  border-radius: 12px 12px 12px 4px;
}
.cs-typing-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #8b9099;
  animation: cs-blink 1.2s infinite ease-in-out;
}
.cs-typing-dot:nth-child(2) {
  animation-delay: 0.2s;
}
.cs-typing-dot:nth-child(3) {
  animation-delay: 0.4s;
}
.cs-typing-text {
  font-size: 11px;
  color: #8b9099;
  margin-left: 4px;
}
@keyframes cs-blink {
  0%,
  80%,
  100% {
    opacity: 0.25;
    transform: translateY(0);
  }
  40% {
    opacity: 1;
    transform: translateY(-3px);
  }
}

/* ==================== 快捷提问 ==================== */
.cs-quick {
  margin: 4px 0 10px 36px;
}
.cs-quick-title {
  font-size: 11px;
  color: #6b7079;
  margin-bottom: 8px;
}
.cs-quick-item {
  display: inline-block;
  font-size: 12.5px;
  color: #07c160;
  border: 1px solid rgba(7, 193, 96, 0.45);
  background: rgba(7, 193, 96, 0.08);
  border-radius: 14px;
  padding: 6px 12px;
  margin: 0 8px 8px 0;
  cursor: pointer;
  transition: background 0.15s ease;
}
.cs-quick-item:active {
  background: rgba(7, 193, 96, 0.22);
}

/* ==================== 输入区 ==================== */
.cs-footer {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px calc(10px + env(safe-area-inset-bottom));
  background: #202127;
  border-top: 1px solid #2a2b30;
  flex-shrink: 0;
}
.cs-input {
  flex: 1;
  height: 38px;
  border-radius: 19px;
  border: 1px solid #2f3037;
  background: #16171b;
  color: #fff;
  font-size: 13.5px;
  padding: 0 14px;
  outline: none;
  font-family: inherit;
}
.cs-input::placeholder {
  color: #6b7079;
}
.cs-input:focus {
  border-color: rgba(7, 193, 96, 0.6);
}
.cs-send {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #07c160, #05a050);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  cursor: pointer;
}
.cs-send:active {
  transform: scale(0.94);
}
.cs-send-disabled {
  background: #34353c;
  cursor: not-allowed;
  opacity: 0.7;
}

/* ==================== 移动端适配：全屏面板 ==================== */
@media (max-width: 640px) {
  .cs-panel {
    right: 0;
    bottom: 0;
    width: 100vw;
    height: 100vh;
    height: 100dvh;
    border-radius: 0;
    border: none;
    z-index: 2000;
  }
  .cs-fab {
    right: 14px;
    bottom: 88px;
  }
  .cs-header {
    padding: 12px 14px;
  }
  .cs-bubble-wrap {
    max-width: 80%;
  }
  .cs-bubble {
    font-size: 14px;
  }
}
</style>
