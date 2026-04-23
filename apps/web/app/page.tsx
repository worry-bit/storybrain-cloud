"use client";

import { FormEvent, useState } from "react";

type StoryResponse = {
  session_id: string;
  answer: string;
  narration_script: string;
  citations: Array<{
    title: string;
    display_text: string;
    relevance_score: number;
  }>;
  retrieval_trace: {
    id: string;
    candidate_count: number;
    selected_story_ids: string[];
  };
  tts_audio?: {
    provider: string;
    audio_url: string;
    voice_profile: string;
  } | null;
};

const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function HomePage() {
  const [query, setQuery] = useState("给 5 岁小朋友讲一个关于勇气的睡前故事，不要太刺激");
  const [childAge, setChildAge] = useState("5");
  const [includeTts, setIncludeTts] = useState(true);
  const [result, setResult] = useState<StoryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${apiBaseUrl}/v1/story/search-and-narrate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query,
          child_age: Number(childAge),
          include_tts: includeTts,
          voice_profile: "calm-bedtime"
        })
      });
      if (!response.ok) {
        throw new Error(`API returned ${response.status}`);
      }
      setResult(await response.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <section className="hero">
        <div>
          <div className="eyebrow">StoryBrain Cloud Phase 1</div>
          <h1>1000 本儿童故事的智能检索与受控朗读</h1>
          <p>
            这个最小闭环展示云侧请求理解、metadata filtering、故事检索、受控讲述、引用证据、安全决策和 mock TTS。
          </p>
          <nav className="nav">
            <a href="/admin">查看 Admin Trace</a>
            <a href={`${apiBaseUrl}/health`}>API Health</a>
          </nav>
        </div>

        <form className="card form" onSubmit={submit}>
          <label>
            Story Request
            <textarea rows={5} value={query} onChange={(event) => setQuery(event.target.value)} />
          </label>
          <div className="grid">
            <label>
              Age
              <input value={childAge} onChange={(event) => setChildAge(event.target.value)} />
            </label>
            <label>
              TTS
              <input
                type="checkbox"
                checked={includeTts}
                onChange={(event) => setIncludeTts(event.target.checked)}
              />
            </label>
          </div>
          <button disabled={loading}>{loading ? "检索中..." : "生成受控讲述"}</button>
          {error && <p>{error}</p>}
        </form>
      </section>

      {result && (
        <section className="card result">
          <div className="eyebrow">Session {result.session_id}</div>
          <h2>{result.answer}</h2>
          <p>{result.narration_script}</p>
          <p>
            Retrieval trace: {result.retrieval_trace.id}，候选数：{result.retrieval_trace.candidate_count}
          </p>
          {result.tts_audio && (
            <p>
              TTS: {result.tts_audio.provider} / {result.tts_audio.voice_profile} / {result.tts_audio.audio_url}
            </p>
          )}
          <h2>引用证据</h2>
          {result.citations.map((citation) => (
            <div className="citation" key={`${citation.title}-${citation.relevance_score}`}>
              <strong>
                {citation.title} / score {citation.relevance_score}
              </strong>
              <p>{citation.display_text}</p>
            </div>
          ))}
        </section>
      )}
    </main>
  );
}
