import { useCallback, useEffect, useMemo, useState } from "react";

type Status = {
  telegram_configured: boolean;
  openai_configured: boolean;
  has_default_channels: boolean;
  hint: string | null;
};

type PostAnalysis = {
  channel: string;
  message_id: number;
  date_iso: string;
  original_text: string;
  english_text: string;
  related_to_author: boolean;
  author_relevance_explanation: string;
  cross_post_candidate: boolean;
  cross_post_explanation: string;
  suggested_target_audience: string;
};

type AnalyzeResponse = {
  posts: PostAnalysis[];
  error: string | null;
};

function formatDate(iso: string) {
  try {
    return new Intl.DateTimeFormat(undefined, {
      dateStyle: "medium",
      timeStyle: "short",
    }).format(new Date(iso));
  } catch {
    return iso;
  }
}

export default function App() {
  const [status, setStatus] = useState<Status | null>(null);
  const [channelsInput, setChannelsInput] = useState("");
  const [authorContext, setAuthorContext] = useState("");
  const [postsPerChannel, setPostsPerChannel] = useState(10);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [filter, setFilter] = useState<"all" | "author" | "cross">("all");

  useEffect(() => {
    fetch("/api/status")
      .then((r) => r.json())
      .then(setStatus)
      .catch(() => setStatus(null));
  }, []);

  const channels = useMemo(
    () =>
      channelsInput
        .split(/[\n,]+/)
        .map((s) => s.trim())
        .filter(Boolean),
    [channelsInput]
  );

  const run = useCallback(async () => {
    setLoading(true);
    setResult(null);
    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          channels,
          posts_per_channel: postsPerChannel,
          author_context: authorContext,
        }),
      });
      const data: AnalyzeResponse = await res.json();
      setResult(data);
    } catch (e) {
      setResult({
        posts: [],
        error: e instanceof Error ? e.message : "Request failed",
      });
    } finally {
      setLoading(false);
    }
  }, [channels, postsPerChannel, authorContext]);

  const filteredPosts = useMemo(() => {
    if (!result?.posts) return [];
    if (filter === "author") return result.posts.filter((p) => p.related_to_author);
    if (filter === "cross") return result.posts.filter((p) => p.cross_post_candidate);
    return result.posts;
  }, [result, filter]);

  const ready =
    Boolean(status?.telegram_configured && status?.openai_configured) &&
    (channels.length > 0 || Boolean(status?.has_default_channels));

  return (
    <div className="max-w-5xl mx-auto px-4 py-10 pb-24">
      <header className="mb-10">
        <p className="text-accent text-sm font-medium tracking-wide uppercase mb-2">
          Telegram → English digest
        </p>
        <h1 className="text-3xl sm:text-4xl font-bold text-white tracking-tight">
          Channel post analyzer
        </h1>
        <p className="mt-3 text-slate-400 max-w-2xl leading-relaxed">
          Pull recent messages from your Telegram channels, translate them to English, and see
          which posts are about you versus which could work as cross-posts elsewhere.
        </p>
      </header>

      {status && (
        <div className="flex flex-wrap gap-2 mb-8">
          <span
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium border ${
              status.telegram_configured
                ? "bg-mint/10 text-mint border-mint/25"
                : "bg-coral/10 text-coral border-coral/25"
            }`}
          >
            <span className="w-1.5 h-1.5 rounded-full bg-current opacity-80" />
            Telegram {status.telegram_configured ? "ready" : "not configured"}
          </span>
          <span
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium border ${
              status.openai_configured
                ? "bg-mint/10 text-mint border-mint/25"
                : "bg-coral/10 text-coral border-coral/25"
            }`}
          >
            <span className="w-1.5 h-1.5 rounded-full bg-current opacity-80" />
            OpenAI {status.openai_configured ? "ready" : "not configured"}
          </span>
          {status.hint && (
            <span className="text-xs text-slate-500 self-center ml-1">{status.hint}</span>
          )}
        </div>
      )}

      <section className="grid gap-6 lg:grid-cols-2 mb-10">
        <div className="rounded-2xl bg-surface-800/80 backdrop-blur-sm border border-white/5 p-6 shadow-card">
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Channels
          </label>
          <textarea
            className="w-full h-36 rounded-xl bg-surface-900 border border-white/10 px-4 py-3 text-sm text-slate-200 placeholder:text-slate-600 focus:outline-none focus:ring-2 focus:ring-accent/40 focus:border-accent/50 font-mono resize-y"
            placeholder={"@your_channel\ndurov\nhttps://t.me/telegram"}
            value={channelsInput}
            onChange={(e) => setChannelsInput(e.target.value)}
          />
          <p className="mt-2 text-xs text-slate-500">
            One per line or comma-separated. Leave empty to use{" "}
            <code className="text-slate-400">DEFAULT_CHANNELS</code> from{" "}
            <code className="text-slate-400">.env</code>.
          </p>
        </div>

        <div className="rounded-2xl bg-surface-800/80 backdrop-blur-sm border border-white/5 p-6 shadow-card flex flex-col">
          <label className="block text-sm font-medium text-slate-300 mb-2">
            About you (for “related to author”)
          </label>
          <textarea
            className="w-full flex-1 min-h-[8rem] rounded-xl bg-surface-900 border border-white/10 px-4 py-3 text-sm text-slate-200 placeholder:text-slate-600 focus:outline-none focus:ring-2 focus:ring-accent/40 focus:border-accent/50 resize-y"
            placeholder="e.g. Indie hacker building devtools; I post weekly shipping logs and hot takes on AI."
            value={authorContext}
            onChange={(e) => setAuthorContext(e.target.value)}
          />
          <div className="mt-4 flex flex-wrap items-center gap-4">
            <label className="flex items-center gap-2 text-sm text-slate-400">
              <span>Posts / channel</span>
              <input
                type="number"
                min={1}
                max={50}
                className="w-20 rounded-lg bg-surface-900 border border-white/10 px-2 py-1 text-slate-200 text-sm"
                value={postsPerChannel}
                onChange={(e) => setPostsPerChannel(Number(e.target.value) || 1)}
              />
            </label>
            <button
              type="button"
              onClick={run}
              disabled={!ready || loading}
              className="ml-auto px-5 py-2.5 rounded-xl bg-accent text-white text-sm font-semibold shadow-lg shadow-accent/25 hover:bg-accent/90 disabled:opacity-40 disabled:cursor-not-allowed transition"
            >
              {loading ? "Working…" : "Analyze posts"}
            </button>
          </div>
          {!ready && status && (
            <p className="mt-3 text-xs text-amber-200/90">
              {!status.telegram_configured || !status.openai_configured
                ? "Finish .env setup first."
                : !status.has_default_channels && channels.length === 0
                  ? "Add at least one channel or set DEFAULT_CHANNELS."
                  : ""}
            </p>
          )}
        </div>
      </section>

      {result?.error && (
        <div className="mb-6 rounded-xl border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-sm text-amber-100">
          {result.error}
        </div>
      )}

      {result && result.posts.length > 0 && (
        <>
          <div className="flex flex-wrap items-center gap-2 mb-6">
            {(["all", "author", "cross"] as const).map((f) => (
              <button
                key={f}
                type="button"
                onClick={() => setFilter(f)}
                className={`px-4 py-1.5 rounded-lg text-sm font-medium transition ${
                  filter === f
                    ? "bg-white/10 text-white ring-1 ring-white/20"
                    : "text-slate-500 hover:text-slate-300"
                }`}
              >
                {f === "all" && "All posts"}
                {f === "author" && "About you"}
                {f === "cross" && "Cross-post ideas"}
              </button>
            ))}
            <span className="text-xs text-slate-600 ml-2">
              {filteredPosts.length} shown
            </span>
          </div>

          <ul className="space-y-5">
            {filteredPosts.map((p) => (
              <li
                key={`${p.channel}-${p.message_id}`}
                className="rounded-2xl bg-surface-800/60 border border-white/5 p-6 shadow-card hover:border-white/10 transition"
              >
                <div className="flex flex-wrap items-start justify-between gap-3 mb-4">
                  <div>
                    <span className="font-mono text-accent text-sm">@{p.channel}</span>
                    <span className="text-slate-600 mx-2">·</span>
                    <span className="text-slate-500 text-sm">{formatDate(p.date_iso)}</span>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {p.related_to_author && (
                      <span className="text-xs px-2.5 py-1 rounded-md bg-coral/15 text-coral border border-coral/20">
                        About you
                      </span>
                    )}
                    {p.cross_post_candidate && (
                      <span className="text-xs px-2.5 py-1 rounded-md bg-mint/15 text-mint border border-mint/20">
                        Cross-post
                      </span>
                    )}
                  </div>
                </div>

                <div className="space-y-4">
                  <div>
                    <p className="text-xs uppercase tracking-wider text-slate-500 mb-1">
                      English
                    </p>
                    <p className="text-slate-100 leading-relaxed whitespace-pre-wrap">
                      {p.english_text}
                    </p>
                  </div>

                  <details className="group">
                    <summary className="cursor-pointer text-sm text-slate-500 hover:text-slate-400 list-none flex items-center gap-2">
                      <span className="w-4 h-4 rounded border border-white/20 flex items-center justify-center text-[10px] group-open:rotate-90 transition-transform">
                        ▸
                      </span>
                      Original text
                    </summary>
                    <p className="mt-2 pl-6 text-sm text-slate-500 whitespace-pre-wrap font-mono border-l-2 border-white/10">
                      {p.original_text}
                    </p>
                  </details>

                  <div className="grid sm:grid-cols-2 gap-4 pt-2 border-t border-white/5">
                    <div>
                      <p className="text-xs text-slate-500 mb-1">Author relevance</p>
                      <p className="text-sm text-slate-400">{p.author_relevance_explanation}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-500 mb-1">Cross-post note</p>
                      <p className="text-sm text-slate-400">{p.cross_post_explanation}</p>
                    </div>
                    <div className="sm:col-span-2">
                      <p className="text-xs text-slate-500 mb-1">Suggested audience</p>
                      <p className="text-sm text-slate-300">{p.suggested_target_audience}</p>
                    </div>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </>
      )}

      {result && result.posts.length === 0 && !result.error && (
        <p className="text-slate-500 text-center py-12">No text posts found for those channels.</p>
      )}
    </div>
  );
}
