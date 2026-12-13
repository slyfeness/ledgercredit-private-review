# 20 条输入核验

完整参考稿 SHA-256 为 3778b26c766bd1b07f7b2bd8b9a7eef96d7184952d51ccb5ad01016beed7d4db。只读取题面、需求（去预算列）、四列表及终局。原稿无效交卷保留原终局说明。有交卷时仅保留终止码，并以[冻结轨迹](https://github.com/slyfeness/ledgercredit-private-review/tree/f154fe7d2c0c878a2406047e6cf86b1bf13b7ba6/experiments/chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD)同名 md 的正式交卷字段替代摘要，保留内部换行。表中标出该字段起始行。原始轨迹逐文件核对来源 SHA256SUMS，停止码来自同提交 NEW20C_MANIFEST.json。16、20 题面空白字符差异按参考稿保留。

输入逐条核对需求编号、工具步、证据编号及终止码。系统消息按分隔行之间的 UTF-8 原文取用。无账本、判定、编辑提示、标准答案。旧六条逐字对照两轮 RAW 的 user 字段。

|编号|搜索|需求|证据|认知|交卷行|历史一致|输入 SHA-256|
|---|---:|---:|---:|---:|---|---|---|
|01|2|4|6|5|462|True|dc7405adb9b07d4232dde7d2e014c85dafdb2237559f1e425118ae5d68d706db|
|02|1|3|3|3|114|True|2cb9ec8f6650417b9db83e0d9d34ed3b0f43d8f5ce378611d2e3741ef3d29cc9|
|03|5|6|9|8|—|—|fbe6752ce82c6a65cd752ee3d0331fba43a22f3652acc88b18f6796e1c275bad|
|04|1|3|3|3|252|—|63b9e264432c88938a1ad2da7e176fcdbf7c409278603123657fa2abfdb7b85b|
|05|4|3|2|4|193|False|c73e4c848181fb25c87a3ccb25586bae9a5c32db255c054011be65c1a7bbb007|
|06|20|7|10|11|—|—|295fe10972b5e0e6c392d3636883a1d67c57c0d48e13b3e22c2022d5276e89c8|
|07|6|7|8|5|816|—|3938ff81f50ad6023efc5a0401985dda94de58f4d7f7e1789a9c0c547dbf9a00|
|08|18|5|10|12|—|—|ec2e52815b60734912f3ed7e7f701d39db8a1eca33125e6e01e29e24a79d417b|
|09|8|4|8|8|652|—|d958f2fa7a21db324a705463dedf2afbabbdb4f06194bc909929732394a4e7b0|
|10|16|8|8|11|2544|—|6255e4fb60edf541977128bcf2feef5d41188abe1b7a6186bd32eda90b6ff772|
|11|3|3|5|3|150|—|bfa330f6c1d070a33309e368a2212ece2b556c240050f930b7857516a22944a8|
|12|1|3|3|2|95|—|300a6e76a5dcbc6b685a9d1bdb99941a6db7fc1edeaebcd5d128ddaf8d9556df|
|13|19|6|6|8|—|False|ef1e75ae9abd26d5d3c7d6840599743309275c59943bf7f8a38bb1f08b6a53a1|
|14|4|3|3|4|904|—|572d685cb137a886a52398e0394aa2a60800303c1636ccb1cb56cb894c73f582|
|15|1|7|4|3|—|True|cf8b30ee917b445683e42384d56f173271ee1d1c2bd55a17973ed97ed158ad34|
|16|19|9|10|7|—|—|ebc3967df2e7a7302e5a7e5b0e6302dbe1036a9f89a4c732c227bd7b1d140938|
|17|3|3|5|4|356|—|5f40b573eb6aca2c19df8e17d9635d8ae89bcd3ec0b67c3dfb84300888cbf020|
|18|18|6|7|9|1280|True|ee67f158eb37b1ce9402d7d84536ab1af59b49572c659f5b92f321aaa985d1f2|
|19|18|7|14|13|1903|—|053589d479730df0a09ad9a9b1fb25a8cf238b52cda3e49e13fc8f3db30dd32d|
|20|6|8|5|5|652|—|a5a6abcb4620ac5e8f0360cb4c3ebe02dd70bd24fce6cd1004e5fc52d07a62c2|

## 与旧轮差异

~~~diff
--- new20c_05 prior
+++ new20c_05 current
@@ -20 +20 @@
-| S3 | 打开刚取得的关键文档，核实同城同年两个事件。 | open wiki25:8177115 offset 0 | 再次返回 E01 所在旧文档的开头片段，实际片段止于“adopted the Universal Declaration”；不能把先前完整片段中的所有文字都称作本次新返回。 | 认为打开结果确认宣言及 Zoé；准备搜索更多 Zoé 细节。（S4） |
+| S3 | 打开刚取得的关键文档，核实同城同年两个事件。 | open wiki25:8177115 offset 0 | 再次返回 E01 所在旧文档的开头片段，显示长度有限；不能把先前完整片段中的所有文字都称作本次新返回。 | 认为打开结果确认宣言及 Zoé；准备搜索更多 Zoé 细节。（S4） |
--- new20c_13 prior
+++ new20c_13 current
@@ -36 +36 @@
-| S16 | 围绕 Pierre、Montale Paris、2003及贵族关系核查。 | Pierre Montale Montale Paris founded 2003 aristocratic family | E06 Montale 页面记 Pierre 赴 Arabia 学习、使用香料材料；2003回国以新同名品牌展示首批创作。旧E02及 E04/E05 仅返回文档引用。 | 明确采用 Pierre-Louis Reppelin 真名；比较 Montale 2003→2017为14年、Mancera 2008→2017为9年，倾向后者为所问公司；仍缺贵族私人工作与三种初始产品，准备继续查背景。（S17） |
+| S16 | 围绕 Pierre、Montale Paris、2003及贵族关系核查。 | Pierre Montale Montale Paris founded 2003 aristocratic family | E06 Montale 页面记 Pierre 赴 Arabia 学习、使用香料材料；2003回国以新同名品牌展示首批创作。旧E02真名及 E04/E05 重现。 | 明确采用 Pierre-Louis Reppelin 真名；比较 Montale 2003→2017为14年、Mancera 2008→2017为9年，倾向后者为所问公司；仍缺贵族私人工作与三种初始产品，准备继续查背景。（S17） |
~~~
