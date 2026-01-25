<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'

interface Message {
  role: 'user' | 'assistant' | 'system'
  content: string
  name?: string
}

const messages = ref<Message[]>([
  { role: 'assistant', content: '👋 Hello! I am your Travel Advisor. How can I help you plan your trip today?', name: 'TravelAdvisor' }
])
const inputText = ref('')
const isConnected = ref(false)
const isLoading = ref(false)
let ws: WebSocket | null = null

const chatContainer = ref<HTMLElement | null>(null)

const scrollToBottom = async () => {
  await nextTick()
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

const connectWebSocket = () => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = window.location.host // This will include port if in dev mode with proxy, but we need to target the backend directly or via proxy
  // In vite proxy setup: /ws -> ws://localhost:8000
  // So we connect to ws://{current_host}/ws
  
  const wsUrl = `${protocol}//${host}/ws`
  console.log('Connecting to', wsUrl)
  
  ws = new WebSocket(wsUrl)
  
  ws.onopen = () => {
    console.log('Connected to WebSocket')
    isConnected.value = true
  }
  
  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      messages.value.push({
        role: data.role === 'user' ? 'user' : 'assistant', // Map backend roles to UI roles
        content: data.content,
        name: data.name
      })
      isLoading.value = false
      scrollToBottom()
    } catch (e) {
      console.error('Error parsing message:', e)
    }
  }
  
  ws.onclose = () => {
    console.log('Disconnected from WebSocket')
    isConnected.value = false
    // Try to reconnect after 3 seconds
    setTimeout(connectWebSocket, 3000)
  }
  
  ws.onerror = (error) => {
    console.error('WebSocket error:', error)
  }
}

const sendMessage = () => {
  if (!inputText.value.trim() || !ws || !isConnected.value) return
  
  const content = inputText.value.trim()
  messages.value.push({ role: 'user', content })
  inputText.value = ''
  isLoading.value = true
  scrollToBottom()
  
  ws.send(JSON.stringify({ content }))
}

onMounted(() => {
  connectWebSocket()
})
</script>

<template>
  <div class="flex flex-col h-screen bg-gray-100 font-sans">
    <!-- Header -->
    <header class="bg-blue-600 text-white p-4 shadow-md flex justify-between items-center">
      <div class="flex items-center space-x-2">
        <span class="text-2xl">✈️</span>
        <h1 class="text-xl font-bold">Travel Advisor</h1>
      </div>
      <div class="text-sm">
        <span v-if="isConnected" class="flex items-center text-green-200">
          <span class="w-2 h-2 bg-green-400 rounded-full mr-2"></span>
          Connected
        </span>
        <span v-else class="flex items-center text-red-200">
          <span class="w-2 h-2 bg-red-400 rounded-full mr-2"></span>
          Disconnected
        </span>
      </div>
    </header>

    <!-- Chat Area -->
    <main ref="chatContainer" class="flex-1 overflow-y-auto p-4 space-y-4">
      <div 
        v-for="(msg, index) in messages" 
        :key="index" 
        class="flex"
        :class="msg.role === 'user' ? 'justify-end' : 'justify-start'"
      >
        <div 
          class="max-w-[80%] rounded-2xl p-4 shadow-sm"
          :class="msg.role === 'user' 
            ? 'bg-blue-600 text-white rounded-br-none' 
            : 'bg-white text-gray-800 rounded-bl-none'"
        >
          <div v-if="msg.role === 'assistant'" class="text-xs text-gray-400 mb-1 font-semibold">
            {{ msg.name || 'Agent' }}
          </div>
          <div class="whitespace-pre-wrap leading-relaxed">{{ msg.content }}</div>
        </div>
      </div>
      
      <!-- Loading Indicator -->
      <div v-if="isLoading" class="flex justify-start">
        <div class="bg-white text-gray-800 rounded-2xl rounded-bl-none p-4 shadow-sm">
          <div class="flex space-x-2">
            <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
            <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-75"></div>
            <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-150"></div>
          </div>
        </div>
      </div>
    </main>

    <!-- Input Area -->
    <footer class="bg-white p-4 shadow-lg border-t border-gray-200">
      <div class="max-w-4xl mx-auto flex space-x-4">
        <input 
          v-model="inputText"
          @keyup.enter="sendMessage"
          type="text" 
          placeholder="Ask about flights, weather, or hotels..." 
          class="flex-1 border border-gray-300 rounded-full px-6 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
          :disabled="!isConnected || isLoading"
        />
        <button 
          @click="sendMessage"
          :disabled="!isConnected || isLoading || !inputText.trim()"
          class="bg-blue-600 text-white rounded-full px-6 py-3 font-semibold hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors shadow-md"
        >
          Send
        </button>
      </div>
    </footer>
  </div>
</template>

<style>
/* Custom scrollbar */
main::-webkit-scrollbar {
  width: 6px;
}
main::-webkit-scrollbar-track {
  background: transparent;
}
main::-webkit-scrollbar-thumb {
  background-color: rgba(156, 163, 175, 0.5);
  border-radius: 20px;
}
</style>
