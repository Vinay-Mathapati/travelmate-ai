import React, { useEffect, useRef, useState } from 'react';
import {
  Bot,
  Globe,
  Mic,
  MicOff,
  Send,
  Sparkles,
  Trash2,
  User as UserIcon,
} from 'lucide-react';
import { api, getApiErrorMessage } from '../lib/api';
import type { ChatMessage } from '../types';

const SUGGESTED_QUESTIONS = [
  'Plan a 3-day trip to Chikkamagaluru under ₹8,000.',
  'Suggest waterfalls near Bengaluru.',
  'Find the best places for a family trip.',
  'Explain the history of Hampi.',
  'Suggest a budget-friendly trip.',
];

const LANGUAGES: { code: 'en' | 'kn' | 'hi'; label: string }[] = [
  { code: 'en', label: 'English' },
  { code: 'kn', label: 'ಕನ್ನಡ (Kannada)' },
  { code: 'hi', label: 'हिन्दी (Hindi)' },
];

export function ChatbotPage() {
  const [sessionId] = useState(() => {
    const existing = localStorage.getItem('travelmate_chat_session');
    if (existing) return existing;
    const id = `tm-${Math.random().toString(36).slice(2, 10)}`;
    localStorage.setItem('travelmate_chat_session', id);
    return id;
  });

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [language, setLanguage] = useState<'en' | 'kn' | 'hi'>('en');
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);
  const [error, setError] = useState('');
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api
      .get<ChatMessage[]>(`/api/chat/${sessionId}`)
      .then((res) => setMessages(res.data))
      .catch(() => {});
  }, [sessionId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const sendMessage = async (textOverride?: string) => {
    const text = (textOverride ?? input).trim();
    if (!text || loading) return;

    setError('');
    if (!textOverride) setInput('');

    const optimisticUser: ChatMessage = {
      session_id: sessionId,
      role: 'user',
      language,
      message: text,
    };
    setMessages((prev) => [...prev, optimisticUser]);
    setLoading(true);

    try {
      const res = await api.post<ChatMessage>('/api/chat', {
        message: text,
        session_id: sessionId,
        language,
      });
      setMessages((prev) => [...prev, res.data]);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const clearChat = async () => {
    try {
      await api.delete(`/api/chat/${sessionId}`);
      setMessages([]);
      setError('');
    } catch (err) {
      setError(getApiErrorMessage(err));
    }
  };

  const handleVoiceInput = () => {
    const SpeechRec = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRec) {
      setError('Voice input requires Chrome/Edge Web Speech API support.');
      return;
    }
    const recognition = new SpeechRec();
    recognition.lang = language === 'kn' ? 'kn-IN' : language === 'hi' ? 'hi-IN' : 'en-IN';
    recognition.interimResults = false;
    setListening(true);
    setError('');

    recognition.onresult = (event: any) => {
      const transcript = event.results?.[0]?.[0]?.transcript || '';
      setInput((prev) => (prev ? `${prev} ${transcript}` : transcript));
      setListening(false);
    };
    recognition.onerror = () => {
      setListening(false);
      setError('Could not capture voice audio. Check microphone permissions.');
    };
    recognition.onend = () => setListening(false);
    recognition.start();
  };

  const latestMemory = [...messages]
    .reverse()
    .find((m) => m.preferences_snapshot && Object.keys(m.preferences_snapshot).length > 0)
    ?.preferences_snapshot;

  return (
    <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-teal-600">
            Conversational RAG + Multi-Agent AI
          </span>
          <h1 className="mt-1 text-3xl font-extrabold text-navy-900">AI Travel Assistant</h1>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <div className="flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 shadow-sm">
            <Globe className="h-4 w-4 text-teal-600" />
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value as 'en' | 'kn' | 'hi')}
              className="bg-transparent text-xs font-bold text-navy-900 focus:outline-none"
              aria-label="Select chatbot language"
            >
              {LANGUAGES.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={clearChat}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-bold text-slate-700 hover:bg-red-50 hover:text-red-700 hover:border-red-200 transition"
          >
            <Trash2 className="h-3.5 w-3.5" />
            Clear Chat
          </button>
        </div>
      </div>

      {/* Remembered Preferences Pill Bar */}
      {latestMemory && Object.keys(latestMemory).length > 0 && (
        <div className="mb-4 flex flex-wrap items-center gap-2 rounded-2xl border border-teal-100 bg-teal-50/70 px-4 py-2.5 text-xs text-teal-900">
          <Sparkles className="h-3.5 w-3.5 text-teal-600" />
          <span className="font-bold">Remembered Preferences:</span>
          {latestMemory.destination && (
            <span className="rounded-full bg-white px-2.5 py-0.5 font-semibold">Dest: {latestMemory.destination}</span>
          )}
          {latestMemory.num_days && (
            <span className="rounded-full bg-white px-2.5 py-0.5 font-semibold">{latestMemory.num_days} Days</span>
          )}
          {latestMemory.total_budget_inr && (
            <span className="rounded-full bg-white px-2.5 py-0.5 font-semibold">
              Budget: ₹{Number(latestMemory.total_budget_inr).toLocaleString()}
            </span>
          )}
          {latestMemory.travel_type && (
            <span className="rounded-full bg-white px-2.5 py-0.5 font-semibold">{latestMemory.travel_type}</span>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Main Chat Window */}
        <div className="lg:col-span-8 flex flex-col rounded-3xl border border-slate-200 bg-white shadow-card overflow-hidden h-[620px]">
          <div className="flex-1 overflow-y-auto p-5 space-y-4 bg-slate-50/50">
            {messages.length === 0 && (
              <div className="my-10 text-center max-w-md mx-auto">
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-teal-600 to-sky-500 text-white shadow-md mb-4">
                  <Bot className="h-7 w-7" />
                </div>
                <h2 className="text-lg font-extrabold text-navy-900">Ask TravelMate AI anything</h2>
                <p className="mt-1.5 text-xs leading-relaxed text-slate-500">
                  I retrieve verified Karnataka tourism knowledge via FAISS RAG, check live Open-Meteo weather,
                  calculate budgets, and remember your trip preferences across messages.
                </p>
              </div>
            )}

            {messages.map((m, idx) => {
              const isUser = m.role === 'user';
              return (
                <div key={idx} className={`flex gap-3 ${isUser ? 'justify-end' : 'justify-start'}`}>
                  {!isUser && (
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-teal-600 text-white mt-1">
                      <Bot className="h-4 w-4" />
                    </div>
                  )}
                  <div
                    className={`max-w-[82%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                      isUser
                        ? 'bg-gradient-to-r from-navy-900 to-navy-800 text-white rounded-br-sm'
                        : 'bg-white border border-slate-200 text-slate-800 shadow-sm rounded-bl-sm'
                    }`}
                  >
                    <div className="whitespace-pre-line">{m.message}</div>

                    {!isUser && m.sources && m.sources.length > 0 && (
                      <div className="mt-3 border-t border-slate-100 pt-2 flex flex-wrap gap-1.5">
                        {m.sources.slice(0, 3).map((s, sIdx) => (
                          <span
                            key={sIdx}
                            className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[10px] font-semibold text-slate-600"
                          >
                            RAG: {s.destination} · {s.topic}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                  {isUser && (
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-sky-100 text-sky-700 mt-1">
                      <UserIcon className="h-4 w-4" />
                    </div>
                  )}
                </div>
              );
            })}

            {loading && (
              <div className="flex items-center gap-3">
                <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-teal-600 text-white">
                  <Bot className="h-4 w-4" />
                </div>
                <div className="flex items-center gap-1.5 rounded-2xl border border-slate-200 bg-white px-4 py-3 shadow-sm">
                  <span className="h-2 w-2 rounded-full bg-teal-500 typing-dot" />
                  <span className="h-2 w-2 rounded-full bg-teal-500 typing-dot" style={{ animationDelay: '0.2s' }} />
                  <span className="h-2 w-2 rounded-full bg-teal-500 typing-dot" style={{ animationDelay: '0.4s' }} />
                </div>
              </div>
            )}
            <div ref={endRef} />
          </div>

          {error && (
            <div className="border-t border-red-200 bg-red-50 px-4 py-2 text-xs text-red-700">{error}</div>
          )}

          {/* Input Bar */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="border-t border-slate-200 bg-white p-3.5 flex items-center gap-2.5"
          >
            <button
              type="button"
              onClick={handleVoiceInput}
              className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border transition ${
                listening
                  ? 'border-red-300 bg-red-50 text-red-600 animate-pulse'
                  : 'border-slate-200 bg-slate-50 text-slate-600 hover:bg-slate-100'
              }`}
              title="Voice input"
            >
              {listening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
            </button>

            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={`Ask in ${LANGUAGES.find((l) => l.code === language)?.label}...`}
              className="flex-1 rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm focus:border-teal-500 focus:bg-white focus:outline-none"
            />

            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="flex h-10 items-center gap-1.5 rounded-xl bg-gradient-to-r from-teal-600 to-sky-600 px-4 text-xs font-bold text-white shadow-sm hover:opacity-95 disabled:opacity-50"
            >
              <Send className="h-3.5 w-3.5" />
              Send
            </button>
          </form>
        </div>

        {/* Suggested Prompts Sidebar */}
        <div className="lg:col-span-4 space-y-4">
          <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-card">
            <h3 className="text-sm font-extrabold text-navy-900 mb-3">Suggested Questions</h3>
            <div className="space-y-2">
              {SUGGESTED_QUESTIONS.map((q) => (
                <button
                  key={q}
                  onClick={() => sendMessage(q)}
                  className="w-full text-left rounded-2xl border border-slate-100 bg-slate-50 px-3.5 py-2.5 text-xs font-semibold text-slate-700 hover:border-teal-200 hover:bg-teal-50 hover:text-teal-900 transition"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>

          <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-card text-xs text-slate-600 space-y-2">
            <h3 className="text-sm font-extrabold text-navy-900">How TravelMate AI Answers</h3>
            <p>1. Searches FAISS vector index of verified Karnataka tourism documents.</p>
            <p>2. Checks live weather via Open-Meteo API &amp; road distance via OSRM / Google Routes.</p>
            <p>3. Remembers your destination, budget, duration &amp; group type within this session.</p>
          </div>
        </div>
      </div>
    </div>
  );
}
