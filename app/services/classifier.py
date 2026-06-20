from __future__ import annotations


KEYWORDS = {
    "制度类": ["制度", "规范", "流程", "审批", "请假", "报销", "考勤", "政策"],
    "产品类": ["产品", "功能", "方案", "定价", "参数", "型号", "特点"],
    "操作类": ["如何", "怎么", "步骤", "配置", "使用", "安装", "处理"],
}


def classify_question(question: str) -> str:
    lowered = question.lower()
    for category, keywords in KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return category
    return "通用类"


def classify_document(text: str, filename: str) -> str:
    seed = f"{filename}\n{text[:800]}".lower()
    for category, keywords in KEYWORDS.items():
        if any(keyword in seed for keyword in keywords):
            return category
    return "通用类"
