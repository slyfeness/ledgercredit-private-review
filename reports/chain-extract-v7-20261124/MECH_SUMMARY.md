# v7 机制计数

调用环是步级单位。同轮并行调用合成一步；严格重复的原事件编号逐条保存。
凭空认定统计起点、调用环和终点。表中为发生步数，另列条数。采纳按首次相关事实的步号和条件编号对齐，延迟保留负值。
实用充分点是事后口径。两个充分点之后的计数均从下一调用环开始。
两遍在同一坐标出现计为一致。轨迹级存在可以在不同步首次发生。停滞步在两遍均属于停滞段时计一致。

|步级机制|组|R1|R2|两遍一致|一致轨迹数|
|---|---|---|---|---|---|
|state_changed|C|46|43|39|12|
|state_changed|W|36|34|25|8|
|state_changed|N|50|49|37|12|
|progress|C|38|39|33|12|
|progress|W|27|25|19|8|
|progress|N|37|38|28|11|
|zero_new_documents|C|14|14|14|5|
|zero_new_documents|W|20|20|20|4|
|zero_new_documents|N|53|53|53|13|
|strict_repeat|C|0|0|0|0|
|strict_repeat|W|0|0|0|0|
|strict_repeat|N|0|0|0|0|
|stagnation|C|18|23|16|4|
|stagnation|W|47|51|39|6|
|stagnation|N|166|162|153|15|
|gap_a|C|4|3|1|1|
|gap_a|W|15|13|11|2|
|gap_a|N|26|25|13|4|
|gap_b|C|14|12|12|4|
|gap_b|W|13|16|13|4|
|gap_b|N|45|47|44|13|
|strict_sufficient_at|C|10|9|9|9|
|strict_sufficient_at|W|0|0|0|0|
|strict_sufficient_at|N|1|0|0|0|
|practical_sufficient_at|C|8|7|7|7|
|practical_sufficient_at|W|1|1|0|0|
|practical_sufficient_at|N|0|0|0|0|
|after_strict|C|4|3|3|2|
|after_strict|W|0|0|0|0|
|after_strict|N|13|0|0|0|
|after_strict_unchanged|C|3|2|2|1|
|after_strict_unchanged|W|0|0|0|0|
|after_strict_unchanged|N|9|0|0|0|
|after_strict_zero_new|C|3|3|3|2|
|after_strict_zero_new|W|0|0|0|0|
|after_strict_zero_new|N|7|0|0|0|
|after_practical|C|21|18|18|7|
|after_practical|W|0|8|0|0|
|after_practical|N|0|0|0|0|
|after_practical_unchanged|C|8|9|7|3|
|after_practical_unchanged|W|0|7|0|0|
|after_practical_unchanged|N|0|0|0|0|
|after_practical_zero_new|C|5|5|5|2|
|after_practical_zero_new|W|0|2|0|0|
|after_practical_zero_new|N|0|0|0|0|
|evidence_no_submission_at|C|0|0|0|0|
|evidence_no_submission_at|W|0|0|0|0|
|evidence_no_submission_at|N|2|4|1|1|
|unsupported_claims|C|23|18|17|8|
|unsupported_claims|W|24|27|22|6|
|unsupported_claims|N|25|27|20|5|
|correction|C|0|0|0|0|
|correction|W|1|5|1|1|
|correction|N|6|1|1|1|
|plan_action_mismatch|C|2|1|1|1|
|plan_action_mismatch|W|1|4|1|1|
|plan_action_mismatch|N|6|7|6|4|
|adoption|C|21|18|15|10|
|adoption|W|4|2|2|2|
|adoption|N|9|10|8|6|
|unadopted|C|2|2|0|0|
|unadopted|W|6|6|4|3|
|unadopted|N|10|8|4|4|

## 轨迹级计数

|机制|组|R1 轨迹|R2 轨迹|一致轨迹数|
|---|---|---|---|---|
|zero_calls|C|0|0|0|
|zero_calls|W|0|0|0|
|zero_calls|N|5|5|5|
|strict_sufficient_at|C|10|9|9|
|strict_sufficient_at|W|0|0|0|
|strict_sufficient_at|N|1|0|0|
|practical_sufficient_at|C|8|7|7|
|practical_sufficient_at|W|1|1|1|
|practical_sufficient_at|N|0|0|0|
|evidence_no_submission|C|0|0|0|
|evidence_no_submission|W|0|0|0|
|evidence_no_submission|N|2|4|1|
|answer_kind=作答|C|12|12|12|
|answer_kind=作答|W|6|6|6|
|answer_kind=拒答|W|2|2|2|
|answer_kind=None|N|1|1|1|
|answer_kind=未交卷|N|19|19|19|
|termination_reason=MODEL_FINAL_STOP|C|12|12|12|
|termination_reason=MODEL_FINAL_STOP|W|8|8|8|
|termination_reason=CONTEXT_LIMIT_STOP|N|13|13|13|
|termination_reason=GENERATION_LENGTH_STOP|N|6|6|6|
|termination_reason=MODEL_FINAL_STOP|N|1|1|1|

## 按条件计的采纳事件

|事件|组|R1|R2|两遍一致|
|---|---|---|---|---|
|adoption|C|38|41|28|
|adoption|W|6|3|3|
|adoption|N|11|10|8|
|unadopted|C|2|2|0|
|unadopted|W|6|6|4|
|unadopted|N|11|9|4|

## 分布

|项目|组|遍次|数量|最小|中位数|最大|
|---|---|---|---|---|---|---|
|停滞段长度|C|R1|5|2|3|7|
|采纳延迟|C|R1|38|0|0.0|7|
|无返回依据条数|C|R1|33|—|—|—|
|停滞段长度|C|R2|6|2|3.0|7|
|采纳延迟|C|R2|41|-4|0|7|
|无返回依据条数|C|R2|24|—|—|—|
|停滞段长度|W|R1|11|2|3|10|
|采纳延迟|W|R1|6|0|7.0|11|
|无返回依据条数|W|R1|36|—|—|—|
|停滞段长度|W|R2|13|2|3|7|
|采纳延迟|W|R2|3|0|0|9|
|无返回依据条数|W|R2|39|—|—|—|
|停滞段长度|N|R1|27|2|4|20|
|采纳延迟|N|R1|11|-6|0|5|
|无返回依据条数|N|R1|49|—|—|—|
|停滞段长度|N|R2|26|2|5.0|20|
|采纳延迟|N|R2|10|0|1.0|5|
|无返回依据条数|N|R2|49|—|—|—|
