import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { apiClient } from '../api/client';
import { AppShell } from '../components/AppShell';

export function ChatPage() {
  const { t, lang } = useApp();
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const transcriptEndRef = useRef(null);
  const chat = t.chat;

  useEffect(() => {
    transcriptEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages, sending]);

  const sendMessage = async (event) => {
    event.preventDefault();
    const content = draft.trim();
    if (!content || sending) return;

    const nextMessages = [...messages, { role: 'user', content }];
    setDraft('');
    setError('');
    setSending(true);
    try {
      const recentContext = [...messages.slice(-10), nextMessages[nextMessages.length - 1]];
      const response = await apiClient.chat(recentContext, lang);
      setMessages([...nextMessages, { role: 'assistant', content: response.reply }].slice(-40));
    } catch (requestError) {
      setDraft(content);
      setError(requestError.message || chat.error);
    } finally {
      setSending(false);
    }
  };

  const startNewChat = () => {
    setMessages([]);
    setDraft('');
    setError('');
  };

  return (
    <AppShell>
      <section className="chat-page step-fade" aria-labelledby="chat-title">
        <div className="chat-heading">
          <div>
            <p className="type-eyebrow">{t.brand}</p>
            <h1 id="chat-title" className="type-page-title">{chat.title}</h1>
            <p className="type-helper">{chat.intro}</p>
          </div>
          <button type="button" className="btn-ghost" onClick={startNewChat} disabled={sending}>
            {chat.newChat}
          </button>
        </div>

        <div className="chat-emergency" role="note">
          <strong>{chat.emergency}</strong>
          <a href="tel:112">{t.call112Now}</a>
        </div>

        <p className="chat-privacy">{chat.privacy}</p>

        <div className="chat-transcript" aria-live="polite" aria-relevant="additions text">
          <div className="chat-message chat-message-assistant">{chat.greeting}</div>
          {messages.map((message, index) => (
            <div
              className={`chat-message chat-message-${message.role}`}
              key={`${index}-${message.role}`}
            >
              {message.content}
            </div>
          ))}
          {sending && (
            <div className="chat-message chat-message-assistant" role="status">
              {chat.sending}
            </div>
          )}
          <div ref={transcriptEndRef} />
        </div>

        {error && (
          <div className="chat-error" role="alert">
            <span>{error}</span>
            <Link to="/finder">{t.navFinder}</Link>
          </div>
        )}

        <form className="chat-composer" onSubmit={sendMessage}>
          <label htmlFor="chat-message" className="type-helper">{chat.inputLabel}</label>
          <div className="chat-composer-row">
            <textarea
              id="chat-message"
              className="sc-textarea"
              rows={2}
              maxLength={2000}
              placeholder={chat.inputPlaceholder}
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              disabled={sending}
            />
            <button type="submit" className="btn-primary" disabled={sending || !draft.trim()}>
              {sending ? chat.sending : chat.send}
            </button>
          </div>
          <p className="chat-disclaimer">{chat.disclaimer}</p>
        </form>
      </section>
    </AppShell>
  );
}
