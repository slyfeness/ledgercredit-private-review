# 27B 结局裁判

本目录是 InfoSeek 裁判复测之后批准的结局判定版本，供各方法的训练奖励和评测共用。候选程序原文来自 IS-FILTER-01，校验值见 SHA256SUMS。

按方法自身的输出格式确定末次助手正文。使用 <answer> 标签的方法对该正文调用 answer_extract.py 的 candidate_answer。按修正后的答案应用既有的并列候选规则。模型使用 Qwen3.8-27B，关思考、温度 0，单次判定。请求的用户正文是包含 question、reference 和 answer 的 JSON。解析 yes/no。EM 单独记录。各方法的奖励位置、非结局奖励与优势函数保持原实现。

4B GRPO 的接入及实跑产物见同级目录 GRPO-IS4B-PRE。
