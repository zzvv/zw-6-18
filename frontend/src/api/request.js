import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'

const request = axios.create({
  baseURL: '/api',
  timeout: 10000
})

request.interceptors.request.use((config) => {
  const store = useUserStore()
  if (store.token) {
    config.headers.Authorization = `Bearer ${store.token}`
  }
  return config
})

request.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const detail = err.response?.data?.detail
    const isCustomError = typeof detail === 'object' && detail !== null
    const msg = isCustomError ? detail.message : (detail || '请求失败')
    if (isCustomError && detail.code === 'AREA_MISMATCH') {
      return Promise.reject({ ...err, areaError: detail })
    }
    ElMessage.error(msg)
    if (err.response?.status === 401) {
      const store = useUserStore()
      store.logout()
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

export default request
