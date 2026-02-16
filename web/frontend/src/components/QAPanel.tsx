import { useState, useRef, useEffect } from "react";
import { QAMessage, CodeSection } from "../types";
import { askQuestion } from "../api";

interface QAPanelProps {
  prNumber: number | null;
  stepIndex: number;
  focusIndex: number | null;
  repoPath: string;
  onHighlightSections: (sections: CodeSection[]) => void;
}

export function QAPanel({
  prNumber,
  stepIndex,
  focusIndex,
  repoPath,
  onHighlightSections,
}: QAPanelProps) {
  const [messages, setMessages] = useState<QAMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Clear messages when step changes
  useEffect(() => {
    setMessages([]);
    onHighlightSections([]);
  }, [stepIndex, prNumber]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!input.trim() || !prNumber || loading) return;

    const userMessage: QAMessage = { role: "user", content: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const response = await askQuestion(
        input,
        prNumber,
        stepIndex,
        focusIndex,
        messages,
        repoPath
      );

      const assistantMessage: QAMessage = {
        role: "assistant",
        content: response.answer,
        relevant_sections: response.relevant_sections,
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Highlight relevant code sections
      if (response.relevant_sections.length > 0) {
        onHighlightSections(response.relevant_sections);
      }
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Error: ${error instanceof Error ? error.message : "Failed to get response"}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function handleClearHistory() {
    setMessages([]);
    onHighlightSections([]);
  }

  return (
    <div className="qa-panel">
      <header className="qa-header">
        <h3>💬 Ask a Question</h3>
        {messages.length > 0 && (
          <button className="clear-btn" onClick={handleClearHistory}>
            Clear
          </button>
        )}
      </header>

      <div className="messages">
        {messages.length === 0 && (
          <div className="empty-state">
            <p>Ask questions about the current code changes.</p>
            <p className="examples">
              Try:
              <br />
              "Why was this changed?"
              <br />
              "What does this function do?"
              <br />
              "Are there similar patterns elsewhere?"
            </p>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            <div className="message-content">{msg.content}</div>
            {msg.relevant_sections && msg.relevant_sections.length > 0 && (
              <div className="code-refs">
                <small>Referenced code:</small>
                <ul>
                  {msg.relevant_sections.map((section, j) => (
                    <li key={j}>
                      {section.file_path}:{section.start_line}-{section.end_line}
                      <span className="annotation">{section.annotation}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="message assistant loading">
            <div className="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <form className="input-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={prNumber ? "Ask about this code..." : "Load a PR first"}
          disabled={!prNumber || loading}
        />
        <button type="submit" disabled={!prNumber || loading || !input.trim()}>
          Ask
        </button>
      </form>
    </div>
  );
}
