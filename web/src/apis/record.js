import request from "../utils/request";

export const getRecordListApi = (params) => request.get('/api/records/', { params })
export const getMapListApi = () => request.get('/api/records/maps')
export const createRecordApi = (data) => request.post('/api/records/', data)
export const uploadImageApi = (formData) => request.post('/api/records/upload', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
export const toggleLikeApi = (recordId) => request.post(`/api/records/${recordId}/like`)
export const toggleCollectApi = (recordId) => request.post(`/api/records/${recordId}/collect`)
export const getCommentsApi = (recordId) => request.get(`/api/records/${recordId}/comments`)
export const addCommentApi = (recordId, data) => request.post(`/api/records/${recordId}/comment`, data)
export const deleteCommentApi = (recordId, commentId) => request.delete(`/api/records/${recordId}/comments/${commentId}`)
export const deleteRecordApi = (recordId) => request.delete(`/api/records/${recordId}`)

// 🌟 管理员审核
export const getPendingRecordsApi = () => request.get('/api/records/admin/pending')
export const auditRecordApi = (recordId, action) => request.post(`/api/records/admin/audit/${recordId}?action=${action}`)

// 🌟 管理员分类管理
export const getAdminCategoriesApi = () => request.get('/api/records/admin/categories')
export const createCategoryApi = (data) => request.post('/api/records/admin/categories', data)
export const updateCategoryApi = (id, data) => request.put(`/api/records/admin/categories/${id}`, data)
export const deleteCategoryApi = (id) => request.delete(`/api/records/admin/categories/${id}`)