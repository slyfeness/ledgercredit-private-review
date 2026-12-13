# Pilot-07 → Pilot-08

唯一请求差异为九条分别删除 thinking_token_budget，旧值 8192。下方对比实际生成与调度字段，不含实验编号与来源元数据。新请求逐条在分词后验证完整摘要。为允许耗尽上下文，客户端移除原 1800 秒读取超时，不传入模型，也不改变服务参数。

~~~diff
--- 07
+++ 08
@@ -9,7 +9,6 @@
         },
         "temperature": 0.6,
         "top_p": 0.95,
-        "thinking_token_budget": 8192,
         "return_token_ids": true,
         "cache_salt": "m3-pilot-01-new20c_01"
       }
@@ -23,7 +22,6 @@
         },
         "temperature": 0.6,
         "top_p": 0.95,
-        "thinking_token_budget": 8192,
         "return_token_ids": true,
         "cache_salt": "m3-pilot-01-new20c_02"
       }
@@ -37,7 +35,6 @@
         },
         "temperature": 0.6,
         "top_p": 0.95,
-        "thinking_token_budget": 8192,
         "return_token_ids": true,
         "cache_salt": "m3-pilot-01-new20c_05"
       }
@@ -51,7 +48,6 @@
         },
         "temperature": 0.6,
         "top_p": 0.95,
-        "thinking_token_budget": 8192,
         "return_token_ids": true,
         "cache_salt": "m3-pilot-01-new20c_06"
       }
@@ -65,7 +61,6 @@
         },
         "temperature": 0.6,
         "top_p": 0.95,
-        "thinking_token_budget": 8192,
         "return_token_ids": true,
         "cache_salt": "m3-pilot-01-new20c_09"
       }
@@ -79,7 +74,6 @@
         },
         "temperature": 0.6,
         "top_p": 0.95,
-        "thinking_token_budget": 8192,
         "return_token_ids": true,
         "cache_salt": "m3-pilot-01-new20c_13"
       }
@@ -93,7 +87,6 @@
         },
         "temperature": 0.6,
         "top_p": 0.95,
-        "thinking_token_budget": 8192,
         "return_token_ids": true,
         "cache_salt": "m3-pilot-01-new20c_15"
       }
@@ -107,7 +100,6 @@
         },
         "temperature": 0.6,
         "top_p": 0.95,
-        "thinking_token_budget": 8192,
         "return_token_ids": true,
         "cache_salt": "m3-pilot-01-new20c_18"
       }
@@ -121,7 +113,6 @@
         },
         "temperature": 0.6,
         "top_p": 0.95,
-        "thinking_token_budget": 8192,
         "return_token_ids": true,
         "cache_salt": "m3-pilot-01-new20c_19"
       }

~~~
