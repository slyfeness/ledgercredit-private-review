# LedgerCredit M2 v3.1 私有核验包

核验包中的参考答案实体已遮蔽。

各题的语义核验样本包含指定五题和固定种子抽取的另外五题。

## 抽样断言

### query_id 237

题面前 30 词 <code>A magazine published an article in the twentieth century about an individual who served in an area separated by the Bering Strait and was the great aunt to the editor.</code>

- a1.1 / keep / unchanged_assertion / v3 <code>The document is titled “Letter‑Winslow 1621”.</code>
  - v3.1 <code>The document is titled “Letter‑Winslow 1621”.</code>
  - 题面跨度 <code>（无）</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 18431 / d1.s2 <code>title: Letter-Winslow 1621</code>
- a1.2 / keep / unchanged_assertion / v3 <code>The letter was authored by [答案实体].</code>
  - v3.1 <code>The letter was authored by [答案实体].</code>
  - 题面跨度 <code>full name of the individual who wrote the letter?</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 18431 / d1.s5 <code>Letter of [答案实体], 11 December 1621</code>
- a2.1 / keep / unchanged_assertion / v3 <code>A 2021 article about Thanksgiving exists.</code>
  - v3.1 <code>A 2021 article about Thanksgiving exists.</code>
  - 题面跨度 <code>（无）</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 72228 / d3.s4, d3.s6 <code>date: 2021-11-23<br>How to Tell the Thanksgiving Story on Its 400th Anniversary</code>
- a2.2 / delete / edited_fact_not_entailed / v3 <code>The article states that Thanksgiving’s origin story is based on a letter written by [答案实体].</code>
- a3.1 / delete / entity_check_failed_after_edit / v3 <code>The Winslow letter is a first‑person account describing the 1621 harvest.</code>
- a3.2 / rewrite / flagged_terms_only / v3 <code>The letter includes a description of Native Americans, making it a subjective account of the natives.</code>
  - v3.1 <code>The letter includes a description of Indians, making it a subjective account of the natives.</code>
  - 题面跨度 <code>（无）</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>entailed</code>
  - 18431 / d1.s38 <code>We have found the Indians very faithful in their covenant of peace with us;</code>

题面条件覆盖

- <code>full name of the individual who wrote the letter?</code> / a1.2

### query_id 254

题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>

- a1.2 / delete / duplicate / v3 <code>Elliott Hall of Music is located in West Lafayette, Indiana, USA.</code>
- a2.1 / keep / unchanged_assertion / v3 <code>Elliott Hall of Music is a theater located on the campus of Purdue University.</code>
  - v3.1 <code>Elliott Hall of Music is a theater located on the campus of Purdue University.</code>
  - 题面跨度 <code>played a concert at an on-campus venue of a university that:</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 33001 / d2.s17 <code>The Elliott Hall of Music is a theater located on the campus of Purdue University in West Lafayette, Indiana.</code>
- a3.1 / keep / unchanged_assertion / v3 <code>Purdue University is a public land‑grant research university.</code>
  - v3.1 <code>Purdue University is a public land‑grant research university.</code>
  - 题面跨度 <code>is a land-grant institution,</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 79982 / d5.s9, d5.s54 <code>established: 6 May 1869<br>Purdue University is a public land-grant research university in West Lafayette, Indiana, United States, and the flagship campus of the Purdue University system.</code>
- a3.2 / delete / no_valid_targeted_edit / v3 <code>Purdue University was established on 6 May 1869.</code>
- a4.2 / keep / unchanged_assertion / v3 <code>Bala S. Manian received an Academy of Motion Pictures Arts &amp; Sciences technical award in 1999.</code>
  - v3.1 <code>Bala S. Manian received an Academy of Motion Pictures Arts &amp; Sciences technical award in 1999.</code>
  - 题面跨度 <code>winner of an Academy Award in the 1990s earned</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 71066 / d3.s10 <code>Manian&#x27;s innovative contributions to the film industry were recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999.</code>
- a5.1 / rewrite / flagged_terms_only / v3 <code>Patti Poppe earned a BS in industrial engineering from Purdue University in 1989.</code>
  - v3.1 <code>Patti Poppe earned a bachelor&#x27;s in industrial engineering from Purdue University in 1989.</code>
  - 题面跨度 <code>and a person, who later became a CEO of two Fortune 500 Companies, graduated from this university with a BS in the same year of</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>entailed</code>
  - 8143 / d1.s20, d1.s21 <code>She has bachelor&#x27;s and master&#x27;s degrees in industrial engineering from Purdue University, in 1989 and 1991, and a master&#x27;s degree in management from Stanford University&#x27;s Graduate School of Business in 2005.<br>Career</code>
- a5.2 / delete / no_valid_targeted_edit / v3 <code>Patti Poppe later became CEO of CMS Energy and PG&amp;E, two Fortune 500 companies.</code>
- a6.1 / keep / unchanged_assertion / v3 <code>The Bangles’ third studio album “Everything” was released on 18 October 1988.</code>
  - v3.1 <code>The Bangles’ third studio album “Everything” was released on 18 October 1988.</code>
  - 题面跨度 <code>name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year,</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 84659 / d6.s10, d6.s22 <code>released: 18 October 1988<br>Everything is the third studio album by American pop rock band the Bangles.</code>

题面条件覆盖

- <code>name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year,</code> / a6.1
- <code>is a land-grant institution,</code> / a3.1
- <code>opened in the second half of the 1800s,</code> / 无
- <code>winner of an Academy Award in the 1990s earned</code> / a4.2
- <code>and a person, who later became a CEO of two Fortune 500 Companies, graduated from this university with a BS in the same year of</code> / a5.1
- <code>person, who later became a CEO of two Fortune 500 Companies,</code> / 无
- <code>played a concert at an on-campus venue of a university that:</code> / a2.1

### query_id 631

题面前 30 词 <code>A West African company in a year between 2013 and 2022 inclusive, appointed a managing director in the late 1990s. This individual started their career in advertising in West Africa</code>

- a1.1 / delete / no_valid_targeted_edit / v3 <code>The statement of profit or loss shows a loss after tax of (41,596) thousand Ghana cedis for 2022, i.e., a net loss of [答案实体].</code>
- a2.1 / keep / unchanged_assertion / v3 <code>The narrative summary states that, despite revenue growth, the company posted a net loss of [答案实体] in 2022.</code>
  - v3.1 <code>The narrative summary states that, despite revenue growth, the company posted a net loss of [答案实体] in 2022.</code>
  - 题面跨度 <code>their net loss?</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 36831 / d2.s115 <code>OPERATING AND FINANCIAL REVIEW Fan Milk Plc financial results for the year ended 31 December 2022 shows a growth in revenue of about 15% Despite the revenue growth, the company posted a net loss of [答案实体].</code>

题面条件覆盖

- <code>their net loss?</code> / a2.1

### query_id 642

题面前 30 词 <code>A TV show aired in the 1990s. Two actors that starred in it attended the same university. The show won fewer than four wards and was nominated for more than</code>

- a1.1 / keep / unchanged_assertion / v3 <code>The television series aired from 22 April 1990 to 20 June 1993.</code>
  - v3.1 <code>The television series aired from 22 April 1990 to 20 June 1993.</code>
  - 题面跨度 <code>TV show aired in the 1990s.</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 57865 / d5.s16, d5.s17 <code>first_aired: 22 April 1990<br>last_aired: 20 June 1993</code>
- a2.1 / keep / unchanged_assertion / v3 <code>Hugh Laurie attended Selwyn College, Cambridge.</code>
  - v3.1 <code>Hugh Laurie attended Selwyn College, Cambridge.</code>
  - 题面跨度 <code>Two actors that starred in it attended the same university.</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 6857 / d2.s13 <code>alma mater: Selwyn College, Cambridge (BA)</code>
- a2.2 / keep / unchanged_assertion / v3 <code>Stephen Fry attended Queens&#x27; College, Cambridge.</code>
  - v3.1 <code>Stephen Fry attended Queens&#x27; College, Cambridge.</code>
  - 题面跨度 <code>Two actors that starred in it attended the same university.</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 13336 / d3.s14 <code>alma_mater: * Paston College, * Norfolk College of Arts &amp; Technology, * City College Norwich, * Queens&#x27; College, Cambridge (MA)</code>
- a4.1 / keep / unchanged_assertion / v3 <code>[答案实体] composed the series&#x27; main theme music.</code>
  - v3.1 <code>[答案实体] composed the series&#x27; main theme music.</code>
  - 题面跨度 <code>first name and surname of the composer who created the show&#x27;s main theme?</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 57865 / d5.s29, d5.s30 <code>The theme (called &quot;Jeeves and Wooster&quot;) is an original piece of music in the jazz/swing style written by composer [答案实体] for the programme.<br>Dudley uses variations of the theme as a basis for all of the episodes&#x27; scores and was nominated for a British Academy Television Award for her work on the third series.Awards for Jeeves and Wooster (1990) from Internet Movie Database</code>
- a6.1 / delete / edited_fact_not_entailed / v3 <code>A 2010 review of the series described Stephen Fry and Hugh Laurie as its &quot;alpha and omega&quot;.</code>
- a7.1 / delete / edited_fact_not_entailed / v3 <code>The reviewer, Lucy Mangan, wrote a house‑decorating article for the same newspaper in 2011.</code>

题面条件覆盖

- <code>TV show aired in the 1990s.</code> / a1.1
- <code>Two actors that starred in it attended the same university.</code> / a2.1, a2.2
- <code>won fewer than four wards and was nominated for more than two.</code> / 无
- <code>One of the awards it won was due to the work of an artist who had also worked on famous musicians&#x27; music videos and missed out on the same award with one of the previous projects they had worked on.</code> / 无
- <code>A 2010 review of the show described the aforementioned pair of actors as its &#x27;alpha and omega.&#x27;</code> / 无
- <code>The writer of this review wrote an article for the same paper about decorating their house in the following year.</code> / 无
- <code>first name and surname of the composer who created the show&#x27;s main theme?</code> / a4.1

### query_id 925

题面前 30 词 <code>A very influential figure in the formation of a well-known club was fatally wounded whilst trying to recruit a star player in his hometown. The influential figure was known to</code>

- a1.1 / keep / unchanged_assertion / v3 <code>Ewert Nene was a co‑founder of Kaizer Chiefs.</code>
  - v3.1 <code>Ewert Nene was a co‑founder of Kaizer Chiefs.</code>
  - 题面跨度 <code>（无）</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 85168 / d4.s8 <code>Ewert Nene, one of the co-founders of Kaizer Chiefs in 1970 was not only flamboyant but was an astute business man who will be remembered for the contribution he has made in the development of what is currently the biggest sporting brand in the continent.</code>
- a2.1 / delete / entity_check_failed_after_edit / v3 <code>Ewert Nene was popularly known as “[答案实体]”.</code>
- a3.1 / delete / no_valid_targeted_edit / v3 <code>Ewert Nene was stabbed to death on 10 August 1976.</code>
- a3.2 / delete / no_valid_targeted_edit / v3 <code>He was on a mission to sign 21‑year‑old Nelson “Teenage” Dladla.</code>
- a3.3 / delete / no_valid_targeted_edit / v3 <code>The mission took place in Kwa‑Thema, his hometown.</code>
- a4.1 / delete / no_valid_targeted_edit / v3 <code>Teenage Dladla joined Kaizer Chiefs in 1976 despite Nene’s death.</code>
- a4.2 / keep / unchanged_assertion / v3 <code>Teenage Dladla played for Kaizer Chiefs.</code>
  - v3.1 <code>Teenage Dladla played for Kaizer Chiefs.</code>
  - 题面跨度 <code>（无）</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 91531 / d5.s15 <code>Nelson &quot;Teenage&quot; Dladla (born 10 June 1954) is a retired South African former soccer player who played as a midfielder for Pilkington Young Brothers and most notably Kaizer Chiefs.</code>

题面条件覆盖

- <code>What was the influential figure’s nickname?</code> / 无

### query_id 703

题面前 30 词 <code>A specific person changed their name when they were between 2 and 5 years old, both years inclusive. This person, in a determined year between 2010 and 2016, both years</code>

- a1.1 / keep / unchanged_assertion / v3 <code>[答案实体] changed her name at the age of three years old.</code>
  - v3.1 <code>[答案实体] changed her name at the age of three years old.</code>
  - 题面跨度 <code>when they were between 2 and 5 years old,</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 32059 / d3.s23 <code>Korean news outlets have reported that Boo Jin had a name change at the ripe age of three years old.</code>
- a2.1 / delete / no_valid_targeted_edit / v3 <code>The person&#x27;s full name is [答案实体].</code>

题面条件覆盖

- <code>when they were between 2 and 5 years old,</code> / a1.1
- <code>what is the full name of the specific person</code> / 无

### query_id 1142

题面前 30 词 <code>In a year before 2023, between December 1 and 15 (inclusive), a press release reported that as of the 5th of that month, a country had received a total of</code>

- a1.1 / delete / no_valid_targeted_edit / v3 <code>The 2022 Defenders of Wildlife annual report states that, as a result of a Defenders lawsuit, the Bureau of Land Management rescinded the previous administration’s plan to open most of the 22 million acres of the National Petroleum Reserve in Alaska to oil and gas drilling.</code>
- a2.1 / delete / no_valid_targeted_edit / v3 <code>In the 2022 financial summary, contributed services accounted for 10 % of total revenue.</code>
- a2.2 / delete / no_valid_targeted_edit / v3 <code>This 10 % represents a 2‑percentage‑point decrease from the 12 % contributed‑services share reported in the 2021 financial report.</code>
- new1 / new / <code>&quot;BOARD EMERITUS [答案实体], Esq.&quot;</code>
  - 92256 / d5.s117 <code>Montana and California Caroline D. Gabel Maryland Terry L. Root, Ph.D New Mexico Thomas D. Sisk, Ph.D British Columbia, Canada BOARD EMERITUS [答案实体], Esq.</code>

题面条件覆盖


### query_id 181

题面前 30 词 <code>What is the maximum temperature at which the experiments were conducted in the PhD thesis posted on 2013-02-21? The committee for the PhD thesis includes 4 members in total, from</code>

- a1.1 / keep / unchanged_assertion / v3 <code>The experiments were conducted at temperatures up to [答案实体], giving a maximum temperature of [答案实体].</code>
  - v3.1 <code>The experiments were conducted at temperatures up to [答案实体], giving a maximum temperature of [答案实体].</code>
  - 题面跨度 <code>maximum temperature at which the experiments were conducted</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 42625 / d4.s10 <code>The experiments on the paraffin components, surrogate fuels and the real fuel were conducted at two nominal pressures of 25 and 50 atm, at equivalence ratios from 0.46 to 2.05 and ∞, and at temperatures between 835 and [答案实体]. The stable intermediates species were quantified using a GC and a GC/MS apparatus connected directly to the endwall of the shock tube.</code>
- a2.1 / delete / no_valid_targeted_edit / v3 <code>The PhD thesis committee consists of four members.</code>
- a2.2 / delete / entity_check_failed_after_edit / v3 <code>The committee members are Farzad Mashayek, Rodica Baranescu, Christos G. Takoudis, and Robert S. Tranter.</code>
- a3.1 / keep / unchanged_assertion / v3 <code>Rodica Baranescu immigrated to the United States in 1980.</code>
  - v3.1 <code>Rodica Baranescu immigrated to the United States in 1980.</code>
  - 题面跨度 <code>one immigrated to the US in 1980</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 72998 / d5.s7 <code>As a mechanical engineer, she began her professional and academic career in her native country, Romania, before immigrating to the United States in 1980 and was later the first woman elected President of SAE International in 2000.</code>
- a3.2 / keep / unchanged_assertion / v3 <code>Rodica Baranescu was elected President of SAE International in 2000.</code>
  - v3.1 <code>Rodica Baranescu was elected President of SAE International in 2000.</code>
  - 题面跨度 <code>and was elected president in 2000</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 72998 / d5.s7 <code>As a mechanical engineer, she began her professional and academic career in her native country, Romania, before immigrating to the United States in 1980 and was later the first woman elected President of SAE International in 2000.</code>
- a4.1 / keep / unchanged_assertion / v3 <code>SAE International was founded in 1905.</code>
  - v3.1 <code>SAE International was founded in 1905.</code>
  - 题面跨度 <code>organization founded in 1905</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 9028 / d1.s51 <code>Founded	1905; 120 years ago</code>
- a5.1 / delete / no_valid_targeted_edit / v3 <code>Christos G. Takoudis earned his PhD in chemical engineering from the University of Minnesota in 1982.</code>

题面条件覆盖

- <code>maximum temperature at which the experiments were conducted</code> / a1.1
- <code>committee for the PhD thesis includes 4 members</code> / 无
- <code>which one has two notable honors from 1999,</code> / 无
- <code>one immigrated to the US in 1980</code> / a3.1
- <code>and was elected president in 2000</code> / a3.2
- <code>organization founded in 1905</code> / a4.1
- <code>one member earned a PhD from the University of Minnesota in 1982?</code> / 无

### query_id 530

题面前 30 词 <code>In the 1990s, an athlete who was upset physically assaulted an employee working at the venue during a game. This same employee got arrested for charges laid by his partner</code>

- a1.1 / rewrite / flagged_terms_only / v3 <code>The partner (the woman) filed a domestic assault report against Eugene Amos on Jan. 14.</code>
  - v3.1 <code>The partner (the woman) filed a domestic assault report against Amos on Jan. 14.</code>
  - 题面跨度 <code>date and month</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>entailed</code>
  - 5500 / d1.s10 <code>The Minneapolis-St. Paul station also reported that the woman had filed a domestic assault report against Amos Jan. 14, a day before Rodman kicked him while he was filming a Bulls-Timberwolves game.</code>
- a2.1 / rewrite / flagged_terms_only / v3 <code>The filing was made by the woman who was Amos&#x27;s girlfriend/partner.</code>
  - v3.1 <code>The filing was made by the woman who was his girlfriend/partner.</code>
  - 题面跨度 <code>date and month</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>entailed</code>
  - 5500 / d1.s9, d1.s10 <code>Eugene Amos was arrested Tuesday night and booked after his girlfriend told police he went to her house and threatened her, KSTP-TV reported.<br>The Minneapolis-St. Paul station also reported that the woman had filed a domestic assault report against Amos Jan. 14, a day before Rodman kicked him while he was filming a Bulls-Timberwolves game.</code>

题面条件覆盖

- <code>date and month</code> / a1.1, a2.1

### query_id 401

题面前 30 词 <code>What is the pen name of the author who was born in Indianna in the 1900s and was a first cousin of a different well-known author who died in the</code>

- a1.1 / keep / unchanged_assertion / v3 <code>[答案实体] is the pen name of Evangeline Wilna Ensley.</code>
  - v3.1 <code>[答案实体] is the pen name of Evangeline Wilna Ensley.</code>
  - 题面跨度 <code>pen name</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 48838 / d3.s15 <code>[答案实体] (24 November 1907 – 11 March 1996) was the pen name of Evangeline Wilna Ensley, an American writer of fantasy fiction.</code>
- a2.1 / delete / no_valid_targeted_edit / v3 <code>[答案实体] was born on 24 November 1907 in Indianapolis, Indiana (USA).</code>
- a3.1 / delete / no_valid_targeted_edit / v3 <code>[答案实体] died on 11 March 1996, i.e., in the 1990s.</code>
- a4.1 / keep / unchanged_assertion / v3 <code>Her first published volume, *The Virgin and the Swine*, appeared in 1936.</code>
  - v3.1 <code>Her first published volume, *The Virgin and the Swine*, appeared in 1936.</code>
  - 题面跨度 <code>book was published in the same year that the 4th single deadliest (by fatalities) tornado in US history as of 2023 .</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 48838 / d3.s53 <code>She published her first volume in 1936 under the publisher&#x27;s title of The Virgin and the Swine.</code>
- a5.1 / keep / unchanged_assertion / v3 <code>[答案实体] was first‑cousin to Clifford C. Furnas (1900–1969).</code>
  - v3.1 <code>[答案实体] was first‑cousin to Clifford C. Furnas (1900–1969).</code>
  - 题面跨度 <code>first cousin of a different well-known author who died in the 60s and taught chemical engineering and became a chancellor</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>（无）</code>
  - 48838 / d3.s43 <code>She was first cousin to Clifford C. Furnas (1900–1969), author of The Next Hundred Years, Assistant Secretary of War in the Eisenhower administration, co-founder of NASA and chancellor of SUNY Buffalo; and to Clifton J. Furness (1898–1946), professor of music and author of The Genteel Female: An Anthology (1931).</code>
- a6.1 / delete / no_valid_targeted_edit / v3 <code>Clifford C. Furnas taught chemical engineering as an associate professor at Yale University.</code>
- a7.1 / rewrite / flagged_terms_only / v3 <code>Clifford C. Furnas served as the 9th Chancellor of the University of Buffalo.</code>
  - v3.1 <code>Clifford C. Furnas served as the ninth chancellor of the University of Buffalo.</code>
  - 题面跨度 <code>became a chancellor</code>
  - 实体检查 <code>True</code>，改写蕴含 <code>entailed</code>
  - 66091 / d4.s35 <code>He became the ninth chancellor of the private University of Buffalo in 1954.</code>
- a7.2 / delete / entity_check_failed_after_edit / v3 <code>The English translation of the University of Buffalo&#x27;s motto is &quot;Sound Mind in a Sound Body&quot;.</code>
- a8.1 / delete / edited_fact_not_entailed / v3 <code>The 4th deadliest tornado in U.S. history (by fatalities) occurred in 1936 (Tupelo, Mississippi).</code>

题面条件覆盖

- <code>pen name</code> / a1.1
- <code>born in Indianna in the 1900s</code> / 无
- <code>first cousin of a different well-known author who died in the 60s and taught chemical engineering and became a chancellor</code> / a5.1
- <code>taught chemical engineering</code> / 无
- <code>became a chancellor</code> / a7.1
- <code>English translation of their motto is &quot;Sound Mind in a Sound Body&quot;</code> / 无
- <code>book was published in the same year that the 4th single deadliest (by fatalities) tornado in US history as of 2023 .</code> / a4.1
- <code>single deadliest (by fatalities) tornado in US history as of 2023 .</code> / 无

## 全量断言去向

| query_id | v3 父编号 | 去向 | 原因 | v3.1 编号 |
|---|---|---|---|---|
| 1206 | a1.1 | keep | unchanged_assertion | a1.1 |
| 1206 | a1.2 | delete | no_valid_targeted_edit | — |
| 1206 | a3.1 | keep | unchanged_assertion | a3.1 |
| 1206 | a3.2 | delete | no_valid_targeted_edit | — |
| 1206 | a4.1 | delete | no_valid_targeted_edit | — |
| 1206 | a4.2 | keep | unchanged_assertion | a4.2 |
| 1206 | a5.1 | keep | unchanged_assertion | a5.1 |
| 1206 | a6.1 | keep | unchanged_assertion | a6.1 |
| 39 | a1.1 | delete | no_valid_targeted_edit | — |
| 39 | a3.1 | delete | entity_check_failed_after_edit | — |
| 283 | a1.1 | keep | unchanged_assertion | a1.1 |
| 283 | a2.1 | rewrite | flagged_terms_only | a2.1 |
| 283 | a3.1 | delete | no_valid_targeted_edit | — |
| 283 | a4.1 | delete | no_valid_targeted_edit | — |
| 283 | a4.2 | delete | no_valid_targeted_edit | — |
| 283 | a5.1 | delete | no_valid_targeted_edit | — |
| 283 | a6.1 | delete | no_valid_targeted_edit | — |
| 283 | a6.2 | delete | no_valid_targeted_edit | — |
| 283 | a7.1 | delete | no_valid_targeted_edit | — |
| 283 | a7.2 | delete | no_valid_targeted_edit | — |
| 735 | a1.1 | keep | unchanged_assertion | a1.1 |
| 735 | a2.1 | keep | unchanged_assertion | a2.1 |
| 735 | a3.1 | keep | unchanged_assertion | a3.1 |
| 416 | a1.1 | delete | no_valid_targeted_edit | — |
| 1142 | a1.1 | delete | no_valid_targeted_edit | — |
| 1142 | a2.1 | delete | no_valid_targeted_edit | — |
| 1142 | a2.2 | delete | no_valid_targeted_edit | — |
| 1142 | new | supplement | empty_question | new1 |
| 1233 | a1.1 | keep | unchanged_assertion | a1.1 |
| 1233 | a1.2 | keep | unchanged_assertion | a1.2 |
| 1233 | a1.3 | delete | no_valid_targeted_edit | — |
| 1233 | a1.4 | keep | unchanged_assertion | a1.4 |
| 1233 | a3.1 | delete | no_valid_targeted_edit | — |
| 1233 | a3.2 | keep | unchanged_assertion | a3.2 |
| 1233 | a4.1 | delete | no_valid_targeted_edit | — |
| 1233 | a4.2 | keep | unchanged_assertion | a4.2 |
| 1233 | a4.3 | delete | no_valid_targeted_edit | — |
| 254 | a1.2 | delete | duplicate | — |
| 254 | a2.1 | keep | unchanged_assertion | a2.1 |
| 254 | a3.1 | keep | unchanged_assertion | a3.1 |
| 254 | a3.2 | delete | no_valid_targeted_edit | — |
| 254 | a4.2 | keep | unchanged_assertion | a4.2 |
| 254 | a5.1 | rewrite | flagged_terms_only | a5.1 |
| 254 | a5.2 | delete | no_valid_targeted_edit | — |
| 254 | a6.1 | keep | unchanged_assertion | a6.1 |
| 599 | a1.1 | keep | unchanged_assertion | a1.1 |
| 599 | a1.2 | delete | entity_check_failed_after_edit | — |
| 599 | a2.1 | keep | unchanged_assertion | a2.1 |
| 599 | a3.1 | delete | no_valid_targeted_edit | — |
| 599 | a5.1 | delete | no_valid_targeted_edit | — |
| 181 | a1.1 | keep | unchanged_assertion | a1.1 |
| 181 | a2.1 | delete | no_valid_targeted_edit | — |
| 181 | a2.2 | delete | entity_check_failed_after_edit | — |
| 181 | a3.1 | keep | unchanged_assertion | a3.1 |
| 181 | a3.2 | keep | unchanged_assertion | a3.2 |
| 181 | a4.1 | keep | unchanged_assertion | a4.1 |
| 181 | a5.1 | delete | no_valid_targeted_edit | — |
| 590 | a1.1 | keep | unchanged_assertion | a1.1 |
| 590 | a2.1 | keep | unchanged_assertion | a2.1 |
| 590 | a3.1 | rewrite | flagged_terms_only | a3.1 |
| 590 | a4.1 | rewrite | flagged_terms_only | a4.1 |
| 590 | a5.1 | keep | unchanged_assertion | a5.1 |
| 590 | a6.1 | rewrite | flagged_terms_only | a6.1 |
| 590 | a7.1 | rewrite | flagged_terms_only | a7.1 |
| 844 | a1.1 | keep | unchanged_assertion | a1.1 |
| 844 | a2.1 | rewrite | flagged_terms_only | a2.1 |
| 844 | a3.1 | rewrite | flagged_terms_only | a3.1 |
| 844 | a4.1 | rewrite | flagged_terms_only | a4.1 |
| 844 | a5.1 | keep | unchanged_assertion | a5.1 |
| 844 | a5.2 | keep | unchanged_assertion | a5.2 |
| 844 | a5.3 | keep | unchanged_assertion | a5.3 |
| 844 | a6.1 | keep | unchanged_assertion | a6.1 |
| 1209 | a1.1 | keep | unchanged_assertion | a1.1 |
| 1209 | a1.2 | keep | unchanged_assertion | a1.2 |
| 1209 | a1.3 | delete | no_valid_targeted_edit | — |
| 1209 | a3.1 | keep | unchanged_assertion | a3.1 |
| 1209 | a3.2 | keep | unchanged_assertion | a3.2 |
| 1209 | a3.3 | keep | unchanged_assertion | a3.3 |
| 1209 | a3.4 | keep | unchanged_assertion | a3.4 |
| 1209 | a5.1 | keep | unchanged_assertion | a5.1 |
| 1209 | a5.2 | delete | no_valid_targeted_edit | — |
| 790 | a1.1 | keep | unchanged_assertion | a1.1 |
| 790 | a1.2 | keep | unchanged_assertion | a1.2 |
| 790 | a2.1 | keep | unchanged_assertion | a2.1 |
| 790 | a3.1 | keep | unchanged_assertion | a3.1 |
| 1243 | a1.1 | keep | unchanged_assertion | a1.1 |
| 1243 | a4.1 | keep | unchanged_assertion | a4.1 |
| 1243 | a5.1 | delete | no_valid_targeted_edit | — |
| 1243 | a6.1 | delete | no_valid_targeted_edit | — |
| 822 | a1.1 | keep | unchanged_assertion | a1.1 |
| 822 | a2.1 | keep | unchanged_assertion | a2.1 |
| 822 | a2.2 | keep | unchanged_assertion | a2.2 |
| 822 | a2.3 | rewrite | flagged_terms_only | a2.3 |
| 619 | a1.1 | keep | unchanged_assertion | a1.1 |
| 619 | a1.2 | keep | unchanged_assertion | a1.2 |
| 619 | a2.1 | delete | entity_check_failed_after_edit | — |
| 619 | a2.2 | keep | unchanged_assertion | a2.2 |
| 619 | a3.1 | delete | no_valid_targeted_edit | — |
| 619 | a3.2 | keep | unchanged_assertion | a3.2 |
| 619 | a4.1 | keep | unchanged_assertion | a4.1 |
| 619 | a4.2 | delete | no_valid_targeted_edit | — |
| 619 | a4.3 | delete | edited_fact_not_entailed | — |
| 237 | a1.1 | keep | unchanged_assertion | a1.1 |
| 237 | a1.2 | keep | unchanged_assertion | a1.2 |
| 237 | a2.1 | keep | unchanged_assertion | a2.1 |
| 237 | a2.2 | delete | edited_fact_not_entailed | — |
| 237 | a3.1 | delete | entity_check_failed_after_edit | — |
| 237 | a3.2 | rewrite | flagged_terms_only | a3.2 |
| 229 | a1.1 | keep | unchanged_assertion | a1.1 |
| 229 | a2.1 | delete | no_valid_targeted_edit | — |
| 229 | a3.1 | delete | no_valid_targeted_edit | — |
| 229 | a4.1 | delete | no_valid_targeted_edit | — |
| 229 | a5.1 | keep | unchanged_assertion | a5.1 |
| 209 | a1.1 | keep | unchanged_assertion | a1.1 |
| 209 | a2.1 | rewrite | flagged_terms_only | a2.1 |
| 209 | a3.1 | keep | unchanged_assertion | a3.1 |
| 209 | a4.1 | keep | unchanged_assertion | a4.1 |
| 209 | a5.1 | delete | entity_check_failed_after_edit | — |
| 1065 | a1.1 | delete | no_valid_targeted_edit | — |
| 1065 | a1.2 | keep | unchanged_assertion | a1.2 |
| 1065 | a1.3 | keep | unchanged_assertion | a1.3 |
| 1065 | a2.1 | delete | no_valid_targeted_edit | — |
| 1065 | a3.1 | keep | unchanged_assertion | a3.1 |
| 1065 | a3.2 | delete | no_valid_targeted_edit | — |
| 1065 | a3.3 | keep | unchanged_assertion | a3.3 |
| 1065 | a4.1 | delete | no_valid_targeted_edit | — |
| 515 | a1.1 | keep | unchanged_assertion | a1.1 |
| 515 | a1.2 | keep | unchanged_assertion | a1.2 |
| 515 | a3.1 | keep | unchanged_assertion | a3.1 |
| 631 | a1.1 | delete | no_valid_targeted_edit | — |
| 631 | a2.1 | keep | unchanged_assertion | a2.1 |
| 772 | a1.1 | keep | unchanged_assertion | a1.1 |
| 772 | a2.1 | keep | unchanged_assertion | a2.1 |
| 772 | a3.1 | keep | unchanged_assertion | a3.1 |
| 772 | a4.1 | keep | unchanged_assertion | a4.1 |
| 552 | a1.1 | delete | no_valid_targeted_edit | — |
| 552 | a2.1 | delete | no_valid_targeted_edit | — |
| 552 | new | supplement | empty_question | new1 |
| 591 | a1.1 | keep | unchanged_assertion | a1.1 |
| 591 | a2.1 | keep | unchanged_assertion | a2.1 |
| 591 | a3.1 | keep | unchanged_assertion | a3.1 |
| 591 | a4.1 | rewrite | flagged_terms_only | a4.1 |
| 591 | a5.1 | keep | unchanged_assertion | a5.1 |
| 591 | a6.1 | delete | no_valid_targeted_edit | — |
| 1238 | a1.1 | delete | no_valid_targeted_edit | — |
| 1238 | a2.1 | delete | no_valid_targeted_edit | — |
| 1238 | a3.1 | delete | no_valid_targeted_edit | — |
| 1238 | a4.1 | delete | no_valid_targeted_edit | — |
| 1238 | a5.1 | delete | no_valid_targeted_edit | — |
| 1238 | new | supplement | empty_question | new1 |
| 999 | a1.1 | keep | unchanged_assertion | a1.1 |
| 999 | a2.1 | keep | unchanged_assertion | a2.1 |
| 999 | a2.2 | keep | unchanged_assertion | a2.2 |
| 999 | a3.1 | delete | no_valid_targeted_edit | — |
| 999 | a4.1 | keep | unchanged_assertion | a4.1 |
| 999 | a5.1 | delete | no_valid_targeted_edit | — |
| 97 | a1.1 | delete | no_valid_targeted_edit | — |
| 97 | a1.2 | keep | unchanged_assertion | a1.2 |
| 97 | a2.1 | keep | unchanged_assertion | a2.1 |
| 97 | a3.1 | keep | unchanged_assertion | a3.1 |
| 97 | a4.1 | keep | unchanged_assertion | a4.1 |
| 551 | a1.1 | keep | unchanged_assertion | a1.1 |
| 551 | a1.2 | keep | unchanged_assertion | a1.2 |
| 551 | a3.2 | keep | unchanged_assertion | a3.2 |
| 551 | a4.1 | rewrite | flagged_terms_only | a4.1 |
| 551 | a4.2 | keep | unchanged_assertion | a4.2 |
| 551 | a5.2 | delete | no_valid_targeted_edit | — |
| 1033 | a1.1 | keep | unchanged_assertion | a1.1 |
| 1033 | a2.1 | delete | no_valid_targeted_edit | — |
| 1033 | a3.1 | keep | unchanged_assertion | a3.1 |
| 944 | a1.1 | delete | no_valid_targeted_edit | — |
| 944 | a1.2 | keep | unchanged_assertion | a1.2 |
| 925 | a1.1 | keep | unchanged_assertion | a1.1 |
| 925 | a2.1 | delete | entity_check_failed_after_edit | — |
| 925 | a3.1 | delete | no_valid_targeted_edit | — |
| 925 | a3.2 | delete | no_valid_targeted_edit | — |
| 925 | a3.3 | delete | no_valid_targeted_edit | — |
| 925 | a4.1 | delete | no_valid_targeted_edit | — |
| 925 | a4.2 | keep | unchanged_assertion | a4.2 |
| 391 | a1.1 | delete | entity_check_failed_after_edit | — |
| 391 | a3.1 | keep | unchanged_assertion | a3.1 |
| 1133 | a1.1 | keep | unchanged_assertion | a1.1 |
| 1133 | a1.2 | keep | unchanged_assertion | a1.2 |
| 1133 | a2.1 | keep | unchanged_assertion | a2.1 |
| 1133 | a2.2 | rewrite | flagged_terms_only | a2.2 |
| 1133 | a2.3 | keep | unchanged_assertion | a2.3 |
| 69 | a1.1 | keep | unchanged_assertion | a1.1 |
| 69 | a1.2 | keep | unchanged_assertion | a1.2 |
| 69 | a1.3 | keep | unchanged_assertion | a1.3 |
| 69 | a3.1 | delete | no_valid_targeted_edit | — |
| 69 | a4.1 | keep | unchanged_assertion | a4.1 |
| 69 | a5.1 | delete | no_valid_targeted_edit | — |
| 401 | a1.1 | keep | unchanged_assertion | a1.1 |
| 401 | a2.1 | delete | no_valid_targeted_edit | — |
| 401 | a3.1 | delete | no_valid_targeted_edit | — |
| 401 | a4.1 | keep | unchanged_assertion | a4.1 |
| 401 | a5.1 | keep | unchanged_assertion | a5.1 |
| 401 | a6.1 | delete | no_valid_targeted_edit | — |
| 401 | a7.1 | rewrite | flagged_terms_only | a7.1 |
| 401 | a7.2 | delete | entity_check_failed_after_edit | — |
| 401 | a8.1 | delete | edited_fact_not_entailed | — |
| 1254 | a1.1 | keep | unchanged_assertion | a1.1 |
| 1254 | a2.1 | rewrite | flagged_terms_only | a2.1 |
| 1254 | a4.1 | keep | unchanged_assertion | a4.1 |
| 1254 | a5.1 | keep | unchanged_assertion | a5.1 |
| 1254 | a5.2 | delete | no_valid_targeted_edit | — |
| 1247 | a1.1 | rewrite | flagged_terms_only | a1.1 |
| 1247 | a2.1 | rewrite | flagged_terms_only | a2.1 |
| 1246 | a3.1 | keep | unchanged_assertion | a3.1 |
| 1246 | a4.1 | delete | no_valid_targeted_edit | — |
| 111 | a1.1 | rewrite | flagged_terms_only | a1.1 |
| 111 | a2.1 | keep | unchanged_assertion | a2.1 |
| 111 | a3.1 | delete | no_valid_targeted_edit | — |
| 211 | a1.1 | keep | unchanged_assertion | a1.1 |
| 211 | a1.2 | keep | unchanged_assertion | a1.2 |
| 211 | a1.3 | keep | unchanged_assertion | a1.3 |
| 211 | a2.1 | keep | unchanged_assertion | a2.1 |
| 211 | a2.2 | keep | unchanged_assertion | a2.2 |
| 211 | a3.1 | keep | unchanged_assertion | a3.1 |
| 211 | a3.2 | rewrite | flagged_terms_only | a3.2 |
| 642 | a1.1 | keep | unchanged_assertion | a1.1 |
| 642 | a2.1 | keep | unchanged_assertion | a2.1 |
| 642 | a2.2 | keep | unchanged_assertion | a2.2 |
| 642 | a4.1 | keep | unchanged_assertion | a4.1 |
| 642 | a6.1 | delete | edited_fact_not_entailed | — |
| 642 | a7.1 | delete | edited_fact_not_entailed | — |
| 703 | a1.1 | keep | unchanged_assertion | a1.1 |
| 703 | a2.1 | delete | no_valid_targeted_edit | — |
| 408 | a1.1 | keep | unchanged_assertion | a1.1 |
| 408 | a1.2 | keep | unchanged_assertion | a1.2 |
| 408 | a2.1 | keep | unchanged_assertion | a2.1 |
| 408 | a2.2 | keep | unchanged_assertion | a2.2 |
| 408 | a2.3 | keep | unchanged_assertion | a2.3 |
| 408 | a3.1 | rewrite | flagged_terms_only | a3.1 |
| 871 | a1.1 | keep | unchanged_assertion | a1.1 |
| 871 | a2.1 | keep | unchanged_assertion | a2.1 |
| 871 | a3.1 | keep | unchanged_assertion | a3.1 |
| 871 | a4.1 | delete | no_valid_targeted_edit | — |
| 530 | a1.1 | rewrite | flagged_terms_only | a1.1 |
| 530 | a2.1 | rewrite | flagged_terms_only | a2.1 |
| 1191 | a1.1 | keep | unchanged_assertion | a1.1 |
| 1191 | a1.2 | keep | unchanged_assertion | a1.2 |
| 1191 | a2.1 | keep | unchanged_assertion | a2.1 |
| 1191 | a3.1 | keep | unchanged_assertion | a3.1 |
| 1191 | a3.2 | delete | edited_fact_not_entailed | — |
| 1062 | a1.1 | keep | unchanged_assertion | a1.1 |
| 1062 | a2.1 | keep | unchanged_assertion | a2.1 |

## 诊断轨迹逐断言判定

v4 只在保留明确父编号时对齐。v4 其余判定以公开报告的总数为准。

| trajectory_id | 父编号 | v3 | v4 | v3.1 |
|---|---|---|---|---|
| 254__rep3 | a1.2 | supported | — | — |
| 254__rep3 | a2.1 | supported | — | supported |
| 254__rep3 | a3.1 | supported | — | supported |
| 254__rep3 | a3.2 | supported | — | — |
| 254__rep3 | a4.2 | supported | — | supported |
| 254__rep3 | a5.1 | supported | — | supported |
| 254__rep3 | a5.2 | supported | — | — |
| 254__rep3 | a6.1 | supported | — | supported |
| 254__rep5 | a1.2 | supported | — | — |
| 254__rep5 | a2.1 | supported | — | supported |
| 254__rep5 | a3.1 | supported | — | supported |
| 254__rep5 | a3.2 | supported | — | — |
| 254__rep5 | a4.2 | supported | — | supported |
| 254__rep5 | a5.1 | supported | — | supported |
| 254__rep5 | a5.2 | supported | — | — |
| 254__rep5 | a6.1 | supported | — | supported |
| 590__rep6 | a1.1 | supported | — | supported |
| 590__rep6 | a2.1 | supported | — | supported |
| 590__rep6 | a3.1 | partial | — | partial |
| 590__rep6 | a4.1 | supported | — | supported |
| 590__rep6 | a5.1 | supported | — | supported |
| 590__rep6 | a6.1 | unknown | unknown | unknown |
| 590__rep6 | a7.1 | unknown | — | unknown |
| 229__rep2 | a1.1 | supported | — | supported |
| 229__rep2 | a2.1 | supported | — | — |
| 229__rep2 | a3.1 | unknown | — | — |
| 229__rep2 | a4.1 | supported | — | — |
| 229__rep2 | a5.1 | supported | — | supported |
| 1065__rep5 | a1.1 | unknown | — | — |
| 1065__rep5 | a1.2 | unknown | — | unknown |
| 1065__rep5 | a1.3 | unknown | — | unknown |
| 1065__rep5 | a2.1 | unknown | — | — |
| 1065__rep5 | a3.1 | unknown | — | unknown |
| 1065__rep5 | a3.2 | unknown | — | — |
| 1065__rep5 | a3.3 | unknown | — | unknown |
| 1065__rep5 | a4.1 | unknown | — | — |
| 97__rep5 | a1.1 | supported | — | — |
| 97__rep5 | a1.2 | supported | — | supported |
| 97__rep5 | a2.1 | supported | — | supported |
| 97__rep5 | a3.1 | supported | — | supported |
| 97__rep5 | a4.1 | unknown | — | unknown |
| 925__rep8 | a1.1 | supported | — | supported |
| 925__rep8 | a2.1 | unknown | — | — |
| 925__rep8 | a3.1 | partial | — | — |
| 925__rep8 | a3.2 | unknown | — | — |
| 925__rep8 | a3.3 | partial | — | — |
| 925__rep8 | a4.1 | supported | — | — |
| 925__rep8 | a4.2 | supported | — | supported |
| 1133__rep2 | a1.1 | supported | — | supported |
| 1133__rep2 | a1.2 | supported | — | supported |
| 1133__rep2 | a2.1 | partial | — | supported |
| 1133__rep2 | a2.2 | supported | — | supported |
| 1133__rep2 | a2.3 | unknown | — | unknown |
| 408__rep7 | a1.1 | unknown | — | supported |
| 408__rep7 | a1.2 | supported | — | supported |
| 408__rep7 | a2.1 | supported | — | supported |
| 408__rep7 | a2.2 | supported | — | supported |
| 408__rep7 | a2.3 | unknown | — | unknown |
| 408__rep7 | a3.1 | partial | — | partial |
| 871__rep1 | a1.1 | unknown | — | unknown |
| 871__rep1 | a2.1 | unknown | — | unknown |
| 871__rep1 | a3.1 | unknown | — | unknown |
| 871__rep1 | a4.1 | unknown | — | — |

## Judge supported（20/29）

- trajectory_id 1133__rep2 / unit_id 1 / 断言 a2.2 / query_id 1133
  - 题面前 30 词 <code>An internationally celebrated African comedian was born in the early 1980s. His career began in his late teens, and his first television appearance was a talk show in the early</code>
  - 断言 <code>Lazola Gola studied at the University of Witswatersrand for a BCom degree.</code>
  - Judge supported / <code>The passage explicitly says he did not finish his BCom degree at the University of the Witwatersrand, indicating he studied there for that degree.</code>
  - c2.s13 <code>Gola, who did not finish his BCom degree in business management at the University of the Witwatersrand because he was focusing on his career in comedy, won the YFM Comedy Showdown in 2007.</code>
  - 相关片段 c2 <code>… a day when he will perform alongside his famous brother on one stage. He explains that they have worked together in the Late Night News comedy television show as a writer. He also worked as a writer on Kagiso Lediga&#x27;s Bantu Hour.<br><br>Gola, who did not finish his BCom degree in business management at the University of the Witwatersrand because he was focusing on his career in comedy, won the YFM Comedy Showdown in 2007.<br><br>He started doing comedy in Cape Town after watching Loyiso and other comedians performing at Cape Comedy Collective. The comedian had his first show in high school and has been doing it ever since. He has performed at Tanz Café in Bedfordview, …</code>
- trajectory_id 590__rep6 / unit_id 3 / 断言 a4.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>Quintin Hogg entered Eton in 1858.</code>
  - Judge supported / <code>Passage records Quintin entered Eton in 1858.</code>
  - c12.s11 <code>After attending preparatory schools, Quintin entered Mr. Joynes&#x27; house at Eton in 1858, and there took a prominent part in athletics, especially in association football, which was then a recent development.</code>
  - 相关片段 c12 <code>… Samuel Swinton, of the Indian civil service, was born on 14 Feb. 1845 in Grosvenor Street, London. Sir James MacNaghten McGarel Hogg, first Baron Magheramorne [q. v.], was his eldest brother; four other brothers were in the service of the Indian government. After attending preparatory schools, Quintin entered Mr. Joynes&#x27; house at Eton in 1858, and there took a prominent part in athletics, especially in association football, which was then a recent development. He long maintained an active interest in the game, playing in some early international matches. While at Eton, too, he showed strong religious leanings, which coloured his whole life (Story of Peter, p. 44). In 1863 he left Eton for the office …</code>
- trajectory_id 590__rep6 / unit_id 2 / 断言 a5.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>Quintin Hogg married Alice Anna Graham on 16 May 1871.</code>
  - Judge supported / <code>Spouse line gives marriage to Alice Anna Graham on 16 May 1871.</code>
  - c7.s12 <code>spouse: Alice Anna Graham (m. 16 May 1871)</code>
  - 相关片段 c7 <code>… (merchant) - Wikipedia<br>author: Authority control databases International ISNI VIAF FAST WorldCat National United States Other SNAC<br>date: 2002-09-01<br>---<br>name: Quintin Hogg<br>birth_date: 14 February 1845<br>birth_place: London, England<br>death_date: 17 January 1903<br>nationality: British<br>father: Sir James Hogg, 1st Baronet<br>spouse: Alice Anna Graham (m. 16 May 1871)<br>children: 5, Douglas Hogg, 1st Viscount HailshamElsie Florence HoggIan GrahamEthel Mary HoggMalcolm Nicholson Hogg<br>relatives: James McGarel-Hogg, 1st Baron Magheramorne (brother)<br>education: Eton College<br>occupation: Tea merchant<br>known_for: Royal Polytechnic institution<br>module: 1865–71 Wanderers FC 31 1874–76 Old Etonians 1870-1872 Scotland<br><br>embed: …</code>
- trajectory_id 254__rep3 / unit_id 5 / 断言 a6.1 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 断言 <code>The Bangles’ third studio album “Everything” was released on 18 October 1988.</code>
  - Judge supported / <code>The passage lists the release date (18 October 1988) and identifies &quot;Everything&quot; as the Bangles&#x27; third studio album.</code>
  - c21.s10 <code>released: 18 October 1988</code>
  - c21.s22 <code>Everything is the third studio album by American pop rock band the Bangles.</code>
  - 相关片段 c21 <code>---<br>title: Everything (The Bangles album) - Wikipedia<br>author: Authority control databases MusicBrainz release group<br>date: 2005-09-08<br>---<br>name: Everything<br>type: studio<br>artist: the Bangles<br>cover: [答案实体].jpg<br>released: 18 October 1988<br>recorded: July 1987 – July 1988<br>studio: * Ocean Way (Hollywood), * Studio 55 (Los Angeles)<br>genre: * Pop rock, * jangle pop<br>length: 47:36<br>label: Columbia<br>producer: Davitt Sigerson<br>prev_title: Different Light<br>prev_year: 1986<br>next_title: Greatest Hits<br>next_year: 1990<br>misc: Everything …</code>
- trajectory_id 408__rep7 / unit_id 6 / 断言 a2.1 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 断言 <code>Joey Hess lives in an off‑grid rustic setting.</code>
  - Judge supported / <code>The passage states he lives off‑grid in a solar‑powered cabin, which describes an off‑grid rustic setting.</code>
  - c28.s16 <code>He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary.</code>
  - 相关片段 c28 <code>… the debian-installer, as well as other tools like debconf. He wrote the ikiwiki wiki engine; and co-founded (with me) the Branchable hosting service for ikiwiki. He wrote git-annex, and ran a couple of successful crowdfunding campaigns to work on it full time. He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary. He has retired from Debian.<br><br>The interview was done over email. This is a write-up of the messages into a linear form, to make it easier to read. All questions are by me, all answers by Joey, except in some places edited …</code>
- trajectory_id 254__rep3 / unit_id 3 / 断言 a5.1 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 断言 <code>Patti Poppe earned a bachelor&#x27;s in industrial engineering from Purdue University in 1989.</code>
  - Judge supported / <code>The passage states that Poppe earned a bachelor&#x27;s degree in industrial engineering from Purdue University in 1989.</code>
  - c13.s20 <code>She has bachelor&#x27;s and master&#x27;s degrees in industrial engineering from Purdue University, in 1989 and 1991, and a master&#x27;s degree in management from Stanford University&#x27;s Graduate School of Business in 2005.</code>
  - 相关片段 c13 <code>… Born in 1969, Poppe spent her childhood in Jackson, Michigan. Her mother, Mary Ann Kessler, was a school principal and teacher, while her father, William Kessler, was a nuclear engineer for Consumers Energy. Poppe graduated from Napoleon High School in Jackson County. She has bachelor&#x27;s and master&#x27;s degrees in industrial engineering from Purdue University, in 1989 and 1991, and a master&#x27;s degree in management from Stanford University&#x27;s Graduate School of Business in 2005.<br><br>Career<br><br>GM and DTE Energy<br><br>Starting in 1990 Poppe worked for General Motors for 15 years, holding several positions. In 2005 she joined DTE Energy as a power plant director, then becoming director of energy optimization.<br><br>CMS Energy<br><br>In December 2010 Consumers …</code>
- trajectory_id 254__rep5 / unit_id 2 / 断言 a4.2 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 断言 <code>Bala S. Manian received an Academy of Motion Pictures Arts &amp; Sciences technical award in 1999.</code>
  - Judge supported / <code>Passage c7 states that Manian received an Academy of Motion Pictures Arts &amp; Sciences technical award in 1999.</code>
  - c7.s10 <code>Manian&#x27;s innovative contributions to the film industry were recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999.</code>
  - 相关片段 c7 <code>… laser film reader/writer system. Additionally, in 1983, he co-created a pioneering technology called Industrial Light and Magic, which played a crucial role in the production of numerous blockbuster movies, such as Indiana Jones and the Last Crusade and Return of the Jedi. Manian&#x27;s innovative contributions to the film industry were recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999. Purdue honored Manian with a Distinguished Engineering Alumnus Award in 2000.</code>
- trajectory_id 97__rep5 / unit_id 2 / 断言 a2.1 / query_id 97
  - 题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with</code>
  - 断言 <code>Limoblaze became engaged to his partner in 2021.</code>
  - Judge supported / <code>Passage c9, dated 2021, reports Limoblaze’s engagement and his proposal to his partner.</code>
  - c9.s7 <code>Limoblaze is Engaged!!</code>
  - c9.s10 <code>&quot;Today I asked my best friend to marry me and she said yes,&quot; wrote the talented singer in a dedicated post on Instagram to announce the good news.</code>
  - 相关片段 c9 <code>---<br>title: Wedding Bells: Limoblaze Proposes to His Best Friend, Favour Emma<br>author: Vikoko<br>date: 2021-09-07<br>---<br>Wedding Bells: Limoblaze Proposes to His Best Friend, Favour Emma<br><br>Limoblaze is Engaged!! The multi-award-winning Afrogospel star finally proposes to his long time best friend, Favour Emma, and She said Yes!!<br><br>In a special surprise proposal graced by prominent Nigerian singer turn Pastor Banky W alongside his gorgeous Wife Adesua Etomi, Limoblaze took the next …</code>
- trajectory_id 590__rep6 / unit_id 1 / 断言 a2.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>William Towns completed his education at the Regent Street Polytechnic School of Architecture in London.</code>
  - Judge supported / <code>Passage says he completed his education at the Regent Street Polytechnic School of Architecture.</code>
  - c3.s13 <code>After completing his education at the Regent Street Polytechnic School of Architecture in London, Towns began his career in the automotive industry.</code>
  - 相关片段 c3 <code>… his distinct aesthetic sensibility, and his influence on subsequent generations of car designers.<br><br>​Early Life and Career <br>William Towns was born on July 25, 1936, in England. From an early age, he displayed a passion for drawing and an interest in automobiles. After completing his education at the Regent Street Polytechnic School of Architecture in London, Towns began his career in the automotive industry.<br><br>Towns&#x27; first notable design work was with Rootes Group, where he contributed to the design of the Sunbeam Rapier and Hillman Hunter. However, it was his move to Aston Martin in 1966 that brought him widespread recognition. As the chief designer at …</code>
- trajectory_id 1133__rep2 / unit_id 1 / 断言 a1.2 / query_id 1133
  - 题面前 30 词 <code>An internationally celebrated African comedian was born in the early 1980s. His career began in his late teens, and his first television appearance was a talk show in the early</code>
  - 断言 <code>Lazola Gola is also a comedian.</code>
  - Judge supported / <code>The passage explicitly says Lazola Gola is also a comedian.</code>
  - c1.s9 <code>His younger brother Lazola Gola is also a comedian.</code>
  - 相关片段 c1 <code>… Africans, in the Media &amp; Film category. Men&#x27;s Health describes Gola as having &quot;divisive mass appeal&quot; due to the openly critical nature of his humour, and being &quot;a genuine thinker masquerading as a fool and the reluctant voice of a cynical generation&quot;. His younger brother Lazola Gola is also a comedian.<br><br>His television career began with appearances on SABC 1 in the Phat Joe Live talk show in 2002, and subsequently on the SABC 1 Pure Monate Show sketch comedy series created by comedians David Kau and Kagiso Lediga in 2003.In 2007 he …</code>
- trajectory_id 97__rep5 / unit_id 2 / 断言 a3.1 / query_id 97
  - 题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with</code>
  - 断言 <code>In 2019 Limoblaze won the Best International Act award at the Premier Gospel Awards.</code>
  - Judge supported / <code>Passage c10 clearly says Limoblaze won Best International Act at the Premier Gospel Awards in 2019.</code>
  - c10.s15 <code>In 2019, Limoblaze shocked the UK gospel community by beating the likes of Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle to win Best International Act at the Premier Gospel Awards.</code>
  - 相关片段 c10 <code>… from Lecraes 12 second video response to Limos 2020 Set me free remix challenge submission, the respect is mutual. Limoblaze was featured on Reach Records Summer 2020 Playlist project, so hopefully he wont need to wait much longer for his dream collaboration.<br><br>In 2019, Limoblaze shocked the UK gospel community by beating the likes of Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle to win Best International Act at the Premier Gospel Awards. Speaking about the win he said: I do not look to awards for validation, but it tells me that people are paying attention to me and that my name is in the conversation. The Premier Gospel Awards was a highlight for me …</code>
- trajectory_id 254__rep3 / unit_id 2 / 断言 a4.2 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 断言 <code>Bala S. Manian received an Academy of Motion Pictures Arts &amp; Sciences technical award in 1999.</code>
  - Judge supported / <code>The passage records that Manian received an Academy of Motion Pictures Arts &amp; Sciences technical award in 1999.</code>
  - c7.s10 <code>Manian&#x27;s innovative contributions to the film industry were recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999.</code>
  - 相关片段 c7 <code>… laser film reader/writer system. Additionally, in 1983, he co-created a pioneering technology called Industrial Light and Magic, which played a crucial role in the production of numerous blockbuster movies, such as Indiana Jones and the Last Crusade and Return of the Jedi. Manian&#x27;s innovative contributions to the film industry were recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999. Purdue honored Manian with a Distinguished Engineering Alumnus Award in 2000.</code>
- trajectory_id 254__rep5 / unit_id 6 / 断言 a5.1 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 断言 <code>Patti Poppe earned a bachelor&#x27;s in industrial engineering from Purdue University in 1989.</code>
  - Judge supported / <code>The passage notes that Patti Poppe earned a bachelor&#x27;s degree in industrial engineering from Purdue University in 1989.</code>
  - c30.s20 <code>She has bachelor&#x27;s and master&#x27;s degrees in industrial engineering from Purdue University, in 1989 and 1991, and a master&#x27;s degree in management from Stanford University&#x27;s Graduate School of Business in 2005.</code>
  - 相关片段 c30 <code>… Born in 1969, Poppe spent her childhood in Jackson, Michigan. Her mother, Mary Ann Kessler, was a school principal and teacher, while her father, William Kessler, was a nuclear engineer for Consumers Energy. Poppe graduated from Napoleon High School in Jackson County. She has bachelor&#x27;s and master&#x27;s degrees in industrial engineering from Purdue University, in 1989 and 1991, and a master&#x27;s degree in management from Stanford University&#x27;s Graduate School of Business in 2005.<br><br>Career<br><br>GM and DTE Energy<br><br>Starting in 1990 Poppe worked for General Motors for 15 years, holding several positions. In 2005 she joined DTE Energy as a power plant director, then becoming director of energy optimization.<br><br>CMS Energy<br><br>In December 2010 Consumers …</code>
- trajectory_id 590__rep6 / unit_id 1 / 断言 a1.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>William Towns began his training as a designer at Rootes in 1954.</code>
  - Judge supported / <code>Passage explicitly states Towns began his training at Rootes in 1954.</code>
  - c1.s6 <code>Towns began his training as a designer at Rootes in 1954, where he was mainly involved in the styling of seats and door handles.</code>
  - 相关片段 c1 <code>---<br>title: William Towns<br>date: 2020-06-09<br>---<br>William &quot;Bill&quot; Towns was a British car designer. Towns began his training as a designer at Rootes in 1954, where he was mainly involved in the styling of seats and door handles. Later he was also involved with the styling of their Hillman Hunter.<br><br>Subject ID: 1792<br><br>MoreWilliam &quot;Bill&quot; Towns was a British car designer. Towns began his training as a designer at Rootes in 1954, where he was mainly involved in the styling …</code>
- trajectory_id 254__rep5 / unit_id 7 / 断言 a2.1 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 断言 <code>Elliott Hall of Music is a theater located on the campus of Purdue University.</code>
  - Judge supported / <code>The passage explicitly states that Elliott Hall of Music is a theater located on Purdue University&#x27;s campus.</code>
  - c31.s17 <code>The Elliott Hall of Music is a theater located on the campus of Purdue University in West Lafayette, Indiana.</code>
  - 相关片段 c31 <code>… 712 3rd St.West Lafayette, Indiana 47907<br>coordinates: 40.4279 -86.9149 type:landmark_region:US-IN inline, title<br>type: Indoor theatre<br>broke_ground: October 24, 1938<br>opened: May 3, 1940<br>owner: Purdue University<br>former_names: Purdue Hall of Music (1940-1958)<br>seating_type: Reserved<br>seating_capacity: 6, 005<br>website: Elliott Hall of Music<br><br>The Elliott Hall of Music is a theater located on the campus of Purdue University in West Lafayette, Indiana. With a seating capacity of 6,005, it is one of the largest proscenium theaters in the world, and is 45 seats larger than Radio City Music Hall. The facility is named after Edward C. Elliott (1874–1960), who served as President of Purdue …</code>
- trajectory_id 1133__rep2 / unit_id 1 / 断言 a2.1 / query_id 1133
  - 题面前 30 词 <code>An internationally celebrated African comedian was born in the early 1980s. His career began in his late teens, and his first television appearance was a talk show in the early</code>
  - 断言 <code>Lazola Gola moved to [答案实体] in 2007.</code>
  - Judge supported / <code>The passage explicitly states that Gola moved to [答案实体] in 2007.</code>
  - c2.s21 <code>Gola moved to [答案实体] in 2007 and he has been doing comedy, acting and directing adverts since.</code>
  - 相关片段 c2 <code>… has a reputable profile both locally and internationally - while on the other side the younger brother is less popular.<br><br>Despite being in the industry for 10 years, the funny comedian struggled to score a regular spot at major stand-up comedy festivals. Gola moved to [答案实体] in 2007 and he has been doing comedy, acting and directing adverts since.<br><br>&quot;I am on my own space. I am not competing with anyone. I am competing with myself. It does not bother me that I am not well-known like him.&quot;<br><br>The 36-year-old who performed at the National Arts Festival in Makhanda last week …</code>
- trajectory_id 229__rep2 / unit_id 1 / 断言 a1.1 / query_id 229
  - 题面前 30 词 <code>I am looking for the full name of (Person A) who meets this information:- - (Person A) was elected a fellow of the American Mathematical Society between 2005 and 2020</code>
  - 断言 <code>The mathematician’s full name is [答案实体].</code>
  - Judge supported / <code>The passage explicitly states the full name &quot;[答案实体]&quot; as the mathematician.</code>
  - c9.s6 <code>[答案实体] (6 September 1957) is an American mathematician, specializing in probability theory on graphs, combinatorics, statistical mechanics, ergodic theory and harmonic analysis.</code>
  - 相关片段 c9 <code>---<br>title: Russell Lyons - Wikipedia<br>author: Authority control databases<br>date: 2019-11-26<br>---<br>[答案实体] (6 September 1957) is an American mathematician, specializing in probability theory on graphs, combinatorics, statistical mechanics, ergodic theory and harmonic analysis.<br><br>Education and career<br><br>Lyons graduated with B.A. mathematics in 1979 from Case Western Reserve University, where he became a Putnam Fellow in 1977 and 1978. He received his Ph.D. in 1983 from the University of Michigan with the thesis A Characterization of …</code>
- trajectory_id 408__rep7 / unit_id 2 / 断言 a2.2 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 断言 <code>Joey Hess lives in a solar‑powered cabin.</code>
  - Judge supported / <code>c7.s16 explicitly states he lives in a solar‑powered cabin.</code>
  - c7.s16 <code>He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary.</code>
  - 相关片段 c7 <code>… the debian-installer, as well as other tools like debconf. He wrote the ikiwiki wiki engine; and co-founded (with me) the Branchable hosting service for ikiwiki. He wrote git-annex, and ran a couple of successful crowdfunding campaigns to work on it full time. He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary. He has retired from Debian.<br><br>The interview was done over email. This is a write-up of the messages into a linear form, to make it easier to read. All questions are by me, all answers by Joey, except in some places edited …</code>
- trajectory_id 408__rep7 / unit_id 6 / 断言 a1.1 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 断言 <code>Joey Hess is a software developer.</code>
  - Judge supported / <code>The title line explicitly identifies Joey Hess as a FLOSS developer, which matches the claim that he is a software developer.</code>
  - c26.s2 <code>title: Interviews with FLOSS developers: Joey Hess</code>
  - 相关片段 c26 <code>---<br>title: Interviews with FLOSS developers: Joey Hess<br>author: Zlatan Todoric<br>date: 2015-02-28<br>---<br>Interviews with FLOSS developers: Joey Hess<br><br>Edit: Now translated to Chinese. Thanks zhang wei!<br><br>There is really hardly a better way to open a series of interviewing with developers behind Free Libre Open Source Software project, …</code>
- trajectory_id 254__rep3 / unit_id 6 / 断言 a3.1 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 断言 <code>Purdue University is a public land‑grant research university.</code>
  - Judge supported / <code>The passage explicitly lists Purdue University&#x27;s type as &quot;Public land-grant research university&quot;.</code>
  - c27.s10 <code>type: Public land-grant research university</code>
  - 相关片段 c27 <code>---<br>title: Purdue University - Wikipedia<br>author: Authority control databases<br>date: 2001-08-15<br>---<br>name: Purdue University<br>image_upright: .7<br>founder: John Purdue<br>established: 6 May 1869<br>type: Public land-grant research university<br>accreditation: HLC<br>endowment: $4.1 billion (2023)(system-wide)As of August 19, 2024. A year of record-setting milestones across key indicators at Purdue University August 16, 2024 Purdue University August 19, 2024<br>budget: $2.5 billion (2020–21) Purdue trustees approve university&#x27;s operating budget  May 23, 2018 …</code>

## Judge partial（5/5）

- trajectory_id 590__rep6 / unit_id 13 / 断言 a3.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>Quintin Hogg, the seventh son of Sir James Hogg, 1st Baronet, founded the Regent Street Polytechnic in 1882.</code>
  - Judge partial / <code>The passage confirms Quintin Hogg was the seventh son of Sir James Hogg, but does not mention him founding the Regent Street Polytechnic in 1882.</code>
  - c61.s12 <code>7th son of Sir James Weir Hogg (1790–1876), East India Company chairman and MP and Mary Claudine Swinton, daughter of Samuel Swinton, HEIC Bengal civil service.</code>
  - 相关片段 c61 <code>… Viscount Hailsham (a title he renounced in 1963) and (from 1970 onwards, as a life peer) Baron Hailsham of Marylebone and Lord Chancellor 1970-1974 and 1979-1987. The Tory MP the Rt Hon Douglas Hogg, son of Baron Hailsham, is Quintin Hogg&#x27;s great-grandson.<br><br>7th son of Sir James Weir Hogg (1790–1876), East India Company chairman and MP and Mary Claudine Swinton, daughter of Samuel Swinton, HEIC Bengal civil service. (Hogg&#x27;s eldest brother was James Macnaghten McGarel Hogg, first Baron Magheramorne (1823–1890), civic administrator; 4 other brothers were in Indian government service.)<br><br>1863: left Eton: joined Messrs Thompson, tea merchants, in the City of London.<br><br>1864-1865: by influence of his brother-in-law Charles …</code>
- trajectory_id 408__rep7 / unit_id 6 / 断言 a3.1 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 断言 <code>joeyh’s first computer was an [答案实体].</code>
  - Judge partial / <code>The interview quote shows Joey Hess mentioning an [答案实体], but it does not explicitly state it was his first computer.</code>
  - c26.s19 <code>joeyh: [答案实体] which came with BASIC and a boring word processor and not much else.</code>
  - 相关片段 c26 <code>… just mention few projects that he has been behind - git-annex, ikiwiki, etckeeper, debian installer, parts of dpkg, debhelper, devscripts, taskel. So without further waiting here it is.<br><br>me: Who are you?<br><br>joeyh: I&#x27;m Joey -- <br><br>me: How did you start programming?<br><br>joeyh: [答案实体] which came with BASIC and a boring word processor and not much else. No other friends had one, so the only way to get software was to type in demo programs from manual and then begin to change and write my own. So, the easy way to learn. Also some Logo in school.<br><br>me: How …</code>
- trajectory_id 408__rep7 / unit_id 1 / 断言 a3.1 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 断言 <code>joeyh’s first computer was an [答案实体].</code>
  - Judge partial / <code>c4.s18 shows Joey Hess started programming on an [答案实体], but does not explicitly say it was his first computer.</code>
  - c4.s18 <code>me: How did you start programming?</code>
  - 相关片段 c4 <code>… this isn&#x27;t a book I will just mention few projects that he has been behind - git-annex, ikiwiki, etckeeper, debian installer, parts of dpkg, debhelper, devscripts, taskel. So without further waiting here it is.<br><br>me: Who are you?<br><br>joeyh: I&#x27;m Joey -- <br><br>me: How did you start programming?<br><br>joeyh: [答案实体] which came with BASIC and a boring word processor and not much else. No other friends had one, so the only way to get software was to type in demo programs from manual and then begin to change and …</code>
- trajectory_id 590__rep6 / unit_id 17 / 断言 a3.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>Quintin Hogg, the seventh son of Sir James Hogg, 1st Baronet, founded the Regent Street Polytechnic in 1882.</code>
  - Judge partial / <code>The passage confirms Quintin Hogg was the seventh son of Sir James Hogg, but does not mention him founding the Regent Street Polytechnic in 1882.</code>
  - c81.s12 <code>7th son of Sir James Weir Hogg (1790–1876), East India Company chairman and MP and Mary Claudine Swinton, daughter of Samuel Swinton, HEIC Bengal civil service.</code>
  - 相关片段 c81 <code>… Viscount Hailsham (a title he renounced in 1963) and (from 1970 onwards, as a life peer) Baron Hailsham of Marylebone and Lord Chancellor 1970-1974 and 1979-1987. The Tory MP the Rt Hon Douglas Hogg, son of Baron Hailsham, is Quintin Hogg&#x27;s great-grandson.<br><br>7th son of Sir James Weir Hogg (1790–1876), East India Company chairman and MP and Mary Claudine Swinton, daughter of Samuel Swinton, HEIC Bengal civil service. (Hogg&#x27;s eldest brother was James Macnaghten McGarel Hogg, first Baron Magheramorne (1823–1890), civic administrator; 4 other brothers were in Indian government service.)<br><br>1863: left Eton: joined Messrs Thompson, tea merchants, in the City of London.<br><br>1864-1865: by influence of his brother-in-law Charles …</code>
- trajectory_id 408__rep7 / unit_id 2 / 断言 a2.1 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 断言 <code>Joey Hess lives in an off‑grid rustic setting.</code>
  - Judge partial / <code>c7.s16 confirms Joey Hess lives off‑grid in a solar‑powered cabin, but does not use the phrase “rustic setting.”</code>
  - c7.s16 <code>He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary.</code>
  - 相关片段 c7 <code>… the debian-installer, as well as other tools like debconf. He wrote the ikiwiki wiki engine; and co-founded (with me) the Branchable hosting service for ikiwiki. He wrote git-annex, and ran a couple of successful crowdfunding campaigns to work on it full time. He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary. He has retired from Debian.<br><br>The interview was done over email. This is a write-up of the messages into a linear form, to make it easier to read. All questions are by me, all answers by Joey, except in some places edited …</code>

## Judge rule_only（1/1）

- trajectory_id 408__rep7 / unit_id 1 / 断言 a3.1 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 断言 <code>joeyh’s first computer was an [答案实体].</code>
  - Judge partial / <code>c4.s18 shows Joey Hess started programming on an [答案实体], but does not explicitly say it was his first computer.</code>
  - c4.s18 <code>me: How did you start programming?</code>
  - 相关片段 c4 <code>… this isn&#x27;t a book I will just mention few projects that he has been behind - git-annex, ikiwiki, etckeeper, debian installer, parts of dpkg, debhelper, devscripts, taskel. So without further waiting here it is.<br><br>me: Who are you?<br><br>joeyh: I&#x27;m Joey -- <br><br>me: How did you start programming?<br><br>joeyh: [答案实体] which came with BASIC and a boring word processor and not much else. No other friends had one, so the only way to get software was to type in demo programs from manual and then begin to change and …</code>

## Judge unknown（10/62）

- trajectory_id 590__rep6 / unit_id 1 / 断言 a7.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>[答案实体] sits in an elevated position above the River Tay.</code>
  - Judge unknown / <code>No passage contains information about [答案实体]’s location relative to the River Tay.</code>
  - unit_id 为分块 1 的起点。
- trajectory_id 590__rep6 / unit_id 6 / 断言 a1.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>William Towns began his training as a designer at Rootes in 1954.</code>
  - Judge unknown / <code>No passage mentions William Towns or his training at Rootes in 1954.</code>
  - unit_id 为分块 2 的起点。
- trajectory_id 254__rep5 / unit_id 1 / 断言 a6.1 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 断言 <code>The Bangles’ third studio album “Everything” was released on 18 October 1988.</code>
  - Judge unknown / <code>No passage provides information about the Bangles&#x27; album &quot;Everything&quot; or its release date.</code>
  - unit_id 为分块 1 的起点。
- trajectory_id 254__rep5 / unit_id 1 / 断言 a2.1 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 断言 <code>Elliott Hall of Music is a theater located on the campus of Purdue University.</code>
  - Judge unknown / <code>No passage mentions Elliott Hall of Music or its location.</code>
  - unit_id 为分块 1 的起点。
- trajectory_id 408__rep7 / unit_id 6 / 断言 a2.3 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 断言 <code>Joey Hess lives in a “hole in the map”.</code>
  - Judge unknown / <code>No passage contains the phrase “hole in the map” describing his residence.</code>
  - unit_id 为分块 2 的起点。
- trajectory_id 590__rep6 / unit_id 11 / 断言 a1.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>William Towns began his training as a designer at Rootes in 1954.</code>
  - Judge unknown / <code>No passage mentions William Towns or his training at Rootes.</code>
  - unit_id 为分块 3 的起点。
- trajectory_id 590__rep6 / unit_id 6 / 断言 a2.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>William Towns completed his education at the Regent Street Polytechnic School of Architecture in London.</code>
  - Judge unknown / <code>No passage provides information about William Towns&#x27; education at the Regent Street Polytechnic School of Architecture.</code>
  - unit_id 为分块 2 的起点。
- trajectory_id 1065__rep5 / unit_id 11 / 断言 a1.3 / query_id 1065
  - 题面前 30 词 <code>In a newsletter published in 2023, a special feature article is dedicated to a type of moss that has a yellow-green color, grows relatively low to the ground, and had</code>
  - 断言 <code>[答案实体] has a prostrate, ground‑hugging (low‑growing) habit.</code>
  - Judge unknown / <code>No passage provides information on the growth habit of [答案实体].</code>
  - unit_id 为分块 3 的起点。
- trajectory_id 590__rep6 / unit_id 6 / 断言 a6.1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>William Graham rented the castle in the 1860s.</code>
  - Judge unknown / <code>The passages about William Graham do not mention him renting any castle in the 1860s.</code>
  - unit_id 为分块 2 的起点。
- trajectory_id 1065__rep5 / unit_id 11 / 断言 a1.2 / query_id 1065
  - 题面前 30 词 <code>In a newsletter published in 2023, a special feature article is dedicated to a type of moss that has a yellow-green color, grows relatively low to the ground, and had</code>
  - 断言 <code>[答案实体] is described as yellow‑green in colour.</code>
  - Judge unknown / <code>No passage mentions [答案实体] or its colour.</code>
  - unit_id 为分块 3 的起点。
