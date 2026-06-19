import { create } from 'zustand';
import { persist } from 'zustand/middleware';

// ─── Auth Store ──────────────────────────────────────────

interface AuthState {
  user: {
    id: string;
    email: string;
    full_name: string;
    role: string;
  } | null;
  accessToken: string | null;
  isAuthenticated: boolean;
  login: (user: AuthState['user'], token: string) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      accessToken: null,
      isAuthenticated: false,
      login: (user, token) => {
        localStorage.setItem('access_token', token);
        set({ user, accessToken: token, isAuthenticated: true });
      },
      logout: () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        set({ user: null, accessToken: null, isAuthenticated: false });
      },
    }),
    { name: 'dell-auth' }
  )
);

// ─── UI Store ────────────────────────────────────────────

interface UIState {
  sidebarOpen: boolean;
  sidebarCollapsed: boolean;
  activeModal: string | null;
  toggleSidebar: () => void;
  collapseSidebar: () => void;
  expandSidebar: () => void;
  openModal: (modal: string) => void;
  closeModal: () => void;
}

export const useUIStore = create<UIState>()((set) => ({
  sidebarOpen: true,
  sidebarCollapsed: false,
  activeModal: null,
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
  collapseSidebar: () => set({ sidebarCollapsed: true }),
  expandSidebar: () => set({ sidebarCollapsed: false }),
  openModal: (modal) => set({ activeModal: modal }),
  closeModal: () => set({ activeModal: null }),
}));

// ─── Filters Store ───────────────────────────────────────

interface FiltersState {
  deviceFilters: {
    status: string;
    compliance: string;
    family: string;
    search: string;
  };
  violationFilters: {
    severity: string;
    status: string;
  };
  setDeviceFilter: (key: string, value: string) => void;
  setViolationFilter: (key: string, value: string) => void;
  resetFilters: () => void;
}

export const useFiltersStore = create<FiltersState>()((set) => ({
  deviceFilters: { status: '', compliance: '', family: '', search: '' },
  violationFilters: { severity: '', status: '' },
  setDeviceFilter: (key, value) =>
    set((s) => ({
      deviceFilters: { ...s.deviceFilters, [key]: value },
    })),
  setViolationFilter: (key, value) =>
    set((s) => ({
      violationFilters: { ...s.violationFilters, [key]: value },
    })),
  resetFilters: () =>
    set({
      deviceFilters: { status: '', compliance: '', family: '', search: '' },
      violationFilters: { severity: '', status: '' },
    }),
}));

// ─── Chat Store ──────────────────────────────────────────

interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: Array<Record<string, unknown>>;
}

interface ChatState {
  messages: ChatMessage[];
  conversationId: string | null;
  isLoading: boolean;
  addMessage: (msg: Omit<ChatMessage, 'id' | 'timestamp'>) => void;
  setLoading: (loading: boolean) => void;
  setConversationId: (id: string) => void;
  clearChat: () => void;
}

export const useChatStore = create<ChatState>()((set) => ({
  messages: [],
  conversationId: null,
  isLoading: false,
  addMessage: (msg) =>
    set((s) => ({
      messages: [
        ...s.messages,
        { ...msg, id: crypto.randomUUID(), timestamp: new Date() },
      ],
    })),
  setLoading: (loading) => set({ isLoading: loading }),
  setConversationId: (id) => set({ conversationId: id }),
  clearChat: () => set({ messages: [], conversationId: null }),
}));
