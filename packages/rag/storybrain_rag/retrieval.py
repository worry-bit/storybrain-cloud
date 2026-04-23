import re
from dataclasses import dataclass, field

from storybrain_shared.schemas import StoryRequest

from .embeddings import cosine_similarity, embed_text, tokenize
from .mock_corpus import Story, StoryChunk


THEME_KEYWORDS = {
    "courage": ("勇气", "勇敢", "害怕", "挑战", "courage"),
    "sharing": ("分享", "轮流", "share", "sharing"),
    "dinosaur": ("恐龙", "霸王龙", "三角龙", "dinosaur"),
    "bedtime": ("睡前", "晚安", "睡觉", "bedtime"),
    "friendship": ("好朋友", "友谊", "伙伴", "friendship"),
    "nature": ("森林", "自然", "星星", "海边", "nature"),
    "emotion": ("情绪", "生气", "难过", "开心", "emotion"),
    "curiosity": ("为什么", "好奇", "探索", "发现", "curiosity"),
}


@dataclass(frozen=True)
class RetrievalFilters:
    child_age: int | None
    duration_max_minutes: int | None
    themes: list[str] = field(default_factory=list)
    mood_constraints: list[str] = field(default_factory=list)
    educational_goals: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "child_age": self.child_age,
            "duration_max_minutes": self.duration_max_minutes,
            "themes": self.themes,
            "mood_constraints": self.mood_constraints,
            "educational_goals": self.educational_goals,
        }


@dataclass(frozen=True)
class SearchResult:
    story: Story
    chunk: StoryChunk
    score: float
    reasons: list[str]


def extract_filters(request: StoryRequest) -> RetrievalFilters:
    query = request.query
    age = request.child_age
    age_match = re.search(r"(\d{1,2})\s*岁", query)
    if age is None and age_match:
        age = int(age_match.group(1))

    duration = request.duration_max_minutes
    duration_match = re.search(r"(\d{1,2})\s*分钟", query)
    if duration is None and duration_match:
        duration = int(duration_match.group(1))

    themes = {theme.lower() for theme in request.themes}
    for theme, keywords in THEME_KEYWORDS.items():
        if any(keyword in query for keyword in keywords):
            themes.add(theme)

    mood_constraints = {mood.lower() for mood in request.mood_constraints}
    if "不要太刺激" in query or "不刺激" in query or "睡前" in query:
        mood_constraints.add("gentle")
        mood_constraints.add("low-stimulus")

    educational_goals = [goal.lower() for goal in request.educational_goals]

    return RetrievalFilters(
        child_age=age,
        duration_max_minutes=duration,
        themes=sorted(themes),
        mood_constraints=sorted(mood_constraints),
        educational_goals=educational_goals,
    )


def score_story(query: str, filters: RetrievalFilters, story: Story, chunk: StoryChunk) -> SearchResult | None:
    if filters.child_age is not None and not (story.age_min <= filters.child_age <= story.age_max):
        return None
    if filters.duration_max_minutes is not None:
        if story.estimated_duration_seconds > filters.duration_max_minutes * 60:
            return None

    reasons: list[str] = []
    score = 0.0

    if filters.themes:
        matched_themes = sorted(set(filters.themes).intersection(story.themes))
        if not matched_themes:
            return None
        score += 0.35 + 0.1 * len(matched_themes)
        reasons.append(f"theme:{','.join(matched_themes)}")

    if filters.mood_constraints:
        matched_mood = sorted(set(filters.mood_constraints).intersection(story.mood + story.style_tags))
        if matched_mood:
            score += 0.15
            reasons.append(f"mood:{','.join(matched_mood)}")

    if filters.educational_goals:
        goal_text = " ".join(story.educational_goals).lower()
        if any(goal in goal_text for goal in filters.educational_goals):
            score += 0.1
            reasons.append("educational_goal")

    query_tokens = tokenize(query)
    content_tokens = tokenize(chunk.content + " " + story.title + " " + story.summary)
    overlap = len(query_tokens.intersection(content_tokens))
    if overlap:
        score += min(0.25, overlap * 0.04)
        reasons.append(f"keyword_overlap:{overlap}")

    vector_score = cosine_similarity(embed_text(query), chunk.embedding)
    score += vector_score * 0.25
    if vector_score > 0:
        reasons.append(f"vector:{vector_score:.2f}")

    if filters.child_age is not None:
        score += 0.1
        reasons.append("age_fit")

    normalized_score = max(0.0, min(score, 1.0))
    if normalized_score == 0:
        return None

    return SearchResult(story=story, chunk=chunk, score=normalized_score, reasons=reasons)
