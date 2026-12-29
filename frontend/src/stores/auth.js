import { ref, computed } from 'vue'
import { api } from '../services/api'

const token = ref(localStorage.getItem('val_part_token') || null)
const user = ref(JSON.parse(localStorage.getItem('val_part_user') || 'null'))

export function useAuth() {
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const isCoordinator = computed(() => user.value?.role === 'COORDINATORE')
  const isReferent = computed(() => user.value?.role === 'REFERENTE')

  async function login(email, password) {
    const res = await api.login(email, password)
    token.value = res.access_token
    user.value = {
      id: res.user_id,
      email: res.email,
      fullName: res.full_name,
      role: res.role,
      departmentId: res.department_id,
      departmentName: res.department_name
    }
    localStorage.setItem('val_part_token', res.access_token)
    localStorage.setItem('val_part_user', JSON.stringify(user.value))
    return user.value
  }

  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem('val_part_token')
    localStorage.removeItem('val_part_user')
  }

  return {
    token,
    user,
    isAuthenticated,
    isCoordinator,
    isReferent,
    login,
    logout
  }
}
