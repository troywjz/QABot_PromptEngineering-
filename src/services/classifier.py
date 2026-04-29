"""领域分类器"""
import re
from typing import Optional


class DomainClassifier:
    """问题领域分类器"""

    DOMAINS = {
        "math": {
            "keywords": ["数学", "方程", "函数", "几何", "代数", "计算", "求",
                        "证明", "定理", "公式", "算术", "微积分", "三角", "数列",
                        "概率", "统计", "向量", "矩阵", "导数", "积分", "极限"],
            "patterns": [r"\d+[+\-*/=]\d+", r"y=|f\(x\)=", r"∠|△|□"],
        },
        "physics": {
            "keywords": ["物理", "力", "运动", "速度", "加速度", "能量", "功",
                        "光", "电", "磁", "热", "声", "波", "质量", "密度",
                        "压强", "浮力", "欧姆", "牛顿", "爱因斯坦"],
            "patterns": [r"m/s", r"kg", r"N\(牛顿\)", r"J\(焦耳\)", r"W\(瓦\)"],
        },
        "chemistry": {
            "keywords": ["化学", "反应", "分子", "原子", "化合", "分解", "氧化",
                        "还原", "酸", "碱", "盐", "元素", "周期", "化学式",
                        "方程式", "摩尔", "浓度", "pH"],
            "patterns": [r"H2O", r"CO2", r"NaCl", r"→|↔", r"\d+ mol"],
        },
        "biology": {
            "keywords": ["生物", "细胞", "基因", "DNA", "RNA", "蛋白质", "进化",
                        "光合作用", "呼吸", "生态", "器官", "组织", "细菌",
                        "病毒", "遗传", "变异", "自然选择"],
            "patterns": [r"DNA", r"RNA", r"ATP"],
        },
        "chinese": {
            "keywords": ["语文", "诗词", "文章", "修辞", "语法", "作文", "阅读",
                        "古文", "文言文", "作者", "中心思想", "段落", "词义",
                        "成语", "标点", "病句", "仿写"],
            "patterns": [r"《.+》", r"\.{3,}"],
        },
        "english": {
            "keywords": ["英语", "单词", "词汇", "时态", "语法", "阅读", "作文",
                        "完形", "填空", "翻译", "口语", "听力", "阅读理解",
                        "english", "vocabulary", "grammar", "tense"],
            "patterns": [r"[a-zA-Z]{3,}", r"is|are|was|were|have|has"],
        },
        "history": {
            "keywords": ["历史", "朝代", "战争", "革命", "改革", "人物", "事件",
                        "年代", "公元", "公元前", "文明", "帝国", "王朝"],
            "patterns": [r"公元前\d+年", r"公元\d+年", r"朝"],
        },
        "geography": {
            "keywords": ["地理", "国家", "城市", "气候", "地形", "资源", "人口",
                        "经纬度", "河流", "山脉", "海洋", "大洲"],
            "patterns": [r"°N|S°", r"°E|W°", r"经纬度"],
        },
        "accounting": {
            "keywords": ["会计", "借贷", "分录", "资产负债", "利润", "损益", "审计",
                        "折旧", "增值税", "发票", "科目", "凭证", "账簿", "报表",
                        "应收", "应付", "现金流", "成本", "费用", "收入确认",
                        "权责发生制", "收付实现制", "财务", "出纳", "记账",
                        "票据", "核算", "转账", "本票", "汇票", "总账",
                        "固定资产", "流动资产", "应收账款", "应付账款", "损益表",
                        "财务报表", "资产负债表", "所有者权益", "注册资本"],
            "patterns": [r"借方.*贷方", r"应通过.*科目核算", r"第\d+季度", r"资产负债表"],
        },
        "law": {
            "keywords": ["法律", "法规", "合同", "侵权", "刑法", "民法", "诉讼",
                        "判决", "权利", "义务", "违法", "犯罪", "赔偿", "仲裁",
                        "知识产权", "专利", "商标", "著作权", "劳动法", "婚姻法",
                        "物权", "债权", "行政法", "宪法", "司法", "律师", "法院"],
            "patterns": [r"第\d+条", r"《.+法》", r"《.+条例》"],
        },
        "programming": {
            "keywords": ["编程", "代码", "算法", "数据结构", "API", "数据库",
                        "Python", "Java", "C++", "JavaScript", "前端", "后端",
                        "函数", "变量", "循环", "递归", "排序", "链表", "树",
                        "面向对象", "框架", "服务器", "Linux", "git", "npm",
                        "pip", "调试", "编译", "运行", "报错", "异常处理",
                        "SQL", "HTML", "CSS", "React", "Vue", "Django", "Flask"],
            "patterns": [r"def\s|class\s|function\s|import\s", r"git\s|npm\s|pip\s",
                        r"console\.log|System\.out|print\(", r"SELECT\s.+FROM\s"],
        },
        "embedded": {
            "keywords": ["嵌入式", "单片机", "STM32", "Arduino", "GPIO", "中断",
                        "寄存器", "RTOS", "驱动", "传感器", "串口", "SPI", "I2C",
                        "PWM", "ADC", "DAC", "定时器", "看门狗", "DMA", "固件",
                        "Keil", "JTAG", "调试器", "MCU", "ARM", "Cortex",
                        "51单片机", "Freescale", "NXP", "ESP32"],
            "patterns": [r"0x[0-9a-fA-F]+", r"volatile", r"#include\s*<.*\.h>"],
        },
        "ic_design": {
            "keywords": ["集成电路", "芯片", "晶圆", "EDA", "Verilog", "VHDL",
                        "FPGA", "ASIC", "时序", "布线", "流片", "封装", "测试",
                        "逻辑门", "触发器", "计数器", "状态机", "综合", "仿真",
                        "工艺节点", "nm", "制程", "PDK", "版图", "掩膜",
                        "TSMC", "台积电", "中芯国际", "华为海思", "数字电路",
                        "模拟电路", "CMOS", "NMOS", "PMOS", "反相器", "与非门"],
            "patterns": [r"module\s+\w+", r"always\s*@", r"assign\s+\w+\s*="],
        },
    }

    @classmethod
    def classify(cls, question: str) -> tuple[str, float]:
        """
        分类问题领域

        Returns:
            (领域, 置信度)
        """
        question_lower = question.lower()
        scores = {}

        for domain, rules in cls.DOMAINS.items():
            score = 0
            # 关键词匹配
            for kw in rules["keywords"]:
                if kw.lower() in question_lower:
                    score += 1
            # 正则匹配
            for pattern in rules["patterns"]:
                if re.search(pattern, question, re.IGNORECASE):
                    score += 2
            if score > 0:
                scores[domain] = score

        if not scores:
            return "general", 0.5

        # 归一化
        max_score = max(scores.values())
        if max_score == 0:
            return "general", 0.5

        # 返回最高分领域
        best_domain, best_score = max(scores.items(), key=lambda x: x[1])
        confidence = min(best_score / (max_score + 3), 1.0)  # 加上平滑项

        return best_domain, round(confidence, 2)

    @classmethod
    def get_domain_prompt(cls, domain: str) -> str:
        """获取特定领域的补充 Prompt"""
        domain_hints = {
            "math": "你正在回答一个数学问题，请确保计算准确，公式正确。",
            "physics": "你正在回答一个物理问题，请确保概念准确，公式使用正确。",
            "chemistry": "你正在回答一个化学问题，请确保反应方程式正确。",
            "biology": "你正在回答一个生物问题，请确保知识准确。",
            "chinese": "你正在回答一个语文问题，请注意语法和表达的准确性。",
            "english": "You are answering an English question. Please ensure grammar accuracy.",
            "history": "你正在回答一个历史问题，请确保年代和事实准确。",
            "geography": "你正在回答一个地理问题，请确保地理知识准确。",
            "accounting": "你正在回答一个会计问题，请确保借贷平衡、科目准确，遵循会计准则。",
            "law": "你正在回答一个法律问题，请确保法条引用准确，概念表述严谨。",
            "programming": "你正在回答一个编程问题，请确保代码可运行、语法正确、逻辑清晰。",
            "embedded": "你正在回答一个嵌入式开发问题，请确保硬件知识和寄存器配置准确。",
            "ic_design": "你正在回答一个集成电路设计问题，请确保术语和时序分析准确。",
        }
        return domain_hints.get(domain, "")
