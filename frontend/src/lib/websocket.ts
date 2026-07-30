type MessageHandler = (data: unknown) => void;
type ConnectionHandler = () => void;

interface WebSocketMessage {
  type: string;
  data?: unknown;
  action?: string;
  symbols?: string[];
}

class WebSocketClient {
  private ws: WebSocket | null = null;
  private url: string;
  private handlers: Map<string, Set<MessageHandler>> = new Map();
  private onConnectHandlers: Set<ConnectionHandler> = new Set();
  private onDisconnectHandlers: Set<ConnectionHandler> = new Set();
  private reconnectInterval: number = 5000;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private isConnected: boolean = false;
  private subscriptions: Set<string> = new Set();

  constructor(url?: string) {
    this.url = url || process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000/ws/market';
  }

  connect(token?: string): void {
    if (this.ws?.readyState === WebSocket.OPEN) return;

    const wsUrl = token ? `${this.url}?token=${token}` : this.url;

    try {
      this.ws = new WebSocket(wsUrl);

      this.ws.onopen = () => {
        this.isConnected = true;
        this.onConnectHandlers.forEach((handler) => handler());

        // Re-subscribe to previous subscriptions using backend-compatible format
        if (this.subscriptions.size > 0) {
          this.sendRaw({
            action: 'subscribe',
            symbols: Array.from(this.subscriptions),
          });
        }
      };

      this.ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          const handlers = this.handlers.get(message.type);
          if (handlers) {
            handlers.forEach((handler) => handler(message.data));
          }

          // Also notify 'all' handlers
          const allHandlers = this.handlers.get('*');
          if (allHandlers) {
            allHandlers.forEach((handler) => handler(message));
          }
        } catch (error) {
          console.error('[WebSocket] Failed to parse message:', error);
        }
      };

      this.ws.onclose = () => {
        this.isConnected = false;
        this.onDisconnectHandlers.forEach((handler) => handler());
        this.scheduleReconnect(token);
      };

      this.ws.onerror = (error) => {
        console.error('[WebSocket] Error:', error);
      };
    } catch (error) {
      console.error('[WebSocket] Connection failed:', error);
      this.scheduleReconnect(token);
    }
  }

  disconnect(): void {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.isConnected = false;
  }

  private scheduleReconnect(token?: string): void {
    if (this.reconnectTimer) return;
    this.reconnectTimer = setTimeout(() => {
      this.reconnectTimer = null;
      this.connect(token);
    }, this.reconnectInterval);
  }

  private sendRaw(message: Record<string, unknown>): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
    }
  }

  subscribe(symbol: string): void {
    this.subscriptions.add(symbol.toUpperCase());
    if (this.isConnected) {
      // Send in backend-compatible format: {action, symbols}
      this.sendRaw({ action: 'subscribe', symbols: [symbol.toUpperCase()] });
    }
  }

  unsubscribe(symbol: string): void {
    this.subscriptions.delete(symbol.toUpperCase());
    if (this.isConnected) {
      this.sendRaw({ action: 'unsubscribe', symbols: [symbol.toUpperCase()] });
    }
  }

  on(type: string, handler: MessageHandler): () => void {
    if (!this.handlers.has(type)) {
      this.handlers.set(type, new Set());
    }
    this.handlers.get(type)!.add(handler);

    // Return unsubscribe function
    return () => {
      this.handlers.get(type)?.delete(handler);
    };
  }

  onConnect(handler: ConnectionHandler): () => void {
    this.onConnectHandlers.add(handler);
    return () => this.onConnectHandlers.delete(handler);
  }

  onDisconnect(handler: ConnectionHandler): () => void {
    this.onDisconnectHandlers.add(handler);
    return () => this.onDisconnectHandlers.delete(handler);
  }

  getConnectionStatus(): boolean {
    return this.isConnected;
  }
}

export const wsClient = new WebSocketClient();
export default WebSocketClient;
