import request from "../utils/request";

export const getNotificationsApi = () => request.get('/api/notifications/')
export const getUnreadCountApi = () => request.get('/api/notifications/unread')
export const markAllReadApi = () => request.put('/api/notifications/read')