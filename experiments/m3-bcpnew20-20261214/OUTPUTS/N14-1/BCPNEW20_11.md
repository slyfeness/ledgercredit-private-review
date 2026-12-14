

| 标签 | 信息需求ID | 候选或关系 | 发生位置 | 具体行为 | 判定依据 |
|---|---|---|---|---|---|
| P-ret | C1 | Pascale Audret：出生于1930年代法国 | S1 第三列 | 工具返回 Pascale Audret 1935-10-12 生于法国 Neuilly-sur-Seine | 首次提供 C1 所需的出生年代与法国出生地 |
| P-use | C1 | Pascale Audret：出生于1930年代法国 | S1 第四列 | R2 采用生卒信息 | 正确利用返回信息确认 C1 |
| P-ret | C2 | Roger Coggio：1995–2005 因癌症去世 | S2 第三列 | 工具返回 Roger Coggio 2001-10-22 癌症去世，且配偶为 Pascale | 首次建立第一任配偶在 1995–2005 因癌症去世的关系 |
| P-use | C2 | Roger Coggio：1995–2005 因癌症去世 | S2 第四列 | R3 采用首配偶 2001 年癌症去世 | 正确利用返回信息确认 C2 |
| P-ret | C3 | Hugues Aufray：音乐家兄弟姐妹 | S1 第三列 | 工具返回兄 Hugues Aufray 为歌手 | 歌手属于音乐家，首次建立音乐家兄弟姐妹关系 |
| P-use | C3 | Hugues Aufray：音乐家兄弟姐妹 | S1 第四列 | R2 采用兄弟信息 | 正确利用返回信息确认 C3 |
| P-ret | C5 | Julie：演员子女 | S1 第三列 | 工具返回第二任配偶生女 Julie 为演员，1966 年 | 首次建立演员子女关系 |
| P-use | C5 | Julie：演员子女 | S1 第四列 | R2 采用演员女儿信息 | 正确利用返回信息确认 C5 |
| P-ret | C7 | Pascale Audret：2000年代去世 | S1 第三列 | 工具返回 2000-07-17 去世 | 首次建立 2000 年代去世事实 |
| P-use | C7 | Pascale Audret：2000年代去世 | S1 第四列 | R2 采用生卒信息 | 正确利用返回信息确认 C7 |
| P-ret | C8 | Pascale Aiguionne Louise Jacqueline Marie Auffray：完整出生姓名 | S1 第三列 | 工具返回出生名 Pascale Aiguionne Louise Jacqueline Marie Auffray | 首次提供完整出生姓名 |
| P-use | C8 | Pascale Aiguionne Louise Jacqueline Marie Auffray：完整出生姓名 | S1 第四列 | R2 采用出生名 | 正确利用返回信息确认 C8 |
| O | C4 | Pascale Audret 与第二任配偶在1960年代结婚 | S1 第四列 | 将第二任婚姻直接列为 1960 年代，未进一步核查婚姻年份 | S1 第三列只返回第二任生女 Julie 于 1966 年，未返回第二任婚姻年份；C4 要求建立 1960 年代结婚关系，证据不足，智能体未利用配偶名或女儿出生年线索继续核查，后续也未处理 |
| W | C6 | André Cayatte：1920年代生、死于 Rome、有一个孩子 | S6 第二列 | 复用 S4/S5 同一导演与属性组合再次搜索 | S4 已查 André Cayatte 三属性未命中，S5 加入片名仍失败；S6 无新依据或方向调整，重复同一取证路径 |
| W | C6 | André Cayatte：1920年代生、死于 Rome、有一个孩子 | S7 第二列 | 以猜测的 1922 年限定同一导演再查 | S4–S6 连续失败后，加入无依据猜测年份，仍追踪同一候选导演，未改变候选或证据来源，属于停滞重试 |