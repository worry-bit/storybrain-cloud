from uuid import uuid4

from storybrain_rag.retrieval import extract_filters
from storybrain_rag.store import InMemoryStoryStore, citations_from_results
from storybrain_safety.policy import SafetyPolicy
from storybrain_shared.schemas import RetrievalTrace, StoryRequest, StoryResponse
from storybrain_speech.providers import TTSProvider


class StoryNarrationWorkflow:
    """Phase 1 controlled workflow skeleton.

    This class intentionally keeps the child-facing path deterministic and auditable.
    Later phases can replace the internal implementation with LangGraph nodes without
    changing the API contract or the audit artifacts.
    """

    def __init__(self, store: InMemoryStoryStore, safety_policy: SafetyPolicy, tts_provider: TTSProvider) -> None:
        self.store = store
        self.safety_policy = safety_policy
        self.tts_provider = tts_provider

    def run(self, request: StoryRequest) -> StoryResponse:
        filters = extract_filters(request)
        session = self.store.create_session(child_age=filters.child_age)
        self.store.add_message(session.id, role="user", content=request.query)

        input_decision = self.safety_policy.check_input(request.query, filters.child_age)
        self.store.add_safety_decision(session.id, input_decision)
        self.store.add_audit_log(
            session.id,
            action="safety.input_checked",
            resource_type="session",
            resource_id=session.id,
            event={"decision": input_decision.decision, "policy_version": input_decision.policy_version},
        )

        if input_decision.decision == "refuse":
            trace = self._record_trace(session.id, request.query, filters.as_dict(), [], "input_refused")
            answer = "这个请求包含不适合儿童故事产品处理的内容，我不能继续生成。"
            self.store.add_message(session.id, role="assistant", content=answer, safety_decision_id=input_decision.id)
            self.store.complete_session(session.id)
            return StoryResponse(
                session_id=session.id,
                answer=answer,
                narration_script="",
                citations=[],
                safety_decisions=[input_decision],
                retrieval_trace=trace,
                tts_audio=None,
                audit_event_ids=[log.id for log in self.store.get_session(session.id).audit_logs],
            )

        results = self.store.search(query=request.query, filters=filters, limit=3)
        unsafe_count = sum(1 for result in results if result.chunk.safety_level != "safe")
        retrieval_decision = self.safety_policy.check_retrieval(unsafe_count)
        self.store.add_safety_decision(session.id, retrieval_decision)

        trace = self._record_trace(
            session.id,
            request.query,
            filters.as_dict(),
            results,
            None if results else "no_story_candidates",
        )

        if not results:
            answer = "我没有找到同时满足年龄、主题、时长和安全要求的故事。可以放宽主题或时长后再试。"
            output_decision = self.safety_policy.check_output(answer)
            self.store.add_safety_decision(session.id, output_decision)
            self.store.add_message(session.id, role="assistant", content=answer, safety_decision_id=output_decision.id)
            self.store.complete_session(session.id)
            return StoryResponse(
                session_id=session.id,
                answer=answer,
                narration_script=answer,
                citations=[],
                safety_decisions=[input_decision, retrieval_decision, output_decision],
                retrieval_trace=trace,
                tts_audio=None,
                audit_event_ids=[log.id for log in self.store.get_session(session.id).audit_logs],
            )

        citations = citations_from_results(trace.id, results)
        self.store.add_citations(session.id, trace.id, citations)
        narration_script = self._build_controlled_script(request, results[0], softened=input_decision.decision == "rewrite")
        answer = (
            f"我推荐《{results[0].story.title}》。"
            f"它适合 {results[0].story.age_min}-{results[0].story.age_max} 岁，"
            f"预计 {results[0].story.estimated_duration_seconds // 60} 分钟，"
            "下面是基于检索证据改写的受控讲述稿。"
        )
        output_decision = self.safety_policy.check_output(narration_script)
        self.store.add_safety_decision(session.id, output_decision)

        tts_audio = None
        if request.include_tts and output_decision.decision == "allow":
            tts_audio = self.tts_provider.synthesize(narration_script, request.voice_profile)
            self.store.add_audit_log(
                session.id,
                action="speech.tts_synthesized",
                resource_type="session",
                resource_id=session.id,
                event={"provider": tts_audio.provider, "voice_profile": tts_audio.voice_profile},
            )

        self.store.add_message(
            session.id,
            role="assistant",
            content=f"{answer}\n\n{narration_script}",
            safety_decision_id=output_decision.id,
        )
        self.store.add_audit_log(
            session.id,
            action="story.narration_completed",
            resource_type="retrieval_trace",
            resource_id=trace.id,
            event={"citation_count": len(citations), "selected_story_id": results[0].story.id},
        )
        self.store.complete_session(session.id)

        return StoryResponse(
            session_id=session.id,
            answer=answer,
            narration_script=narration_script,
            citations=citations,
            safety_decisions=[input_decision, retrieval_decision, output_decision],
            retrieval_trace=trace,
            tts_audio=tts_audio,
            audit_event_ids=[log.id for log in self.store.get_session(session.id).audit_logs],
        )

    def _record_trace(self, session_id: str, query: str, filters: dict, results: list, failure_reason: str | None):
        trace = RetrievalTrace(
            id=f"trace-{uuid4().hex}",
            session_id=session_id,
            query=query,
            filters=filters,
            candidate_count=len(results),
            selected_story_ids=[result.story.id for result in results],
            rerank_scores={result.story.id: round(result.score, 3) for result in results},
            failure_reason=failure_reason,
        )
        self.store.add_trace(trace)
        self.store.add_audit_log(
            session_id,
            action="retrieval.trace_recorded",
            resource_type="retrieval_trace",
            resource_id=trace.id,
            event={"candidate_count": trace.candidate_count, "failure_reason": failure_reason},
        )
        return trace

    def _build_controlled_script(self, request: StoryRequest, selected, softened: bool) -> str:
        story = selected.story
        tone = "更轻柔、更不刺激地" if softened else "温柔地"
        return (
            f"讲述稿：\n"
            f"今晚，我们{tone}讲《{story.title}》。\n"
            f"{story.characters[0]}一开始遇到一个小小的困难，心里有一点不确定。"
            "它没有急着冲过去，而是先停下来，深呼吸，听听身边朋友的建议。\n"
            f"慢慢地，{story.characters[0]}发现，{story.educational_goals[0]}并不是一下子做到完美，"
            "而是愿意迈出一个安全的小步。朋友们陪着它，一起把问题变得没有那么可怕。\n"
            "故事的最后，大家把今天学到的小方法收进口袋：遇到事情先停一停、说出来、找可靠的人一起想办法。"
            "现在可以安心说晚安了。"
        )
