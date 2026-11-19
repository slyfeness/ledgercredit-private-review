# M2 Judge 核验包

V1 引用编号标识工具返回，V2/V3 编号标识单个可见片段。各条示例只展示附近原文。
原文没有词面交集时展示片段开头。此包用于核验语义，保留程序判定的边界。

## A 摘录校验分类

### A1 命中返回元数据


### A2 反转义或统一 Unicode/引号后匹配


### A3 跨片段拼接


### A4 在别的引用块中逐字匹配

- ID 408__rep7 / unit 缺失 / 断言 a3 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 引用 24061，分类 A4
  - Judge 摘录 <code>Atari 130XE which came with BASIC and a boring word processor and not much else.</code>
  - 引用片段 <code>（无有效引用片段）</code>
  - 匹配的另一个引用 1 / unit 1 <code>… mention few projects that he has been behind - git-annex, ikiwiki, etckeeper, debian installer, parts of dpkg, debhelper, devscripts, taskel. So without further waiting here it is.<br><br>me: Who are you?<br><br>joeyh: I&#x27;m Joey -- <br><br>me: How did you start programming?<br><br>joeyh: Atari 130XE which came with BASIC and a boring word processor and not much else. No other friends had one, so the only way to get software was to type in demo programs from manual and then begin to change and write my own. So, the easy way to learn. Also some Logo in school.<br><br>me: How …</code>
- ID 590__rep6 / unit 3 / 断言 a2 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 引用 3，分类 A4
  - Judge 摘录 <code>After completing his education at the Regent Street Polytechnic School of Architecture in London, Towns began his career in the automotive industry.</code>
  - 引用片段 <code>… at Eton College, where he was known as &quot;Piggy Hogg&quot;. Hogg was a keen and accomplished sportsman, and along with other Etonians he was a pioneer of Association Football. Whilst at Eton, he won the Eton Fives, was keeper of fives and in the shooting XI, and was a member of the Wall and Field football XIs. He showed strong religious convictions and held prayer meetings; he was also a prominent rifle volunteer.<br><br>He</code>
  - 匹配的另一个引用 1 / unit 1 <code>… his distinct aesthetic sensibility, and his influence on subsequent generations of car designers.<br><br>​Early Life and Career <br>William Towns was born on July 25, 1936, in England. From an early age, he displayed a passion for drawing and an interest in automobiles. After completing his education at the Regent Street Polytechnic School of Architecture in London, Towns began his career in the automotive industry.<br><br>Towns&#x27; first notable design work was with Rootes Group, where he contributed to the design of the Sunbeam Rapier and Hillman Hunter. However, it was his move to Aston Martin in 1966 that brought him widespread recognition. As the chief designer at …</code>
- ID 408__rep7 / unit 缺失 / 断言 a1 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 引用 24061，分类 A4
  - Judge 摘录 <code>A hacker from cabin. If you really need to have a picture of true hacker, then Joey is the one.</code>
  - 引用片段 <code>（无有效引用片段）</code>
  - 匹配的另一个引用 1 / unit 1 <code>… Hess. To write his contributions to Free software ecosystem, especially in Debian, would be a book by itself. His impact exceeds even his projects - people literally follow his blog posts to see what he is doing and how is he living. A hacker from cabin. If you really need to have a picture of true hacker, then Joey is the one. As this isn&#x27;t a book I will just mention few projects that he has been behind - git-annex, ikiwiki, etckeeper, debian installer, parts of dpkg, debhelper, devscripts, taskel. So without further waiting here it is.<br><br>me: Who are you?<br><br>joeyh: I&#x27;m Joey …</code>

### A5 当前及其他片段均无逐字匹配

- ID 408__rep7 / unit 1 / 断言 a1 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 引用 1，分类 A5
  - Judge 摘录 <code>Joey Hess has designed, built and tested an off‑grid, solar powered fridge, with no battery bank.</code>
  - 引用片段 <code>---<br>title: Off-Grid, Solar-Powered, Zero-Battery Refrigerator<br>date: 2019-09-01<br>---<br>Joey Hess has designed, built and tested an off-grid, solar powered fridge, with no battery bank. Using an inexpensive chest freezer with a few modifications, the fridge retains cold overnight and through rainy periods. The set-up consists of a standard chest freezer, an added thermal mass, an inverter, and computer …</code>
- ID 254__rep3 / unit 4 / 断言 a1 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 引用 4，分类 A5
  - Judge 摘录 <code>The Bangles Setlist at Elliott Hall of Music, West Lafayette, IN, USA ... 1989</code>
  - 引用片段 <code>---<br>title: The Bangles Setlist at Elliott Hall of Music, West Lafayette, IN, USA<br>date: 2017-02-01<br>---<br>Apr<br><br>10<br><br>1989<br><br>Sorry, there are no songs in this setlist yet, but ...<br><br>If you were there then<br><br>add whatever song you remember!<br><br>And you might also get help in the<br><br>setlist request forum<br><br>Edits and Comments<br><br>2 …</code>
- ID 254__rep5 / unit 9 / 断言 a6 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 引用 9，分类 A5
  - Judge 摘录 <code>Everything … released: 18 October 1988 … Everything is the third studio album by American pop rock band the Bangles.</code>
  - 引用片段 <code>… length: 47:36<br>label: Columbia<br>producer: Davitt Sigerson<br>prev_title: Different Light<br>prev_year: 1986<br>next_title: Greatest Hits<br>next_year: 1990<br>misc: Everything studio In Your Room October 1988 Eternal Flame January 23, 1989 Be with You April 1989 I&#x27;ll Set You Free October 1989 (UK)<br><br>Everything is the third studio album by American pop rock band the Bangles. It was released on October 18, 1988 through Columbia Records. Just like its predecessor, Everything produced a US Top 5 hit (&quot;In Your Room&quot;), and a number one single, &quot;Eternal Flame,&quot; which became a chart-topper in almost every major country around the …</code>

### A6 超长或有原文证实的截省

- ID 254__rep3 / unit 6 / 断言 a3 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 引用 6，分类 A6
  - Judge 摘录 <code>type: Public land-grant research university ... established: 6 May 1869</code>
  - 引用片段 <code>---<br>title: Purdue University - Wikipedia<br>author: Authority control databases<br>date: 2001-08-15<br>---<br>name: Purdue University<br>image_upright: .7<br>founder: John Purdue<br>established: 6 May 1869<br>type: Public land-grant research university<br>accreditation: HLC<br>endowment: $4.1 billion (2023)(system-wide)As of August 19, 2024. A year of record-setting milestones across key indicators at Purdue University August 16, 2024 Purdue University August 19, 2024<br>budget: $2.5 billion (2020–21) Purdue trustees approve university&#x27;s operating budget  May 23, 2018 …</code>
- ID 254__rep5 / unit 2 / 断言 a4 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 引用 2，分类 A6
  - Judge 摘录 <code>Bala S. Manian earned a PhD in engineering optics in 1971. … recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999.</code>
  - 引用片段 <code>… co-created a pioneering technology called Industrial Light and Magic, which played a crucial role in the production of numerous blockbuster movies, such as Indiana Jones and the Last Crusade and Return of the Jedi. Manian&#x27;s innovative contributions to the film industry were recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999. Purdue honored Manian with a Distinguished Engineering Alumnus Award in 2000.</code>
- ID 254__rep3 / unit 2 / 断言 a4 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 引用 2，分类 A6
  - Judge 摘录 <code>Bala S. Manian earned a PhD in engineering optics in 1971... recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999.</code>
  - 引用片段 <code>… co-created a pioneering technology called Industrial Light and Magic, which played a crucial role in the production of numerous blockbuster movies, such as Indiana Jones and the Last Crusade and Return of the Jedi. Manian&#x27;s innovative contributions to the film industry were recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999. Purdue honored Manian with a Distinguished Engineering Alumnus Award in 2000.</code>

### A7 缺摘录或响应不完整


### A8 通过原始校验

- ID 97__rep5 / unit 1 / 断言 a1 / query_id 97
  - 题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with</code>
  - 引用 1，分类 A8
  - Judge 摘录 <code>Omo I have a Bsc in Biochemistry and a master&#x27;s in Business Management from the University of Hull England.</code>
  - 引用片段 <code>… you Jesus,&quot; excited Limoblaze captioned as he shares lovely photos from the graduation ceremony with his wife and friends.<br><br>View this post on Instagram<br><br>Before now, the reach records artist had shared a tweet in December listing all his academic achievements. &quot;Omo I have a Bsc in Biochemistry and a master&#x27;s in Business Management from the University of Hull England. I have a diploma in Business management too and Prince2 certification in project management.&quot; Limo wrote on twitter.<br><br>Recall December also witnessed the release of his latest project, Sunday In Lagos, and the announcement of his signing to US-based label, Reach Records. …</code>
- ID 97__rep5 / unit 2 / 断言 a2 / query_id 97
  - 题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with</code>
  - 引用 2，分类 A8
  - Judge 摘录 <code>Limoblaze is Engaged!! The multi-award-winning Afrogospel star finally proposes to his long time best friend, Favour Emma, and She said Yes!!</code>
  - 引用片段 <code>---<br>title: Wedding Bells: Limoblaze Proposes to His Best Friend, Favour Emma<br>author: Vikoko<br>date: 2021-09-07<br>---<br>Wedding Bells: Limoblaze Proposes to His Best Friend, Favour Emma<br><br>Limoblaze is Engaged!! The multi-award-winning Afrogospel star finally proposes to his long time best friend, Favour Emma, and She said Yes!!<br><br>In a special surprise proposal graced by prominent Nigerian singer turn Pastor Banky W alongside his gorgeous Wife Adesua Etomi, Limoblaze took the next leap of faith to quit bachelorhood.<br><br>&quot;Today I asked my best friend to marry me and she said …</code>
- ID 590__rep6 / unit 3 / 断言 a4 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 引用 3，分类 A8
  - Judge 摘录 <code>After attending preparatory schools, Quintin entered Mr. Joynes&#x27; house at Eton in 1858</code>
  - 引用片段 <code>… Samuel Swinton, of the Indian civil service, was born on 14 Feb. 1845 in Grosvenor Street, London. Sir James MacNaghten McGarel Hogg, first Baron Magheramorne [q. v.], was his eldest brother; four other brothers were in the service of the Indian government. After attending preparatory schools, Quintin entered Mr. Joynes&#x27; house at Eton in 1858, and there took a prominent part in athletics, especially in association football, which was then a recent development. He long maintained an active interest in the game, playing in some early international matches. While at Eton, too, he showed strong religious …</code>

## B 仅规则支持

- ID 229__rep2 / unit 5 / 断言 a4 / query_id 229
  - 题面前 30 词 <code>I am looking for the full name of (Person A) who meets this information:- - (Person A) was elected a fellow of the American Mathematical Society between 2005 and 2020</code>
  - 冻结断言 <code>Between 1990 and 2005 he co‑authored a research paper with Robin Pemantle and Yuval Peres (the 2004 paper “Conceptual Proofs of L log L Criteria”).</code>
  - 规则命中片段 49，V1 引用 10，token 偏移 27628 <code>---<br>title: Title: Conceptual Proofs of L log L Criteria<br>author: Authors Russell Lyons; Robin Pemantle; Yuval Peres<br>date: 2004-04-05<br>---<br>Mathematics &gt; Probability<br><br>[Submitted on 5 Apr 2004]<br><br>Title:Conceptual Proofs of L log L Criteria<br><br>View PDFAbstract: The Kesten-Stigum Theorem is a fundamental criterion for the rate of growth of a supercritical branching process, showing that an L log L condition is decisive. In critical and subcritical cases, results of Kolmogorov and later authors give the rate …</code>
  - V1 supported / 引用 10 / ['A5'] / <code>Authors Russell Lyons; Robin Pemantle; Yuval Peres ... Date: 2004-04-05</code>
  - V2 块 0 / supported / 校验后支持 unit None / 引用 49 / <code>Authors Russell Lyons; Robin Pemantle; Yuval Peres ... date: 2004-04-05 ... Title: Conceptual Proofs of L log L Criteria</code>
  - V3 块 0 / supported / 校验后支持 unit None / 引用 49 / <code>Title: Conceptual Proofs of L log L Criteria ... Authors Russell Lyons; Robin Pemantle; Yuval Peres ... Date: 2004-04-05</code>
  - V3 块 1 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
- ID 590__rep6 / unit 3 / 断言 a3 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 冻结断言 <code>Quintin Hogg, the seventh son of Sir James Weir Hogg, founded the Regent Street Polytechnic in 1882.</code>
  - 规则命中片段 12，V1 引用 3，token 偏移 6517 <code>---<br>title: Dictionary of National Biography, 1912 supplement/Hogg, Quintin<br>author: Authors<br>date: 2021-01-01<br>---<br>Dictionary of National Biography, 1912 supplement/Hogg, Quintin<br><br>HOGG, QUINTIN (1846–1903), philanthropist, fourteenth child and seventh son of Sir James Weir Hogg [q. v.] and Mary Claudine, daughter of Samuel Swinton, of the Indian civil service, was born on 14 Feb. 1845 in Grosvenor Street, London. Sir James MacNaghten McGarel Hogg, first Baron Magheramorne [q. v.], was his eldest brother; four other brothers were in the service of the Indian government. After attending preparatory schools, Quintin entered Mr. Joynes&#x27; house at Eton in 1858, and there took a prominent part in athletics, especially …</code>
  - V1 partial / 引用 3 / ['A5'] / <code>HOGG, QUINTIN (1846–1903), philanthropist, fourth‑teenth child and seventh son of Sir James Weir Hogg</code>
  - V2 块 0 / partial / 校验后支持 unit None / 引用 12 / <code>HOGG, QUINTIN (1846–1903), philanthropist, fourthteenth child and seventh son of Sir James Weir Hogg ...</code>
  - V3 块 0 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
  - V3 块 1 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
  - V3 块 2 / partial / 校验后支持 unit None / 引用 61 / <code>7th son of Sir James Weir Hogg (1790–1876), East India Company chairman and MP and Mary Claudine Swinton.</code>
  - V3 块 3 / partial / 校验后支持 unit None / 引用 81 / <code>7th son of Sir James Weir Hogg (1790–1876), East India Company chairman and MP.</code>
- ID 254__rep3 / unit 6 / 断言 a3 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 冻结断言 <code>Purdue University is a public land‑grant research university established on 6 May 1869 (second half of the 1800s).</code>
  - 规则命中片段 27，V1 引用 6，token 偏移 14588 <code>---<br>title: Purdue University - Wikipedia<br>author: Authority control databases<br>date: 2001-08-15<br>---<br>name: Purdue University<br>image_upright: .7<br>founder: John Purdue<br>established: 6 May 1869<br>type: Public land-grant research university<br>accreditation: HLC<br>endowment: $4.1 billion (2023)(system-wide)As of August 19, 2024. A year of record-setting milestones across key indicators at Purdue University August 16, 2024 Purdue University August 19, 2024<br>budget: $2.5 billion (2020–21) Purdue trustees approve university&#x27;s operating budget  May 23, 2018 May 12, 2018 live<br>president: Mung …</code>
  - V1 supported / 引用 6 / ['A6'] / <code>type: Public land-grant research university ... established: 6 May 1869</code>
  - V2 块 0 / supported / 校验后支持 unit None / 引用 27 / <code>type: Public land‑grant research university ... established: 6 May 1869</code>
  - V3 块 0 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
  - V3 块 1 / supported / 校验后支持 unit 6 / 引用 27 / <code>established: 6 May 1869<br>type: Public land-grant research university</code>
- ID 254__rep5 / unit 3 / 断言 a3 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 冻结断言 <code>Purdue University is a public land‑grant research university established on 6 May 1869 (second half of the 1800s).</code>
  - 规则命中片段 11，V1 引用 3，token 偏移 6060 <code>---<br>title: Purdue University - Wikipedia<br>author: Authority control databases<br>date: 2001-08-15<br>---<br>name: Purdue University<br>image_upright: .7<br>founder: John Purdue<br>established: 6 May 1869<br>type: Public land-grant research university<br>accreditation: HLC<br>endowment: $4.1 billion (2023)(system-wide)As of August 19, 2024. A year of record-setting milestones across key indicators at Purdue University August 16, 2024 Purdue University August 19, 2024<br>budget: $2.5 billion (2020–21) Purdue trustees approve university&#x27;s operating budget  May 23, 2018 May 12, 2018 live<br>president: Mung …</code>
  - V1 supported / 引用 3 / ['A5'] / <code>name: Purdue University … established: 6 May 1869 … type: Public land‑grant research university</code>
  - V2 块 0 / supported / 校验后支持 unit None / 引用 11 / <code>type: Public land-grant research university ... established: 6 May 1869</code>
  - V3 块 0 / supported / 校验后支持 unit 3 / 引用 11 / <code>established: 6 May 1869<br>type: Public land-grant research university</code>
  - V3 块 1 / supported / 校验后支持 unit 7 / 引用 35 / <code>established: 6 May 1869<br>type: Public land-grant research university</code>
- ID 408__rep7 / unit 1 / 断言 a3 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 冻结断言 <code>Joey Hess’s first computer, purchased jointly with his father in the 1980s, was an Atari 130XE.</code>
  - 规则命中片段 4，V1 引用 1，token 偏移 2058 <code>… living. A hacker from cabin. If you really need to have a picture of true hacker, then Joey is the one. As this isn&#x27;t a book I will just mention few projects that he has been behind - git-annex, ikiwiki, etckeeper, debian installer, parts of dpkg, debhelper, devscripts, taskel. So without further waiting here it is.<br><br>me: Who are you?<br><br>joeyh: I&#x27;m Joey -- <br><br>me: How did you start programming?<br><br>joeyh: Atari 130XE which came with BASIC and a boring word processor and not much else. No other friends had one, so the only way to get software was to type in demo programs from manual and then begin to change and write my own. So, the easy way to …</code>
  - V1 partial / 引用 24061 / ['A4'] / <code>Atari 130XE which came with BASIC and a boring word processor and not much else.</code>
  - V2 块 0 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
  - V3 块 0 / partial / 校验后支持 unit None / 引用 4 / <code>Atari 130XE which came with BASIC and a boring word processor and not much else.</code>
  - V3 块 1 / partial / 校验后支持 unit None / 引用 26 / <code>Atari 130XE which came with BASIC and a boring word processor and not much else.</code>
- ID 590__rep6 / unit 1 / 断言 a2 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 冻结断言 <code>William Towns completed his education at the Regent Street Polytechnic School of Architecture in London.</code>
  - 规则命中片段 3，V1 引用 1，token 偏移 1423 <code>… legacy of William Towns, highlighting his groundbreaking contributions to automotive design, his distinct aesthetic sensibility, and his influence on subsequent generations of car designers.<br><br>​Early Life and Career <br>William Towns was born on July 25, 1936, in England. From an early age, he displayed a passion for drawing and an interest in automobiles. After completing his education at the Regent Street Polytechnic School of Architecture in London, Towns began his career in the automotive industry.<br><br>Towns&#x27; first notable design work was with Rootes Group, where he contributed to the design of the Sunbeam Rapier and Hillman Hunter. However, it was his move to Aston Martin in 1966 that brought him widespread recognition. As the chief designer at Aston Martin, Towns …</code>
  - V1 supported / 引用 3 / ['A4'] / <code>After completing his education at the Regent Street Polytechnic School of Architecture in London, Towns began his career in the automotive industry.</code>
  - V2 块 0 / supported / 校验后支持 unit 1 / 引用 3 / <code>After completing his education at the Regent Street Polytechnic School of Architecture in London, Towns began his career in the automotive industry.</code>
  - V3 块 0 / supported / 校验后支持 unit 1 / 引用 3 / <code>After completing his education at the Regent Street Polytechnic School of Architecture in London, Towns began his career in the automotive industry.</code>
  - V3 块 1 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
  - V3 块 2 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
  - V3 块 3 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
- ID 254__rep3 / unit 2 / 断言 a4 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 冻结断言 <code>Bala S. Manian earned a PhD in engineering optics in 1971 at Purdue University and received an Academy of Motion Pictures Arts &amp; Sciences technical award in 1999.</code>
  - 规则命中片段 7，V1 引用 2，token 偏移 4099 <code>---<br>title: Academy Award winner - 150th Celebration<br>date: 2024-09-21<br>---<br>Academy Award winner<br><br>Bala S. Manian earned a PhD in engineering optics in 1971. He pursued a remarkable entrepreneurial journey in Silicon Valley, where he founded several groundbreaking medical technology companies, including ReaMetrix, Digital Optics Corporation, and Quantum Dot Corporation. One of Manian&#x27;s notable achievements was founding Digital Optics, which developed the first three-color laser film reader/writer system. Additionally, in 1983, he co-created a pioneering technology called …</code>
  - V1 supported / 引用 2 / ['A6'] / <code>Bala S. Manian earned a PhD in engineering optics in 1971... recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999.</code>
  - V2 块 0 / supported / 校验后支持 unit None / 引用 7 / <code>Bala S. Manian earned a PhD in engineering optics in 1971. ... Academy of Motion Pictures Arts &amp; Sciences technical award ... 1999.</code>
  - V3 块 0 / partial / 校验后支持 unit None / 引用 7 / <code>Bala S. Manian earned a PhD in engineering optics in 1971... technical award for special effects advances in 1999.</code>
  - V3 块 1 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
- ID 254__rep3 / unit 5 / 断言 a6 / query_id 254
  - 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>
  - 冻结断言 <code>The Bangles’ third studio album “Everything” was released on 18 October 1988.</code>
  - 规则命中片段 21，V1 引用 5，token 偏移 10815 <code>---<br>title: Everything (The Bangles album) - Wikipedia<br>author: Authority control databases MusicBrainz release group<br>date: 2005-09-08<br>---<br>name: Everything<br>type: studio<br>artist: the Bangles<br>cover: The Bangles - Everything.jpg<br>released: 18 October 1988<br>recorded: July 1987 – July 1988<br>studio: * Ocean Way (Hollywood), * Studio 55 (Los Angeles)<br>genre: * Pop rock, * jangle pop<br>length: 47:36<br>label: Columbia<br>producer: Davitt Sigerson<br>prev_title: Different Light<br>prev_year: 1986<br>next_title: Greatest Hits<br>next_year: 1990<br>misc: Everything studio In …</code>
  - V1 supported / 引用 5 / ['A5'] / <code>Everything is the third studio album by American pop rock band the Bangles. It was released on October 18, 1988.</code>
  - V2 块 0 / supported / 校验后支持 unit None / 引用 21 / <code>released: 18 October 1988 ... Everything is the third studio album by the Bangles.</code>
  - V3 块 0 / supported / 校验后支持 unit None / 引用 21 / <code>released: 18 October 1988 ... Everything is the third studio album by American pop rock band the Bangles.</code>
  - V3 块 1 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
- ID 408__rep7 / unit 2 / 断言 a2 / query_id 408
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime</code>
  - 冻结断言 <code>Joey Hess lives in a rustic, off‑grid setting in a solar‑powered cabin (a “hole in the map”).</code>
  - 规则命中片段 7，V1 引用 2，token 偏移 3869 <code>… with a free trial subscription.<br><br>Joey is known for many things. He wrote, alone and with others, debhelper, its dh component, and the debian-installer, as well as other tools like debconf. He wrote the ikiwiki wiki engine; and co-founded (with me) the Branchable hosting service for ikiwiki. He wrote git-annex, and ran a couple of successful crowdfunding campaigns to work on it full time. He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary. He has retired from Debian.<br><br>The interview was done over email. This is a write-up of the messages into a linear form, to make it easier to read. All questions are by me, all answers by Joey, except in some places …</code>
  - V1 partial / 引用 77742 / ['A5'] / <code>He lives in the eastern US, off‑grid, in a solar‑powered cabin, conserving power when necessary.</code>
  - V2 块 0 / supported / 校验后支持 unit None / 引用 7 / <code>He lives in the eastern US, off‑grid, in a solar‑powered cabin, conserving power when necessary.</code>
  - V3 块 0 / supported / 校验后支持 unit None / 引用 7 / <code>He lives in the eastern US, off‑grid, in a solar‑powered cabin, conserving power when necessary.</code>
  - V3 块 1 / partial / 校验后支持 unit None / 引用 28 / <code>He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary.</code>
- ID 229__rep2 / unit 6 / 断言 a5 / query_id 229
  - 题面前 30 词 <code>I am looking for the full name of (Person A) who meets this information:- - (Person A) was elected a fellow of the American Mathematical Society between 2005 and 2020</code>
  - 冻结断言 <code>Robin Pemantle authored a 1997 paper whose title ends with the word “Line” (“The probability that Brownian motion almost covers a line”).</code>
  - 规则命中片段 57，V1 引用 12，token 偏移 32248 <code>---<br>title: Title: The probability that Brownian motion almost covers a line<br>author: Authors Robin Pemantle<br>date: 1997-01-23<br>---<br>Mathematics &gt; Probability<br><br>[Submitted on 23 Jan 1997]<br><br>Title:The probability that Brownian motion almost covers a line<br><br>View PDFAbstract: Lower and upper estimates are given for the probability that the epsilon-enlargement of planar Brownian motion to time 1 (the epsilon sausage) contains a unit line segment. The estimates imply that Brownian motion to time 1 itself contains no line …</code>
  - V1 supported / 引用 12 / ['A5'] / <code>Title: The probability that Brownian motion almost covers a line ... Authors Robin Pemantle ... Date: 1997-01-23</code>
  - V2 块 0 / supported / 校验后支持 unit None / 引用 57 / <code>Title:The probability that Brownian motion almost covers a line ... Authors Robin Pemantle ... date: 1997-01-23</code>
  - V3 块 0 / unknown / 校验后支持 unit None / 引用 None / <code>（无）</code>
  - V3 块 1 / supported / 校验后支持 unit 6 / 引用 57 / <code>Title:The probability that Brownian motion almost covers a line</code>

## C 仅 V2 或 V3 支持

- ID 590__rep6 / unit 2 / 断言 a5 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 冻结断言 <code>Quintin Hogg married Alice Anna Graham on 16 May 1871.</code>
  - V2 unit 2 / 片段 7 / 摘录 <code>spouse: Alice Anna Graham (m. 16 May 1871)</code> / <code>… (merchant) - Wikipedia<br>author: Authority control databases International ISNI VIAF FAST WorldCat National United States Other SNAC<br>date: 2002-09-01<br>---<br>name: Quintin Hogg<br>birth_date: 14 February 1845<br>birth_place: London, England<br>death_date: 17 January 1903<br>nationality: British<br>father: Sir James Hogg, 1st Baronet<br>spouse: Alice Anna Graham (m. 16 May 1871)<br>children: 5, Douglas Hogg, 1st Viscount HailshamElsie Florence HoggIan GrahamEthel Mary HoggMalcolm Nicholson Hogg<br>relatives: James McGarel-Hogg, 1st Baron Magheramorne (brother)<br>education: Eton College<br>occupation: Tea merchant<br>known_for: Royal Polytechnic institution<br>module: 1865–71 Wanderers FC 31 1874–76 Old Etonians 1870-1872 Scotland<br><br>embed: …</code>
  - V3 unit 2 / 片段 7 / 摘录 <code>spouse: Alice Anna Graham (m. 16 May 1871)</code> / <code>… (merchant) - Wikipedia<br>author: Authority control databases International ISNI VIAF FAST WorldCat National United States Other SNAC<br>date: 2002-09-01<br>---<br>name: Quintin Hogg<br>birth_date: 14 February 1845<br>birth_place: London, England<br>death_date: 17 January 1903<br>nationality: British<br>father: Sir James Hogg, 1st Baronet<br>spouse: Alice Anna Graham (m. 16 May 1871)<br>children: 5, Douglas Hogg, 1st Viscount HailshamElsie Florence HoggIan GrahamEthel Mary HoggMalcolm Nicholson Hogg<br>relatives: James McGarel-Hogg, 1st Baron Magheramorne (brother)<br>education: Eton College<br>occupation: Tea merchant<br>known_for: Royal Polytechnic institution<br>module: 1865–71 Wanderers FC 31 1874–76 Old Etonians 1870-1872 Scotland<br><br>embed: …</code>
- ID 925__rep8 / unit 1 / 断言 a4 / query_id 925
  - 题面前 30 词 <code>A very influential figure in the formation of a well-known club was fatally wounded whilst trying to recruit a star player in his hometown. The influential figure was known to</code>
  - 冻结断言 <code>Despite Nene’s death, Teenage Dladla still joined Kaizer Chiefs and played for the team.</code>
  - V3 unit 1 / 片段 2 / 摘录 <code>Even though Teenage joined the Club in the same year, Ewert never got to see him dazzling the fans with his trickery.</code> / <code>… in GDL<br>date: 2011-08-10<br>---<br>Posted in News on Aug 10, 2011.<br><br>The late Ewert Nene had gone to Springs back on the 10th August 1976 to recruit the young Teenage Dladla who was described as an &#x27;exceptional&#x27; youngster at the time.<br><br>Even though Teenage joined the Club in the same year, Ewert never got to see him dazzling the fans with his trickery.<br><br>Ewert Nene, one of the co-founders of Kaizer Chiefs in 1970 was not only flamboyant but was an astute business man who will be remembered for the contribution he has made in the development of what is currently the biggest sporting brand …</code>
- ID 1133__rep2 / unit 1 / 断言 a1 / query_id 1133
  - 题面前 30 词 <code>An internationally celebrated African comedian was born in the early 1980s. His career began in his late teens, and his first television appearance was a talk show in the early</code>
  - 冻结断言 <code>Loyiso Gola has a younger brother named Lazola Gola who is also a comedian.</code>
  - V2 unit 1 / 片段 1 / 摘录 <code>His younger brother Lazola Gola is also a comedian.</code> / <code>… Africans, in the Media &amp; Film category. Men&#x27;s Health describes Gola as having &quot;divisive mass appeal&quot; due to the openly critical nature of his humour, and being &quot;a genuine thinker masquerading as a fool and the reluctant voice of a cynical generation&quot;. His younger brother Lazola Gola is also a comedian.<br><br>His television career began with appearances on SABC 1 in the Phat Joe Live talk show in 2002, and subsequently on the SABC 1 Pure Monate Show sketch comedy series created by comedians David Kau and Kagiso Lediga in 2003.In 2007 he …</code>
  - V3 unit 1 / 片段 1 / 摘录 <code>His younger brother Lazola Gola is also a comedian.</code> / <code>… Africans, in the Media &amp; Film category. Men&#x27;s Health describes Gola as having &quot;divisive mass appeal&quot; due to the openly critical nature of his humour, and being &quot;a genuine thinker masquerading as a fool and the reluctant voice of a cynical generation&quot;. His younger brother Lazola Gola is also a comedian.<br><br>His television career began with appearances on SABC 1 in the Phat Joe Live talk show in 2002, and subsequently on the SABC 1 Pure Monate Show sketch comedy series created by comedians David Kau and Kagiso Lediga in 2003.In 2007 he …</code>
- ID 1133__rep2 / unit 1 / 断言 a2 / query_id 1133
  - 题面前 30 词 <code>An internationally celebrated African comedian was born in the early 1980s. His career began in his late teens, and his first television appearance was a talk show in the early</code>
  - 冻结断言 <code>Lazola Gola moved to Johannesburg in 2007 to study at the University of the Witwatersrand for a BCom degree but dropped out in his second year.</code>
  - V3 unit 1 / 片段 2 / 摘录 <code>Gola, who did not finish his BCom degree in business management at the University of the Witwatersrand because he was focusing on his career in comedy, won the YFM Comedy Showdown in 2007.</code> / <code>… a day when he will perform alongside his famous brother on one stage. He explains that they have worked together in the Late Night News comedy television show as a writer. He also worked as a writer on Kagiso Lediga&#x27;s Bantu Hour.<br><br>Gola, who did not finish his BCom degree in business management at the University of the Witwatersrand because he was focusing on his career in comedy, won the YFM Comedy Showdown in 2007.<br><br>He started doing comedy in Cape Town after watching Loyiso and other comedians performing at Cape Comedy Collective. The comedian had his first show in high school and has been doing it ever since. He has performed at Tanz Café in Bedfordview, …</code>
