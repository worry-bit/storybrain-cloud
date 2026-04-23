import math
import re

KEYWORD_DIMENSIONS: list[tuple[str, tuple[str, ...]]] = [
    ("courage", ("勇气", "勇敢", "害怕", "尝试", "courage")),
    ("sharing", ("分享", "轮流", "一起", "sharing")),
    ("dinosaur", ("恐龙", "霸王龙", "三角龙", "dinosaur")),
    ("bedtime", ("睡前", "晚安", "安静", "梦", "bedtime")),
    ("friendship", ("朋友", "友谊", "伙伴", "friend")),
    ("nature", ("森林", "星星", "海", "自然", "nature")),
    ("emotion", ("情绪", "难过", "开心", "生气", "emotion")),
    ("curiosity", ("为什么", "发现", "探索", "好奇", "curiosity")),
]


def tokenize(text: str) -> set[str]:
    normalized = text.lower()
    words = set(re.findall(r"[\w]+", normalized))
    for _, keywords in KEYWORD_DIMENSIONS:
        for keyword in keywords:
            if keyword in text:
                words.add(keyword.lower())
    return words


def embed_text(text: str) -> list[float]:
    vector: list[float] = []
    for _, keywords in KEYWORD_DIMENSIONS:
        score = 0.0
        for keyword in keywords:
            if keyword.lower() in text.lower() or keyword in text:
                score += 1.0
        vector.append(score)
    return vector


def cosine_similarity(left: list[float], right: list[float]) -> float:
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)
