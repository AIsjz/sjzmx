import { createRouter, createWebHistory } from 'vue-router'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'
import { showToast } from 'vant'

let routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', name: 'Login', meta: { title: '登录' }, component: () => import('../views/login.vue') },
  { path: '/register', name: 'Register', meta: { title: '注册' }, component: () => import('../views/register.vue') },
  {
    path: '/home',
    name: 'Home',
    redirect: '/home/index',
    meta: { requiresAuth: true },
    component: () => import('../views/home.vue'),
    children: [
      { path: 'index', name: 'HomeIndex', component: () => import('../views/children/index.vue') },
      { path: 'add', name: 'HomeAdd', component: () => import('../views/children/add.vue') },
      { path: 'mine', name: 'HomeMine', component: () => import('../views/children/mine.vue') },
      { path: 'detail/:id', name: 'RecordDetail', component: () => import('../views/children/detail.vue'), meta: { title: '战绩详情', hideTabbar: true } },
      { path: 'my-list', name: 'MyList', component: () => import('../views/children/my_list.vue'), meta: { title: '我的列表' } },
      { path: 'admin/audit', name: 'AdminAudit', component: () => import('../views/children/admin_audit.vue'), meta: { title: '战绩审核' } },
      { path: 'admin/category', name: 'AdminCategory', component: () => import('../views/children/admin_category.vue'), meta: { title: '分类管理' } },
      { path: 'admin/users', name: 'AdminUsers', component: () => import('../views/children/admin_users.vue'), meta: { title: '用户管理' } },

      // 🌟 新增：消息中心页面路由
      { path: 'notification', name: 'Notification', component: () => import('../views/children/notification.vue'), meta: { title: '消息中心', hideTabbar: true } }
    ]
  }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, from) => {
  NProgress.start()
  if (to.meta.title) document.title = to.meta.title
  if (to.meta.requiresAuth) {
    const token = localStorage.getItem('token1')
    if (token) return true
    if (to.path !== '/login') showToast('请先登录')
    return { path: '/login' }
  }
  return true
})

router.afterEach(() => { NProgress.done() })
export default router