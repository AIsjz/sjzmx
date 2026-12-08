import request from "../utils/request";

// 客服面板基础信息（欢迎语、快捷提问、AI 是否已配置）
export const getCustomerServiceInfoApi = () => request.get('/api/chat/customer-service/info')

// 客服对话（支持多轮：message 为本轮提问，history 为历史消息）
export const sendCustomerServiceMsgApi = (data) => request.post('/api/chat/customer-service', data)
