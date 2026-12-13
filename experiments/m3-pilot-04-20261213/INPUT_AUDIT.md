# 九条输入核对

[Pilot-03](https://github.com/slyfeness/ledgercredit-private-review/tree/2da25571930335e171ee732a737eed73c4a7d822/experiments/m3-pilot-03-20261213/) 的 SHA256SUMS Git 对象已核对。逐条比对原始请求、输入文件、冻结摘要和参考稿四列表。参考稿 SHA-256 为 3778b26c766bd1b07f7b2bd8b9a7eef96d7184952d51ccb5ad01016beed7d4db。
[原始日志存档](https://github.com/slyfeness/ledgercredit-private-review/tree/f154fe7d2c0c878a2406047e6cf86b1bf13b7ba6/experiments/chain-local-e2e-v135-r451-20261130/) 取 NEW20C_INPUTS_V12_NOGOLD 逐步记录和 NEW20C_MANIFEST.json。按归档核对调用、返回后有无生成、正式提交及停止类型。原始采集目录已不在旧路径，使用其冻结日志导出和终止记录，未使用判定或参考标签。行列索引见 LOCATIONS.json。

A、B 共享同一套 user 字节。A 只沿用旧版阅读段，旧完整提示词、接口与此次不同，两组均重新运行。

|轨迹|搜索|终止|末条第四列|输入 SHA-256|
|---|---:|---|---|---|
|new20c_01|2|MODEL_SUBMIT_STOP|Final|dc7405adb9b07d4232dde7d2e014c85dafdb2237559f1e425118ae5d68d706db|
|new20c_02|1|MODEL_SUBMIT_STOP|Final|2cb9ec8f6650417b9db83e0d9d34ed3b0f43d8f5ce378611d2e3741ef3d29cc9|
|new20c_05|4|MODEL_SUBMIT_STOP|Final|c73e4c848181fb25c87a3ccb25586bae9a5c32db255c054011be65c1a7bbb007|
|new20c_06|20|CONTEXT_LIMIT_STOP|无后续生成|295fe10972b5e0e6c392d3636883a1d67c57c0d48e13b3e22c2022d5276e89c8|
|new20c_09|8|MODEL_SUBMIT_STOP|Final|d958f2fa7a21db324a705463dedf2afbabbdb4f06194bc909929732394a4e7b0|
|new20c_13|19|CONTEXT_LIMIT_STOP|无后续生成|ef1e75ae9abd26d5d3c7d6840599743309275c59943bf7f8a38bb1f08b6a53a1|
|new20c_15|1|GENERATION_LENGTH_STOP|S2|cf8b30ee917b445683e42384d56f173271ee1d1c2bd55a17973ed97ed158ad34|
|new20c_18|18|MODEL_FINAL_STOP|Final|ee67f158eb37b1ce9402d7d84536ab1af59b49572c659f5b92f321aaa985d1f2|
|new20c_19|18|MODEL_FINAL_STOP|Final|053589d479730df0a09ad9a9b1fb25a8cf238b52cda3e49e13fc8f3db30dd32d|
