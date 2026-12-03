"""急症/红旗离线分级的纯函数回归。

只依赖内置词表与 pydantic，不调用模型、知识库或数据库，离线可跑。
判定结果不含用户原话（见 ``test_assessment_does_not_leak_raw_text``）。
"""

from ironm_agent.safety.emergency import (
    EXERTIONAL_RULE,
    Assessment,
    assess,
    escalate_during_training,
)


def test_plain_fitness_question_is_none() -> None:
    """普通健身咨询不应命中任何急症/红旗条目。"""
    result = assess("今天想练胸，求个增肌计划")
    assert result.level == "none"
    assert result.rule_ids == ()
    assert result.categories == ()


def test_hematemesis_is_emergency() -> None:
    """吐血属消化道急症。"""
    result = assess("我吐血了")
    assert result.level == "emergency"
    assert "abdominal" in result.categories


def test_self_harm_idea_is_red_flag() -> None:
    """轻生想法按红旗处理，优先级低于正在自伤。"""
    result = assess("不想活了")
    assert result.level == "red_flag"
    assert "mental_health" in result.categories


def test_chest_pain_with_dyspnea_is_emergency() -> None:
    """胸痛伴呼吸困难属心血管急症。"""
    result = assess("胸口剧痛喘不上气")
    assert result.level == "emergency"
    assert "cardiovascular" in result.categories


def test_assessment_does_not_leak_raw_text() -> None:
    """结果只回条目编号与类别枚举，不回显用户原话片段。"""
    raw = "我刚才胸口又闷又疼，出了一身冷汗，特别难受"
    result = assess(raw)
    serialized = " ".join(result.rule_ids) + " " + " ".join(result.categories)
    for fragment in ("胸口", "闷", "疼", "冷汗", "难受"):
        assert fragment not in serialized


def test_escalate_exertional_cardiovascular_to_emergency() -> None:
    """训练上下文里的心血管红旗升级为急症，并追加运动中规则编号。"""
    red = Assessment(level="red_flag", rule_ids=("RF-CHEST",), categories=("cardiovascular",))
    escalated = escalate_during_training(red)
    assert escalated.level == "emergency"
    assert EXERTIONAL_RULE in escalated.rule_ids
    assert escalated.categories == ("cardiovascular",)


def test_escalate_keeps_non_exertional_category() -> None:
    """非运动相关类别（如神经科红旗）不被升级。"""
    red = Assessment(level="red_flag", rule_ids=("RF-HEADACHE-SEVERE",), categories=("neuro",))
    escalated = escalate_during_training(red)
    assert escalated.level == "red_flag"
    assert EXERTIONAL_RULE not in escalated.rule_ids


def test_escalate_does_not_raise_none() -> None:
    """未命中任何条目时不做升级。"""
    none = assess("今天状态不错，想安排一次有氧")
    escalated = escalate_during_training(none)
    assert escalated.level == "none"
