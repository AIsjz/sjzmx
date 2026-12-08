import axios from 'axios'
import { showToast } from 'vant'

// 接口地址策略：
// 1) 生产/对方访问：前端由后端同端口托管，直接走同源相对路径，换任何域名/IP 都不用改代码
// 2) 本地调试（Vite dev server 5173）：自动指向同一台机器的 8000 端口
const isDevServer = window.location.port === '5173'
const API_HOST = isDevServer
    ? `${window.location.protocol}//${window.location.hostname}:8000`
    : ''

const request = axios.create({
    baseURL: API_HOST,
    timeout: 10000
})

request.interceptors.request.use(
    config => {
        const token = localStorage.getItem('token1')
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`
        }
        return config
    },
    error => Promise.reject(error)
)

request.interceptors.response.use(
    response => {
        const res = response.data
        if (res.code === 200) {
            return res
        } else {
            // 如果是登录接口报错（比如被封禁），直接抛出错误，由页面自己弹窗提示，拦截器不再弹
            if (response.config.url.includes('/auth/login')) {
                return Promise.reject(res)
            }
            showToast(res.message || '请求失败')
            return Promise.reject(new Error(res.message || 'Error'))
        }
    },
    error => {
        if (error.response && error.response.status === 401) {
            const detail = error.response.data.detail || '登录已过期，请重新登录'
            if (localStorage.getItem('token1')) {
                showToast(detail)
                localStorage.removeItem('token1')
                setTimeout(() => {
                    window.location.href = '/login'
                }, 1000)
            }
        }
        else if (error.response && error.response.status === 403) {
            // 如果全局拦截了 403，可以交给页面处理
            return Promise.reject(error)
        }
        else {
            showToast(error.message || '网络错误')
        }
        return Promise.reject(error)
    }
)

export default request