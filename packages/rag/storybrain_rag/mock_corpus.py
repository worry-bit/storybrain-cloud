from dataclasses import dataclass
from itertools import cycle

from .embeddings import embed_text


@dataclass(frozen=True)
class Story:
    id: str
    title: str
    language: str
    source_type: str
    license: str
    age_min: int
    age_max: int
    estimated_duration_seconds: int
    themes: list[str]
    characters: list[str]
    mood: list[str]
    educational_goals: list[str]
    sensitive_topics: list[str]
    style_tags: list[str]
    summary: str


@dataclass(frozen=True)
class StoryChunk:
    id: str
    story_id: str
    chunk_index: int
    content: str
    embedding: list[float]
    token_count: int
    safety_level: str


@dataclass(frozen=True)
class StoryDocument:
    story: Story
    chunks: list[StoryChunk]


THEME_SETS = [
    ("courage", "勇气", "小熊第一次走过月光桥", ["小熊", "萤火虫"], ["brave", "gentle"]),
    ("sharing", "分享", "小兔把胡萝卜分给朋友", ["小兔", "松鼠"], ["warm", "social"]),
    ("dinosaur", "恐龙", "小恐龙学会轻轻说话", ["小恐龙", "云朵"], ["playful", "low-stimulus"]),
    ("bedtime", "睡前", "星星邮差送来晚安信", ["星星邮差", "小猫"], ["calm", "bedtime"]),
    ("friendship", "友谊", "两只小鸟修好彩虹巢", ["小鸟", "刺猬"], ["warm", "repair"]),
    ("nature", "自然", "森林里的慢慢散步课", ["鹿老师", "小狐狸"], ["calm", "nature"]),
    ("emotion", "情绪", "生气云变成小雨滴", ["小云", "太阳"], ["emotion", "gentle"]),
    ("curiosity", "好奇", "为什么月亮会跟着我", ["小狗", "月亮"], ["curious", "gentle"]),
]


def generate_mock_stories(count: int = 1000) -> list[StoryDocument]:
    """Generate deterministic open-source-safe mock stories for local demos."""

    documents: list[StoryDocument] = []
    ages = cycle([(3, 5), (4, 6), (5, 7), (6, 8), (3, 6)])
    durations = cycle([180, 240, 300, 360, 420])

    for index in range(count):
        canonical_theme, zh_theme, base_title, characters, style_tags = THEME_SETS[index % len(THEME_SETS)]
        age_min, age_max = next(ages)
        duration = next(durations)
        story_id = f"mock-story-{index + 1:04d}"
        title = f"{base_title} {index + 1:04d}"
        educational_goal = {
            "courage": "build confidence",
            "sharing": "practice sharing",
            "dinosaur": "gentle self-control",
            "bedtime": "calm down before sleep",
            "friendship": "repair friendship",
            "nature": "notice nature",
            "emotion": "name emotions",
            "curiosity": "ask safe questions",
        }[canonical_theme]
        summary = (
            f"这是一个关于{zh_theme}的温和儿童故事。"
            f"{characters[0]}遇到一个小困难，但在朋友帮助下学会了{educational_goal}。"
            "故事节奏平缓，适合家庭共读和云侧受控朗读。"
        )
        story = Story(
            id=story_id,
            title=title,
            language="zh-CN",
            source_type="mock",
            license="CC0 mock dataset",
            age_min=age_min,
            age_max=age_max,
            estimated_duration_seconds=duration,
            themes=[canonical_theme],
            characters=characters,
            mood=["gentle", "safe", *style_tags],
            educational_goals=[educational_goal],
            sensitive_topics=[],
            style_tags=style_tags,
            summary=summary,
        )
        chunk_text = (
            f"{title}：{summary}"
            f" 开头，{characters[0]}有一点紧张；中间，大家一起想办法；"
            "结尾，孩子能感到安心，并记住一个可以在生活中练习的小道理。"
        )
        chunk = StoryChunk(
            id=f"{story_id}-chunk-001",
            story_id=story_id,
            chunk_index=0,
            content=chunk_text,
            embedding=embed_text(chunk_text),
            token_count=len(chunk_text),
            safety_level="safe",
        )
        documents.append(StoryDocument(story=story, chunks=[chunk]))

    return documents
