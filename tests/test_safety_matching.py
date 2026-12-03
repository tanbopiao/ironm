"""词表匹配的归一化与分句纯函数回归。"""

from ironm_agent.safety.matching import clauses, unify


def test_unify_fullwidth_ascii_to_halfwidth_lowercase() -> None:
    """全角字母转半角并小写，全角标点转常用写法。"""
    assert unify("ＡＢＣ，") == "abc,"
    assert unify("　") == " "  # 全角空格转半角空格


def test_unify_keeps_chinese() -> None:
    """中文汉字不在归一化转换范围内，原样保留。"""
    assert unify("胸痛") == "胸痛"


def test_clauses_splits_on_punctuation_and_drops_blanks() -> None:
    """按分句符号切开，去掉空白，丢弃空分句。"""
    assert clauses("胸痛，胸闷。头晕！") == ["胸痛", "胸闷", "头晕"]
    assert clauses("   ，。！ ") == []
