const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function getRiskEvents() {
  try {
    const response = await fetch(`${apiBaseUrl}/v1/admin/risk-events`, { cache: "no-store" });
    if (!response.ok) {
      return [];
    }
    return response.json();
  } catch {
    return [];
  }
}

export default async function AdminPage() {
  const riskEvents = await getRiskEvents();

  return (
    <main className="shell">
      <section className="card">
        <div className="eyebrow">Operator Console</div>
        <h1>Risk & Audit Review</h1>
        <p>
          Phase 1 的后台先聚焦风险事件入口。后续会扩展 session trace、retrieval trace、prompt template 和 eval 面板。
        </p>
      </section>

      <section className="card result">
        <h2>Risk Events</h2>
        {riskEvents.length === 0 ? (
          <p>当前没有风险事件。你可以先在首页提交一个明显不安全的请求来验证 safety audit。</p>
        ) : (
          riskEvents.map((event: any) => (
            <div className="citation" key={`${event.session_id}-${event.safety_decision.id}`}>
              <strong>{event.session_id}</strong>
              <p>{event.message}</p>
            </div>
          ))
        )}
      </section>
    </main>
  );
}
