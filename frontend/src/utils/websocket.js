import { ref, onUnmounted } from 'vue'

export function useWebSocket() {
  const ws = ref(null)
  const lastMessage = ref(null)

  function connect() {
    const token = localStorage.getItem('access_token')
    if (!token) return

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    ws.value = new WebSocket(`${protocol}//${host}/ws/tasks?token=${token}`)

    ws.value.onmessage = (event) => {
      lastMessage.value = JSON.parse(event.data)
    }

    ws.value.onclose = () => {
      ws.value = null
    }

    ws.value.onerror = () => {
      ws.value.close()
    }
  }

  function disconnect() {
    if (ws.value) {
      ws.value.close()
      ws.value = null
    }
  }

  onUnmounted(disconnect)

  return { ws, lastMessage, connect, disconnect }
}
