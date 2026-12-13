import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  MessageSquare, X, Send, Bot, User, Sparkles, 
  ExternalLink, ArrowRight, CheckCircle2, RotateCcw,
  Minus, Maximize2, Minimize2, ChevronUp, ArrowLeftRight
} from 'lucide-react';
import { chatbotApi } from '../api/chatbotApi';
import { useComparison } from '../context/ComparisonContext';

const SUGGESTED_PROMPTS = [
  'Education schemes in Tamil Nadu',
  'Farmer schemes in Rajasthan',
  'Women welfare schemes in West Bengal',
  'PM-KISAN Scheme',
  'AICTE Pragati Scholarship for Girls',
  'Majhi Ladki Bahin Scheme in Maharashtra'
];

const INITIAL_MESSAGE = {
  sender: 'bot',
  text: 'Namaste! I am your **SchemeSync AI Assistant**.\n\nI can help you discover verified government schemes across our three specialized welfare sectors:\n1. 🎓 **Students & Education** (Scholarships, tuition support, fellowships, student loans)\n2. 🌾 **Farmers & Agriculture** (Crop insurance, subsidies, income assistance)\n3. 👩 **Women Welfare** (Maternity benefits, women empowerment, financial support)\n\nTry asking: *"Education schemes in Tamil Nadu"*, *"Farmer schemes in Rajasthan"*, or *"Women welfare schemes in West Bengal"*.',
  source: 'Verified Knowledge Base'
};

// Helper to render markdown text with bold, bullet points, headers, and clickable links
const FormattedMessage = ({ text, onInternalLinkClick }) => {
  if (!text) return null;

  // Split into paragraphs / lines
  const lines = text.split('\n');

  const parseInline = (lineText) => {
    // Match markdown links [label](url) and **bold**
    const parts = [];
    let remaining = lineText;

    while (remaining.length > 0) {
      // Find earliest link or bold
      const linkMatch = remaining.match(/\[(.*?)\]\((.*?)\)/);
      const boldMatch = remaining.match(/\*\*(.*?)\*\*/);

      let earliestType = null;
      let earliestIndex = remaining.length;

      if (linkMatch && linkMatch.index < earliestIndex) {
        earliestType = 'link';
        earliestIndex = linkMatch.index;
      }
      if (boldMatch && boldMatch.index < earliestIndex) {
        earliestType = 'bold';
        earliestIndex = boldMatch.index;
      }

      if (!earliestType) {
        parts.push(remaining);
        break;
      }

      // Add text before match
      if (earliestIndex > 0) {
        parts.push(remaining.substring(0, earliestIndex));
      }

      if (earliestType === 'link') {
        const [full, label, url] = linkMatch;
        if (url.startsWith('/')) {
          parts.push(
            <a
              key={parts.length}
              href={url}
              onClick={(e) => {
                e.preventDefault();
                onInternalLinkClick(url);
              }}
              style={{ color: '#2563eb', fontWeight: 600, textDecoration: 'underline' }}
            >
              {label}
            </a>
          );
        } else {
          parts.push(
            <a
              key={parts.length}
              href={url}
              target="_blank"
              rel="noopener noreferrer"
              style={{ color: '#2563eb', fontWeight: 600, textDecoration: 'underline' }}
            >
              {label} ↗
            </a>
          );
        }
        remaining = remaining.substring(earliestIndex + full.length);
      } else if (earliestType === 'bold') {
        const [full, boldContent] = boldMatch;
        parts.push(<strong key={parts.length} style={{ color: 'var(--primary-900)' }}>{boldContent}</strong>);
        remaining = remaining.substring(earliestIndex + full.length);
      }
    }

    return parts;
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
      {lines.map((line, idx) => {
        const trimmed = line.trim();
        if (!trimmed) {
          return <div key={idx} style={{ height: '0.4rem' }} />;
        }

        // Header ###
        if (trimmed.startsWith('###')) {
          const headerText = trimmed.replace(/^###\s*/, '');
          return (
            <h5 key={idx} style={{ margin: '0.5rem 0 0.2rem', color: 'var(--primary-900)', fontSize: '0.9rem', fontWeight: 700 }}>
              {parseInline(headerText)}
            </h5>
          );
        }

        // Horizontal rule
        if (trimmed === '---') {
          return <hr key={idx} style={{ border: 'none', borderTop: '1px solid #e2e8f0', margin: '0.4rem 0' }} />;
        }

        // Bullet point
        if (trimmed.startsWith('•') || trimmed.startsWith('-') || trimmed.startsWith('*')) {
          const bulletContent = trimmed.replace(/^[•\-\*]\s*/, '');
          return (
            <div key={idx} style={{ display: 'flex', gap: '0.35rem', paddingLeft: '0.5rem', fontSize: '0.825rem' }}>
              <span style={{ color: 'var(--primary-600)', fontWeight: 'bold' }}>•</span>
              <div>{parseInline(bulletContent)}</div>
            </div>
          );
        }

        return (
          <p key={idx} style={{ margin: 0, fontSize: '0.85rem' }}>
            {parseInline(line)}
          </p>
        );
      })}
    </div>
  );
};

export const ChatbotDrawer = () => {
  const navigate = useNavigate();
  const {
    selectedSchemes,
    isSelected,
    toggleSelectScheme,
    clearSelection,
    openComparison,
    isComparing,
    restoreChatbotCount
  } = useComparison();

  const [isOpen, setIsOpen] = useState(false);
  const [isMinimized, setIsMinimized] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);
  const [messages, setMessages] = useState([INITIAL_MESSAGE]);
  const [conversationContext, setConversationContext] = useState({});
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // Restore chatbot when triggered by comparison panel ("Back to Chat")
  useEffect(() => {
    if (restoreChatbotCount > 0) {
      setIsOpen(true);
      setIsMinimized(false);
    }
  }, [restoreChatbotCount]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    if (isOpen) {
      scrollToBottom();
    }
  }, [messages, isOpen]);

  const executeQuery = async (queryText) => {
    if (!queryText.trim() || loading) return;

    const userMsg = queryText.trim();
    setInput('');

    // Preserve multi-turn history
    setMessages(prev => [...prev, { sender: 'user', text: userMsg }]);
    setLoading(true);

    try {
      const res = await chatbotApi.sendQuery(userMsg, messages, conversationContext);
      if (res.context) {
        setConversationContext(res.context);
      }
      setMessages(prev => [
        ...prev,
        {
          sender: 'bot',
          text: res.answer,
          source: res.source,
          schemes: res.referenced_schemes || []
        }
      ]);
    } catch (err) {
      setMessages(prev => [
        ...prev,
        {
          sender: 'bot',
          text: 'Sorry, I encountered an issue retrieving information. Please ensure the backend server is running or browse the Scheme Explorer.',
          source: 'System Error'
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleSend = (e) => {
    e.preventDefault();
    executeQuery(input);
  };

  const handleResetChat = () => {
    setMessages([INITIAL_MESSAGE]);
    setConversationContext({});
    clearSelection();
  };

  const handleNavigateScheme = (portalPath) => {
    navigate(portalPath);
  };

  return (
    <>
      {/* Floating Chatbot FAB (Available when closed or minimized) */}
      {(!isOpen || isMinimized) && (
        <button 
          className={`chatbot-fab ${isComparing ? 'fab-comparing-active' : ''}`} 
          onClick={() => { setIsOpen(true); setIsMinimized(false); }} 
          title={isComparing ? "Restore AI Scheme Assistant (Comparison Active)" : "Open AI Scheme Assistant"}
        >
          <Bot style={{ width: '1.75rem', height: '1.75rem' }} />
          {isComparing && (
            <span className="fab-badge fab-badge-compare" title="Active Scheme Comparison">
              <ArrowLeftRight size={12} />
            </span>
          )}
          {selectedSchemes.length > 0 && !isComparing && (
            <span className="fab-badge fab-badge-count" title={`${selectedSchemes.length} schemes selected`}>
              {selectedSchemes.length}
            </span>
          )}
        </button>
      )}

      {/* Main Chatbot Window */}
      {isOpen && !isMinimized && (
        <div className={`chatbot-window ${isExpanded ? 'expanded' : ''}`}>
          {/* Header */}
          <div className="chat-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <Sparkles style={{ width: '1.25rem', height: '1.25rem', color: 'var(--accent-emerald)' }} />
              <div>
                <h4 style={{ color: 'white', fontSize: '0.95rem', margin: 0, fontWeight: 700 }}>
                  SchemeSync AI Assistant {isExpanded ? '— Expanded View' : ''}
                </h4>
                <span style={{ fontSize: '0.725rem', color: '#cbd5e1' }}>Students • Farmers • Women Welfare</span>
              </div>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <button 
                onClick={handleResetChat} 
                title="Reset Conversation"
                className="chat-header-btn"
              >
                <RotateCcw style={{ width: '0.95rem', height: '0.95rem' }} />
              </button>
              <button 
                onClick={() => setIsMinimized(true)} 
                title="Minimize Chatbot"
                className="chat-header-btn"
              >
                <Minus style={{ width: '1rem', height: '1rem' }} />
              </button>
              <button 
                onClick={() => setIsExpanded(!isExpanded)} 
                title={isExpanded ? "Restore Normal Screen Size" : "Increase Chatbox Screen Size"}
                className="chat-header-btn"
              >
                {isExpanded ? (
                  <Minimize2 style={{ width: '0.95rem', height: '0.95rem' }} />
                ) : (
                  <Maximize2 style={{ width: '0.95rem', height: '0.95rem' }} />
                )}
              </button>
              <button 
                onClick={() => { setIsOpen(false); setIsMinimized(false); }} 
                title="Close Assistant"
                className="chat-header-btn"
              >
                <X style={{ width: '1.1rem', height: '1.1rem' }} />
              </button>
            </div>
          </div>

          {/* Active Comparison Indicator in Chatbot */}
          {isComparing && (
            <div className="chat-active-comparison-banner">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                <ArrowLeftRight size={13} style={{ color: 'var(--accent-emerald)' }} />
                <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--primary-900)' }}>
                  Active Scheme Comparison Open
                </span>
              </div>
              <button
                type="button"
                className="btn-chat-view-comparison"
                onClick={() => setIsMinimized(true)}
                title="Minimize chat to view comparison table"
              >
                View Side-by-Side Table
              </button>
            </div>
          )}

          {/* Quick Suggestion Chips */}
          <div className="chat-suggestions">
            {SUGGESTED_PROMPTS.map((prompt, pIdx) => (
              <button
                key={pIdx}
                type="button"
                className="chat-chip"
                onClick={() => executeQuery(prompt)}
                disabled={loading}
              >
                {prompt}
              </button>
            ))}
          </div>

          {/* Messages Container */}
          <div className="chat-messages">
            {messages.map((msg, index) => (
              <div key={index} className={`chat-msg ${msg.sender}`}>
                {msg.sender === 'bot' ? (
                  <>
                    <FormattedMessage text={msg.text} onInternalLinkClick={handleNavigateScheme} />

                    {/* Rich Scheme Cards */}
                    {msg.schemes && msg.schemes.length > 0 && (
                      <div 
                        className={isExpanded ? "chat-schemes-grid" : ""}
                        style={{ 
                          marginTop: '0.65rem', 
                          display: isExpanded ? 'grid' : 'flex', 
                          flexDirection: isExpanded ? undefined : 'column', 
                          gap: '0.6rem' 
                        }}
                      >
                        {msg.schemes.map((scheme, sIdx) => {
                          const isSchemeSelected = isSelected(scheme.scheme_id);
                          const isSelectionMaxed = selectedSchemes.length >= 2 && !isSchemeSelected;

                          return (
                            <div 
                              key={sIdx} 
                              className={`chat-scheme-card ${isSchemeSelected ? 'is-selected-for-compare' : ''}`}
                            >
                              <div className="chat-scheme-header">
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.5rem' }}>
                                  <div className="chat-scheme-title" style={{ flex: 1, margin: 0 }}>
                                    {scheme.scheme_name}
                                  </div>
                                  <label 
                                    className={`chat-compare-checkbox ${isSchemeSelected ? 'checked' : ''} ${isSelectionMaxed ? 'disabled' : ''}`}
                                    onClick={(e) => e.stopPropagation()}
                                    title={
                                      isSchemeSelected 
                                        ? "Selected for comparison. Click to uncheck." 
                                        : isSelectionMaxed 
                                          ? "Maximum 2 schemes can be selected. Uncheck one first." 
                                          : "Select scheme to compare"
                                    }
                                  >
                                    <input
                                      type="checkbox"
                                      checked={isSchemeSelected}
                                      onChange={() => toggleSelectScheme(scheme)}
                                      disabled={isSelectionMaxed}
                                    />
                                    <span>{isSchemeSelected ? 'Selected' : 'Compare'}</span>
                                  </label>
                                </div>
                                <div className="chat-scheme-badges" style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', marginTop: '0.35rem' }}>
                                  <span className="chat-badge chat-badge-category">
                                    {scheme.sector_display || scheme.category_display}
                                  </span>
                                  <span className="chat-badge" style={{ background: '#e0e7ff', color: '#3730a3', fontSize: '0.7rem', padding: '0.15rem 0.5rem', borderRadius: '9999px', fontWeight: 600 }}>
                                    🏛️ {scheme.scheme_type_display || scheme.scheme_type}
                                  </span>
                                  <span className="chat-badge chat-badge-state">
                                    📍 {scheme.applicable_state}
                                  </span>
                                </div>
                              </div>

                              {/* Short Description */}
                              <div className="chat-scheme-section">
                                <strong>📝 Summary:</strong>
                                <p style={{ margin: 0, fontSize: '0.78rem', color: 'var(--gray-700)' }}>
                                  {scheme.short_description}
                                </p>
                              </div>

                              {/* Benefits */}
                              {(scheme.benefit_amount || scheme.benefits) && (
                                <div className="chat-scheme-section" style={{ fontSize: '0.78rem' }}>
                                  <strong style={{ display: 'inline', marginRight: '0.3rem' }}>🎁 Benefits:</strong>
                                  <span style={{ color: 'var(--accent-emerald)', fontWeight: 600 }}>
                                    {scheme.benefit_amount ? `${scheme.benefit_amount} — ` : ''}{scheme.benefits}
                                  </span>
                                </div>
                              )}

                              {/* Eligibility Criteria */}
                              {scheme.eligibility_rules && scheme.eligibility_rules.length > 0 && (
                                <div className="chat-scheme-section">
                                  <strong>✅ Key Eligibility:</strong>
                                  <ul className="chat-scheme-rules">
                                    {scheme.eligibility_rules.slice(0, 4).map((rule, rIdx) => (
                                      <li key={rIdx}>{rule}</li>
                                    ))}
                                  </ul>
                                </div>
                              )}

                              {/* Required Documents */}
                              {scheme.required_documents && scheme.required_documents.length > 0 && (
                                <div className="chat-scheme-section" style={{ fontSize: '0.75rem' }}>
                                  <strong>📄 Required Documents:</strong>
                                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.3rem', marginTop: '0.25rem' }}>
                                    {scheme.required_documents.map((doc, dIdx) => (
                                      <span key={dIdx} style={{ background: '#f1f5f9', color: '#475569', padding: '0.15rem 0.45rem', borderRadius: '4px', fontSize: '0.7rem' }}>
                                        {doc}
                                      </span>
                                    ))}
                                  </div>
                                </div>
                              )}

                              {/* Actions */}
                              <div className="chat-scheme-actions" style={{ marginTop: '0.5rem', display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
                                <button
                                  type="button"
                                  onClick={() => handleNavigateScheme(scheme.portal_path)}
                                  className="chat-btn chat-btn-primary"
                                >
                                  View Full Details & Apply <ArrowRight size={11} />
                                </button>
                                <button
                                  type="button"
                                  onClick={() => toggleSelectScheme(scheme)}
                                  className={`chat-btn ${isSchemeSelected ? 'chat-btn-selected-compare' : 'chat-btn-outline'}`}
                                  disabled={isSelectionMaxed}
                                  title={isSelectionMaxed ? "Max 2 schemes can be compared" : "Toggle compare selection"}
                                >
                                  <ArrowLeftRight size={11} />
                                  {isSchemeSelected ? 'Selected' : 'Compare'}
                                </button>
                                {scheme.application_link && (
                                  <a
                                    href={scheme.application_link}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="chat-btn chat-btn-outline"
                                  >
                                    Official Portal <ExternalLink size={11} />
                                  </a>
                                )}
                                {scheme.official_website && scheme.official_website !== scheme.application_link && (
                                  <a
                                    href={scheme.official_website}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="chat-btn chat-btn-outline"
                                    style={{ color: 'var(--gray-600)' }}
                                  >
                                    Dept Website <ExternalLink size={11} />
                                  </a>
                                )}
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </>
                ) : (
                  <p style={{ margin: 0 }}>{msg.text}</p>
                )}

                {msg.source && (
                  <span style={{ display: 'block', fontSize: '0.675rem', marginTop: '0.35rem', opacity: 0.75 }}>
                    {msg.source}
                  </span>
                )}
              </div>
            ))}

            {loading && (
              <div className="chat-msg bot" style={{ fontStyle: 'italic', color: 'var(--gray-600)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span className="loading-spinner" style={{ width: '0.9rem', height: '0.9rem', borderWidth: '2px' }} />
                <span>Searching verified government schemes database...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Docked Scheme Selection Bar for Comparison */}
          {selectedSchemes.length > 0 && (
            <div className="chat-selection-dock">
              <div className="chat-selection-dock-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                  <span className="chat-selection-badge-count">
                    {selectedSchemes.length}/2
                  </span>
                  <span style={{ fontSize: '0.825rem', fontWeight: 700, color: 'var(--primary-900)' }}>
                    {selectedSchemes.length} of 2 schemes selected
                  </span>
                </div>
                <button
                  type="button"
                  onClick={clearSelection}
                  className="chat-selection-clear-link"
                >
                  Clear
                </button>
              </div>

              <div className="chat-selection-pills-row">
                {selectedSchemes.map((s) => (
                  <span key={s.scheme_id} className="chat-selected-pill" title={s.scheme_name}>
                    <span className="pill-text">
                      {s.scheme_name.length > 22 ? `${s.scheme_name.slice(0, 22)}...` : s.scheme_name}
                    </span>
                    <button
                      type="button"
                      className="pill-remove-btn"
                      onClick={() => toggleSelectScheme(s)}
                      title="Remove scheme from comparison"
                    >
                      ×
                    </button>
                  </span>
                ))}
                {selectedSchemes.length === 1 && (
                  <span className="chat-selection-guide-text">
                    Select 1 more scheme
                  </span>
                )}
              </div>

              <button
                type="button"
                className="chat-btn-compare-submit"
                disabled={selectedSchemes.length !== 2}
                onClick={() => {
                  openComparison(selectedSchemes);
                  setIsMinimized(true);
                }}
                title={
                  selectedSchemes.length !== 2
                    ? "Select exactly 2 schemes to compare"
                    : "Compare both schemes side-by-side in main view"
                }
              >
                <ArrowLeftRight size={14} />
                <span>
                  {selectedSchemes.length === 2 
                    ? "Compare Selected Schemes" 
                    : `Compare Selected Schemes (${selectedSchemes.length}/2)`}
                </span>
              </button>
            </div>
          )}

          {/* Input Box */}
          <form onSubmit={handleSend} className="chat-input-box">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask e.g. Eduction Schemes for Women in Maharashtra"
            />
            <button type="submit" className="btn btn-primary btn-sm" disabled={loading || !input.trim()}>
              <Send style={{ width: '0.85rem', height: '0.85rem' }} />
            </button>
          </form>
        </div>
      )}
    </>
  );
};
