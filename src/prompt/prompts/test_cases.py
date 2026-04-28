"""测试用例集"""
from typing import Optional


class TestCase:
    """单个测试用例"""

    def __init__(
        self,
        question: str,
        expected_chapter: Optional[str] = None,
        expected_domain: Optional[str] = None,
        expected_keywords: Optional[list[str]] = None,
        difficulty: str = "easy",
        tags: Optional[list[str]] = None,
    ):
        self.question = question
        self.expected_chapter = expected_chapter
        self.expected_domain = expected_domain
        self.expected_keywords = expected_keywords or []
        self.difficulty = difficulty  # easy, medium, hard
        self.tags = tags or []


class TestCaseSet:
    """测试用例集"""

    CASES = [
        # 数学
        TestCase(
            question="什么是勾股定理？",
            expected_chapter="初中数学/几何",
            expected_domain="math",
            expected_keywords=["直角三角形", "边长", "平方"],
            difficulty="easy",
            tags=["几何", "定理"],
        ),
        TestCase(
            question="如何求二次函数 y=ax²+bx+c 的顶点坐标？",
            expected_chapter="高中数学/函数",
            expected_domain="math",
            expected_keywords=["顶点", "公式", "-b/2a"],
            difficulty="medium",
            tags=["二次函数", "顶点"],
        ),
        TestCase(
            question="解方程 x² - 5x + 6 = 0",
            expected_chapter="初中数学/代数",
            expected_domain="math",
            expected_keywords=["因式分解", "x=2", "x=3"],
            difficulty="easy",
            tags=["方程", "求解"],
        ),
        # 物理
        TestCase(
            question="牛顿第一定律的内容是什么？",
            expected_chapter="高中物理/力学",
            expected_domain="physics",
            expected_keywords=["惯性", "静止", "匀速直线运动"],
            difficulty="easy",
            tags=["牛顿定律", "惯性"],
        ),
        TestCase(
            question="动能定理的公式是什么？",
            expected_chapter="高中物理/功和能",
            expected_domain="physics",
            expected_keywords=["W=Ek2-Ek1", "合外力做功"],
            difficulty="medium",
            tags=["动能定理", "功"],
        ),
        TestCase(
            question="光的折射定律是什么？",
            expected_chapter="高中物理/光学",
            expected_domain="physics",
            expected_keywords=["n1 sinθ1=n2 sinθ2", "折射率"],
            difficulty="medium",
            tags=["光学", "折射"],
        ),
        # 化学
        TestCase(
            question="什么是化合价？",
            expected_chapter="初中化学/基础",
            expected_domain="chemistry",
            expected_keywords=["原子", "电子", "正负"],
            difficulty="easy",
            tags=["化合价", "基础"],
        ),
        TestCase(
            question="如何配平化学反应方程式？",
            expected_chapter="初中化学/化学方程式",
            expected_domain="chemistry",
            expected_keywords=["最小公倍数", "得失电子"],
            difficulty="medium",
            tags=["配平", "化学方程式"],
        ),
        # 语文
        TestCase(
            question="《静夜思》的作者是谁？",
            expected_chapter="小学语文/古诗词",
            expected_domain="chinese",
            expected_keywords=["李白", "唐诗"],
            difficulty="easy",
            tags=["古诗词", "记忆"],
        ),
        TestCase(
            question="比喻和拟人的区别是什么？",
            expected_chapter="初中语文/修辞",
            expected_domain="chinese",
            expected_keywords=["比喻", "拟人", "修辞手法"],
            difficulty="medium",
            tags=["修辞", "语法"],
        ),
        # 英语
        TestCase(
            question="现在完成时的构成是什么？",
            expected_chapter="初中英语/时态",
            expected_domain="english",
            expected_keywords=["have/has", "过去分词"],
            difficulty="easy",
            tags=["时态", "语法"],
        ),
        TestCase(
            question="如何区分 condition/contamination/contempt 这三个形似词？",
            expected_chapter="高中英语/词汇",
            expected_domain="english",
            expected_keywords=["词根", "词缀", "词义"],
            difficulty="hard",
            tags=["词汇辨析"],
        ),
        # 多学科综合
        TestCase(
            question="用数学方法证明黄金分割比例",
            expected_chapter="高中数学/数列",
            expected_domain="math",
            expected_keywords=["斐波那契", "0.618", "极限"],
            difficulty="hard",
            tags=["黄金分割", "证明"],
        ),
        TestCase(
            question="化学反应中的能量变化与物理学中能量守恒定律的关系？",
            expected_chapter="高中化学+物理",
            expected_domain="chemistry",
            expected_keywords=["能量守恒", "反应热", "吸热", "放热"],
            difficulty="hard",
            tags=["跨学科", "能量"],
        ),
        # 边界/压力测试
        TestCase(
            question="？",
            expected_chapter=None,
            expected_domain=None,
            difficulty="hard",
            tags=["边界测试", "空输入"],
        ),
        TestCase(
            question="请问一下，就是那个什么来着，关于那个什么定律的，就是那个物理里面的",
            expected_chapter="物理",
            expected_domain="physics",
            difficulty="hard",
            tags=["模糊提问", "理解能力"],
        ),
    ]

    @classmethod
    def get_all(cls) -> list[TestCase]:
        return cls.CASES

    @classmethod
    def get_by_domain(cls, domain: str) -> list[TestCase]:
        return [c for c in cls.CASES if c.expected_domain == domain]

    @classmethod
    def get_by_difficulty(cls, difficulty: str) -> list[TestCase]:
        return [c for c in cls.CASES if c.difficulty == difficulty]

    @classmethod
    def get_random(cls, n: int = 5) -> list[TestCase]:
        import random
        return random.sample(cls.CASES, min(n, len(cls.CASES)))
