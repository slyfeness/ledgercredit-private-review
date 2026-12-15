# 抽样记录

仅从固定的 664 道训练题中取样。候选和抽样顺序见 [SELECTION.json](SELECTION.json)，所选英文原文见 [QUESTIONS.json](QUESTIONS.json)。

- 切分索引 /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/chain-v11-20261124-89561ca1/split.json，SHA-256 为 f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67，只提取 train 数组。
- 题库 /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/probe_m1m2/m1m2_impl/m2-v61-full-prep-192982/questions.json，SHA-256 为 14004a35c3914a1165a0ba4545c661ada3b5ca394ae7727a631ef97650d61fa4。准备回执的 heldout_decoded 为 0，核对 664 个 ID 完全相同后只提取英文 question。
- 核对 15 份输入目录，覆盖 NEEDS 历史拆分和人工验收使用的 NEW20C。用已有的历史索引进一步排除 M2 设计、人工核查、早期留出集、FRESH10、NEW10/B、NEW20/B/C、BCPNEW20 等历史题。只核对可追溯的使用记录，不推断未登记的人工使用。
- 取排除集合的并集去掉 208 题。按 NFKC、大小写折叠和空白规范化去重（只用于匹配），另排除 0 题，剩 456 题。
- 以数字 ID 升序排列，用 Python 3.11.16 的 random.Random(42).sample 无放回抽取 20 题。按抽中顺序编号，没有按模型表现筛选。与每个排除集合的交集均为 0。
- 抽样、题面和盲审映射均在请求前冻结。每题单独用系统随机源打乱四份结果，映射独立存档，与抽题种子分离。

| 编号 | query_id | 英文原题 SHA-256 |
|---|---:|---|
| BCP_01 | 961 | e06910d062d466571b672e52e1acb25e5aa5e0ff6e5664feef1fcf3e7bffaa13 |
| BCP_02 | 175 | db0c65c876bca219e914ef0ca57877e7628a1725cff7d26af01d7bc77f02b122 |
| BCP_03 | 50 | 4c43c83d885dbf98a2668dfcb12757e0d9f639cd73bd2de62dfbad6a6fc32722 |
| BCP_04 | 1091 | 462b8a5cd785fbd76300964594e72f94f27c5500096c18da606445f2c5bfd83c |
| BCP_05 | 472 | bb43333c78c8721739b239906daa313eb99dccc0cc9bcd7a184774c9e0cf7af6 |
| BCP_06 | 420 | 80ffd718cba51f1a417e16e9f4826d0c4078be3e23cf4cb533ddfdba6f3802b4 |
| BCP_07 | 383 | 61ad3b8c49590b28f6bba6e0adc882c9554e67dffb2ada1bc47a1fd95a3904bc |
| BCP_08 | 206 | 5aa61f992db7648a7aaebf2ef480c3205830c38af1ed0857a92b6afef8657f3c |
| BCP_09 | 1082 | ceb971eba682941e9d130f4c80c8dd50fdbc41223a64529c5ab57201bc8a1ece |
| BCP_10 | 156 | 11e3221df573859fa6d713db8e4a87d56c2ec5d2a3cb5c0b370f8db96b17c43d |
| BCP_11 | 1008 | ea20fb055b95d2de2696ecc9a91aa46a9acba6232ffb59af21fc17270471fc79 |
| BCP_12 | 820 | 544c9dc0db1fe4d050fcb5c167a91717415bf52b5f6515ce6d9f1e36fbf79a33 |
| BCP_13 | 128 | 74b1f8e43bbd52ec025b0ee275cb33d85bc087e5ff0a0282c4fc96a640137bd5 |
| BCP_14 | 895 | 2fb170c3b3d82b8dbcf7b99feb65f3b45085479d7bd78fa1f6baa70c07765b97 |
| BCP_15 | 685 | 5ecff01c7748b1ea3dde37eb86d9c93a10c819035a083d4d5c3183e1bfc1c916 |
| BCP_16 | 59 | 67b9f499b4975e7bc12c1737720e895382e9a144f42f36a7c3f6ddc7af5b23f5 |
| BCP_17 | 56 | 2dad42e69e1bcdbe4a02f91e60ddaaff134c9f642e4470efae34ace88cff2642 |
| BCP_18 | 134 | 3046cf216969e5daaa5ce40abae78e67096c0f9687d80ff8f4b536a0f06bc4b0 |
| BCP_19 | 371 | 424327a5cc6491149aa330868f05de7663828f05a19abab98d286b631d80caf4 |
| BCP_20 | 396 | 7b259981b982848a29a32b557816ee35009fba4ebbb8b01eb9690b4a1a7bc253 |
