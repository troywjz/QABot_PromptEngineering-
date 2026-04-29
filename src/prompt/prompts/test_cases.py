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
        # ========== 数学 ==========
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
        # ========== 物理 ==========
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
        # ========== 化学 ==========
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
        # ========== 语文 ==========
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
        # ========== 英语 ==========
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
        # ========== 历史 ==========
        TestCase(
            question="秦始皇统一六国的顺序是什么？",
            expected_chapter="中国古代史/秦汉",
            expected_domain="history",
            expected_keywords=["韩赵魏楚燕齐", "公元前221", "嬴政"],
            difficulty="easy",
            tags=["秦朝", "统一"],
        ),
        TestCase(
            question="辛亥革命的历史意义是什么？",
            expected_chapter="中国近代史/革命",
            expected_domain="history",
            expected_keywords=["封建帝制", "民主共和", "1911"],
            difficulty="medium",
            tags=["近代史", "革命"],
        ),
        # ========== 地理 ==========
        TestCase(
            question="中国地势的三级阶梯分别是哪些？",
            expected_chapter="中国地理/地形",
            expected_domain="geography",
            expected_keywords=["青藏高原", "阶梯", "西高东低"],
            difficulty="easy",
            tags=["地形", "地势"],
        ),
        TestCase(
            question="洋流的分布规律是什么？",
            expected_chapter="自然地理/海洋",
            expected_domain="geography",
            expected_keywords=["中低纬度", "顺时针", "逆时针", "暖流", "寒流"],
            difficulty="medium",
            tags=["洋流", "海洋"],
        ),
        # ========== 会计 ==========
        TestCase(
            question="什么是权责发生制？",
            expected_chapter="会计学基础/会计原则",
            expected_domain="accounting",
            expected_keywords=["收入", "费用", "归属期间", "确认"],
            difficulty="easy",
            tags=["会计基础", "原则"],
        ),
        TestCase(
            question="如何编制现金流量表？",
            expected_chapter="财务会计/财务报表",
            expected_domain="accounting",
            expected_keywords=["经营活动", "投资活动", "筹资活动", "现金"],
            difficulty="medium",
            tags=["报表", "现金流量"],
        ),
        TestCase(
            question="增值税进项税额转出的会计处理怎么做？",
            expected_chapter="税务会计/增值税",
            expected_domain="accounting",
            expected_keywords=["进项税额", "转出", "借方", "贷方", "应交税费"],
            difficulty="hard",
            tags=["增值税", "分录"],
        ),
        TestCase(
            question="固定资产折旧的几种方法有哪些？各有什么特点？",
            expected_chapter="财务会计/固定资产",
            expected_domain="accounting",
            expected_keywords=["直线法", "加速折旧", "双倍余额递减", "年数总和法"],
            difficulty="medium",
            tags=["折旧", "固定资产"],
        ),
        # ========== 法律 ==========
        TestCase(
            question="合同成立的要件是什么？",
            expected_chapter="民法/合同法",
            expected_domain="law",
            expected_keywords=["要约", "承诺", "当事人", "意思表示"],
            difficulty="easy",
            tags=["合同法", "要件"],
        ),
        TestCase(
            question="什么是善意取得？",
            expected_chapter="民法/物权法",
            expected_domain="law",
            expected_keywords=["善意", "无权处分", "交付", "登记"],
            difficulty="medium",
            tags=["物权", "善意取得"],
        ),
        TestCase(
            question="刑事责任年龄是怎么规定的？",
            expected_chapter="刑法/刑事责任",
            expected_domain="law",
            expected_keywords=["12岁", "14岁", "16岁", "18岁", "刑事责任"],
            difficulty="easy",
            tags=["刑法", "年龄"],
        ),
        TestCase(
            question="《民法典》中关于隐私权和个人信息保护的规定有哪些？",
            expected_chapter="民法典/人格权",
            expected_domain="law",
            expected_keywords=["隐私", "个人信息", "处理", "同意"],
            difficulty="hard",
            tags=["民法典", "隐私"],
        ),
        # ========== 编程 ==========
        TestCase(
            question="Python 中列表和元组的区别是什么？",
            expected_chapter="Python基础/数据类型",
            expected_domain="programming",
            expected_keywords=["可变", "不可变", "list", "tuple", "append"],
            difficulty="easy",
            tags=["Python", "数据类型"],
        ),
        TestCase(
            question="什么是 RESTful API？",
            expected_chapter="Web开发/接口设计",
            expected_domain="programming",
            expected_keywords=["GET", "POST", "PUT", "DELETE", "资源", "HTTP"],
            difficulty="medium",
            tags=["API", "Web"],
        ),
        TestCase(
            question="解释快速排序的时间复杂度和基本原理",
            expected_chapter="数据结构/排序算法",
            expected_domain="programming",
            expected_keywords=["分治", "基准", "O(nlogn)", "递归"],
            difficulty="medium",
            tags=["算法", "排序"],
        ),
        TestCase(
            question="SQL 中 JOIN 有哪些类型？区别是什么？",
            expected_chapter="数据库/SQL",
            expected_domain="programming",
            expected_keywords=["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL JOIN"],
            difficulty="medium",
            tags=["数据库", "SQL"],
        ),
        # ========== 嵌入式 ==========
        TestCase(
            question="什么是中断优先级？",
            expected_chapter="嵌入式系统/中断",
            expected_domain="embedded",
            expected_keywords=["中断", "优先级", "嵌套", "抢占"],
            difficulty="easy",
            tags=["中断", "优先级"],
        ),
        TestCase(
            question="GPIO 的推挽输出和开漏输出有什么区别？",
            expected_chapter="单片机/IO接口",
            expected_domain="embedded",
            expected_keywords=["推挽", "开漏", "上拉", "输出驱动"],
            difficulty="medium",
            tags=["GPIO", "输出模式"],
        ),
        TestCase(
            question="RTOS 中任务调度的原理是什么？",
            expected_chapter="嵌入式操作系统/任务管理",
            expected_domain="embedded",
            expected_keywords=["任务", "调度", "优先级", "时间片", "上下文切换"],
            difficulty="hard",
            tags=["RTOS", "调度"],
        ),
        TestCase(
            question="I2C 通信协议的基本原理和时序是什么？",
            expected_chapter="嵌入式通信/总线协议",
            expected_domain="embedded",
            expected_keywords=["SDA", "SCL", "起始信号", "应答", "地址"],
            difficulty="medium",
            tags=["I2C", "通信"],
        ),
        # ========== 集成电路 ==========
        TestCase(
            question="什么是建立时间和保持时间？",
            expected_chapter="数字电路/时序分析",
            expected_domain="ic_design",
            expected_keywords=["建立时间", "保持时间", "时钟沿", "触发器"],
            difficulty="easy",
            tags=["时序", "约束"],
        ),
        TestCase(
            question="CMOS 反相器的工作原理是什么？",
            expected_chapter="模拟集成电路/基本单元",
            expected_domain="ic_design",
            expected_keywords=["NMOS", "PMOS", "互补", "导通", "截止"],
            difficulty="medium",
            tags=["CMOS", "反相器"],
        ),
        TestCase(
            question="FPGA 和 ASIC 的区别是什么？各适用什么场景？",
            expected_chapter="集成电路设计/设计方法",
            expected_domain="ic_design",
            expected_keywords=["可编程", "定制", "NRE", "量产", "原型"],
            difficulty="medium",
            tags=["FPGA", "ASIC"],
        ),
        TestCase(
            question="什么是亚稳态？如何在数字电路设计中避免？",
            expected_chapter="数字电路/同步设计",
            expected_domain="ic_design",
            expected_keywords=["亚稳态", "同步器", "两级触发器", "时钟域"],
            difficulty="hard",
            tags=["亚稳态", "CDC"],
        ),
        # ========== 跨学科综合 ==========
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
        # ========== 边界/压力测试 ==========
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
