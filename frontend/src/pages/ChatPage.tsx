import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import { useResetChat, useSendMessage } from '../hooks/useChat';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

const WELCOME: Message = {
  role: 'assistant',
  content:
    "Merhaba! Ben **Barista Bot** 🤖☕ Size nasıl yardımcı olabilirim? Dükkân aramak, menüyü incelemek veya sipariş vermek için doğal dilde yazabilirsiniz.",
};

export function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([WELCOME]);
  const [input, setInput] = useState('');
  const sendMutation = useSendMessage();
  const resetMutation = useResetChat();
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll aşağı
  useEffect(() => {
    scrollRef.current?.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: 'smooth',
    });
  }, [messages, sendMutation.isPending]);

  const handleSend = async () => {
    const text = input.trim();
    if (!text || sendMutation.isPending) return;

    setMessages((prev) => [...prev, { role: 'user', content: text }]);
    setInput('');

    try {
      const response = await sendMutation.mutateAsync(text);
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: response.reply },
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: `⚠️ Bir hata oluştu: ${err.response?.data?.detail || err.message}`,
        },
      ]);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleReset = async () => {
    try {
      await resetMutation.mutateAsync();
    } catch {
      // backend history yoksa yoksay
    }
    setMessages([WELCOME]);
  };

  return (
    <div className="h-screen bg-gradient-to-br from-stone-900 via-amber-950 to-stone-900 text-white flex flex-col">
      {/* HEADER */}
      <header className="border-b border-white/10 backdrop-blur-sm bg-stone-900/70">
        <div className="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2 hover:opacity-80">
            <span className="text-2xl">☕</span>
            <span className="text-xl font-bold">CoffeeCell</span>
          </Link>
          <div className="flex items-center gap-3">
            <h1 className="text-lg font-semibold text-amber-300">
              🤖 Barista Bot
            </h1>
            <button
              onClick={handleReset}
              className="text-xs text-stone-400 hover:text-amber-300 px-2 py-1 border border-white/10 rounded-md"
              title="Sohbeti temizle"
            >
              🔄 Sıfırla
            </button>
          </div>
        </div>
      </header>

      {/* MESSAGES */}
      <div
        ref={scrollRef}
        className="flex-1 overflow-y-auto"
      >
        <div className="max-w-4xl mx-auto px-4 py-6 space-y-4">
          {messages.map((msg, i) => (
            <MessageBubble key={i} message={msg} />
          ))}

          {sendMutation.isPending && (
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 rounded-full bg-amber-500/20 flex items-center justify-center shrink-0">
                🤖
              </div>
              <div className="bg-white/5 border border-white/10 rounded-2xl rounded-tl-sm px-4 py-3">
                <div className="flex gap-1">
                  <span
                    className="w-2 h-2 bg-amber-400 rounded-full animate-bounce"
                    style={{ animationDelay: '0ms' }}
                  />
                  <span
                    className="w-2 h-2 bg-amber-400 rounded-full animate-bounce"
                    style={{ animationDelay: '150ms' }}
                  />
                  <span
                    className="w-2 h-2 bg-amber-400 rounded-full animate-bounce"
                    style={{ animationDelay: '300ms' }}
                  />
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* INPUT */}
      <div className="border-t border-white/10 bg-stone-900/70 backdrop-blur-sm">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="flex gap-2">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder='Mesajınızı yazın... Örn: "Taksim`de ne var?" veya "1 latte istiyorum"'
              rows={2}
              className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-sm resize-none focus:outline-none focus:border-amber-500"
              disabled={sendMutation.isPending}
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || sendMutation.isPending}
              className="bg-amber-500 hover:bg-amber-600 disabled:opacity-40 disabled:cursor-not-allowed text-stone-900 font-semibold rounded-xl px-6 transition self-stretch"
            >
              Gönder
            </button>
          </div>
          <p className="text-xs text-stone-500 mt-2">
            💡 Enter: gönder · Shift+Enter: yeni satır
          </p>
        </div>
      </div>
    </div>
  );
}

// -----------------------------
// MESSAGE BUBBLE
// -----------------------------
function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === 'user';
  return (
    <div className={`flex items-start gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div
        className={`w-8 h-8 rounded-full flex items-center justify-center text-sm shrink-0 ${
          isUser ? 'bg-amber-500 text-stone-900' : 'bg-amber-500/20'
        }`}
      >
        {isUser ? '👤' : '🤖'}
      </div>
      <div
        className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm ${
          isUser
            ? 'bg-amber-500 text-stone-900 rounded-tr-sm'
            : 'bg-white/5 border border-white/10 rounded-tl-sm'
        }`}
      >
        {isUser ? (
          <p className="whitespace-pre-wrap">{message.content}</p>
        ) : (
          <ReactMarkdown
            components={{
              p: ({ children }) => (
                <p className="my-1 whitespace-pre-wrap leading-relaxed">{children}</p>
              ),
              strong: ({ children }) => (
                <strong className="text-amber-200">{children}</strong>
              ),
              ul: ({ children }) => (
                <ul className="list-disc list-inside my-2 space-y-1">{children}</ul>
              ),
              ol: ({ children }) => (
                <ol className="list-decimal list-inside my-2 space-y-1">{children}</ol>
              ),
              code: ({ children }) => (
                <code className="bg-stone-800 px-1 py-0.5 rounded text-xs">
                  {children}
                </code>
              ),
              a: ({ href, children }) => (
                <a
                  href={href}
                  className="text-amber-300 underline"
                  target="_blank"
                  rel="noreferrer"
                >
                  {children}
                </a>
              ),
            }}
          >
            {message.content}
          </ReactMarkdown>
        )}
      </div>
    </div>
  );
}