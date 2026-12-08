import request from "../utils/request";

export const loginApi = (data) => request.post('/api/v1/auth/login', data)
export const registerApi = (data) => request.post('/api/v1/auth/register', data)
export const getUserProfileApi = () => request.get('/api/v1/users/profile')

// 🌟 新增：修改密码 API
export const updatePasswordApi = (data) => request.put('/api/v1/users/password', data)

export const getMyRecordsApi = () => request.get('/api/v1/users/my-records')
export const getMyLikesApi = () => request.get('/api/v1/users/my-likes')
export const getMyCollectsApi = () => request.get('/api/v1/users/my-collects')
export const updateProfileApi = (data) => request.put('/api/v1/users/profile', data)

export const getAllUsersApi = () => request.get('/api/v1/admin/users')
export const banUserApi = (userId, days) => request.put(`/api/v1/admin/users/${userId}/ban?days=${days}`)