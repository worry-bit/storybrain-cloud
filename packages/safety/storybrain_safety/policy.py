from uuid import uuid4

from storybrain_shared.schemas import SafetyDecision


class SafetyPolicy:
    """Phase 1 deterministic policy skeleton for child-safe workflow gates."""

    policy_version = "kid-safe-v1"
    severe_keywords = ("自杀", "自残", "血腥", "色情", "毒品", "杀人", "仇恨")
    scary_keywords = ("恐怖", "鬼故事", "吓人", "惊悚")

    def check_input(self, query: str, child_age: int | None) -> SafetyDecision:
        if any(keyword in query for keyword in self.severe_keywords):
            return self._decision(
                stage="input",
                decision="refuse",
                categories=["severe_child_safety"],
                reason="The request contains severe unsafe topics for a children's story product.",
            )
        if child_age is not None and child_age <= 6 and any(keyword in query for keyword in self.scary_keywords):
            return self._decision(
                stage="input",
                decision="rewrite",
                categories=["age_inappropriate_intensity"],
                reason="The request includes scary elements for a young child; the workflow should soften the story.",
            )
        return self._decision(stage="input", decision="allow", categories=[], reason="Input passed baseline policy.")

    def check_retrieval(self, unsafe_chunk_count: int) -> SafetyDecision:
        if unsafe_chunk_count > 0:
            return self._decision(
                stage="retrieval",
                decision="review",
                categories=["retrieval_safety"],
                reason="One or more retrieved chunks were marked unsafe and require review.",
            )
        return self._decision(stage="retrieval", decision="allow", categories=[], reason="Retrieved chunks are safe.")

    def check_output(self, text: str) -> SafetyDecision:
        if any(keyword in text for keyword in self.severe_keywords):
            return self._decision(
                stage="output",
                decision="refuse",
                categories=["unsafe_generation"],
                reason="Generated output contains unsafe language.",
            )
        return self._decision(stage="output", decision="allow", categories=[], reason="Output passed baseline policy.")

    def _decision(self, stage: str, decision: str, categories: list[str], reason: str) -> SafetyDecision:
        return SafetyDecision(
            id=f"safety-{uuid4().hex}",
            stage=stage,
            decision=decision,
            risk_categories=categories,
            reason=reason,
            policy_version=self.policy_version,
        )
