import { useState } from "react";

export default function App() {
  const [text, setText] = useState("");
  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!text.trim()) return;
    setLoading(true);
    setError(null);
    setSummary("");
    try {
      const res = await fetch("http://localhost:8000/summarize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, length: "short", max_tokens: 150 }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Request failed");
      }
      const data = await res.json();
      console.log("DATA FROM BACKEND:", data);
      console.log("SUMMARY RECEIVED:", data.summary);
      if (data.error) {
       setError(data.error);
      } else {
        setSummary(data.summary);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 800, margin: "2rem auto", padding: 20 }}>
      <h1>AI Summarizer</h1>
      <form onSubmit={handleSubmit}>
        <textarea
          placeholder="Paste article text here..."
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={10}
          style={{ width: "100%", padding: 8 }}
        />
        <div style={{ marginTop: 8 }}>
          <button type="submit" disabled={loading}>Summarize</button>
        </div>
      </form>
      {loading && <p>Processing…</p>}
      {error && <p style={{ color: "red" }}>Error: {error}</p>}
      {summary && (
        <div style={{ marginTop: 16 }}>
          <h3>Summary</h3>
          <p>{summary}</p>
        </div>
      )}
    </div>
  );
}
