# 配置差异

使用 Pilot-10 的原配置。双 TP2，每副本并发 3，MTP 关。温度 0.6，top_p 0.95，思考开启，无额外思考预算，无 seed。副本、缓存盐、服务参数与调度不变。按新系统消息实测分词后从 98304 扣除输入得到输出余量。改动限于实验编号、来源与提示词指纹，另增逐 Stage 输出的离线解析。

~~~diff
--- Pilot-10/CONFIG.json
+++ Pilot-11/CONFIG.json
@@ -307,23 +307,27 @@
       "512"
     ]
   ],
-  "baseline": "111b424b1d2989d74f8c2ee784ff8f5affb61adc",
+  "baseline": "2521805a1330ac34152704bf01dec411a9f6ff0a",
   "scheduler": "two queues, each concurrency 3, descending stage count, fixed routes from Pilot-03",
-  "previous_prompt_sha256": "583a0c45b77efddcd0d3d2e8020220123f1bcca14673d895fc87cbccfca873c9",
+  "previous_prompt_sha256": "777e655c23aed3bc93685aefb78ce58f9f122fc5822aaf92756cf618329c7fc1",
   "prompts": {
-    "10": "777e655c23aed3bc93685aefb78ce58f9f122fc5822aaf92756cf618329c7fc1"
+    "11": "65de259ed4f3b200daa763a1e81ad683f722f00cc8d88cf1d6b87fecf36390c0"
   },
   "log_commit": "f154fe7d2c0c878a2406047e6cf86b1bf13b7ba6",
   "run_order": [
-    "10"
+    "11"
   ],
   "attempts": 1,
-  "baseline_manifest_sha256": "a038b90efe67c0c9e01563a2021cdc9d0da767e7532421b085fea213970303ca",
-  "block_sha256": "777e655c23aed3bc93685aefb78ce58f9f122fc5822aaf92756cf618329c7fc1",
+  "baseline_manifest_sha256": "7c6164f68f93d75640d1873b71476d6ebd31be8ba061f06c9c7fb1768a4ec777",
+  "block_sha256": "65de259ed4f3b200daa763a1e81ad683f722f00cc8d88cf1d6b87fecf36390c0",
   "mapping_sha256": "66feb1e9aca58c3f3461901b785afb9b8ad54471d2d00b21769ce20b5f2df2ac",
   "budget_field_omitted": true,
   "client_timeout": null,
   "pilot03": "2da25571930335e171ee732a737eed73c4a7d822",
   "input_manifest_sha256": "f1e3b9b10371ad79f478f5731f15aaf9d7acd2c511e71cdb719822c4d720379b",
-  "split_sha256": "fb7277474b577b56f81fb44eaf045f41097643a7193323d86b112d42992d8203"
+  "split_sha256": "fb7277474b577b56f81fb44eaf045f41097643a7193323d86b112d42992d8203",
+  "replacement_sha256": [
+    "9202084c62ed3fe609c01b119c5ba712222ba74ca799cc379a803f00ce992a01",
+    "c46d0cc05bad45c530d3ecc3813a8b081b5525f76f9fcc6fa8ae08ebd6dc25e6"
+  ]
 }
~~~
