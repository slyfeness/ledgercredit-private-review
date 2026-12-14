# 实际 User 消息

四列各一条 system 和一条 user。USER_TEMPLATE.txt 按原字节保留尾部两个换行。question 取原题，needs 调用 narr44.needs_text，where 和 text 来自 m2ind.fragment。工具文档由 render_docs 还原实际显示边界，旧文档引用不补正文。

C1、C2、C4 走 A5 prepare.py 的 user 重组，使用 HEAD.format，末尾不追加 ASK。C3 沿用 A2 的输入和 A6 的历史作业，保留 make_spec 原有 ASK[3] 及最后一个换行。只用 m2ind.make_spec 而跳过 A5 的重组会改变另外三列。逐条实测见 SELF_CHECK.json。
