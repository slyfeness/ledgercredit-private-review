# LedgerCredit M2 v4 核验包

断言样本保留五道指定题，另五道用固定种子抽取。Judge 样本基于可见 Search 片段。

## 断言与题面条件

### query_id 237

题面前 30 词 <code>A magazine published an article in the twentieth century about an individual who served in an area separated by the Bering Strait and was the great aunt to the editor.</code>

- v3 a1.1 <code>The document is titled “Letter‑Winslow 1621”.</code>
  - v3 证据 18431 / d1.s2 <code>title: Letter-Winslow 1621</code>
  - 删除原因 no_question_span
- v3 a1.2 <code>The letter was authored by Edward Winslow.</code>
  - v3 证据 18431 / d1.s5 <code>Letter of Edward Winslow, 11 December 1621</code>
  - 删除原因 no_question_span
- v3 a2.1 <code>A 2021 article about Thanksgiving exists.</code>
  - v3 证据 72228 / d3.s4, d3.s6 <code>date: 2021-11-23<br>How to Tell the Thanksgiving Story on Its 400th Anniversary</code>
  - 删除原因 no_question_span
- v3 a2.2 <code>The article states that Thanksgiving’s origin story is based on a letter written by Edward Winslow.</code>
  - v3 证据 72228 / d3.s8 <code>If not for a few lines written by English colonist Edward Winslow, the uniquely American holiday of Thanksgiving might never have made it to the dining room table.</code>
  - 删除原因 no_question_span
- v3 a3.1 <code>The Winslow letter is a first‑person account describing the 1621 harvest.</code>
  - v3 证据 18431 / d1.s6, d1.s20 <code>Loving, and old Friend; although I received no letter from you by this ship, yet forasmuch as I know you expect the performance of my promise, which was, to write unto you truly and faithfully of all things.<br>our harvest being gotten in,</code>
  - 删除原因 no_question_span
- v3 a3.2 <code>The letter includes a description of Native Americans, making it a subjective account of the natives.</code>
  - v3 证据 18431 / d1.s38 <code>We have found the Indians very faithful in their covenant of peace with us;</code>
  - 删除原因 no_question_span
- 补生成（无 v3 父断言）
  - v4 a2 <code>Hannah Breece is the great‑aunt of Jane Jacobs</code>
    - question_span <code>great aunt to the editor</code>
    - 实体检查通过，蕴含 entailed <code>Sentence d2.s10 explicitly states that Hannah Breece is the great‑aunt of Jane Jacobs, satisfying the condition that the individual is the great aunt to the editor.</code>
    - 证据 69520 / d2.s10 <code>When she was 11 years old, Jane Jacobs trailed along with her great-aunt Hannah Breece as she paid a visit to a nursing home called, regrettably, the Home for the Friendless.</code>
  - v4 a3 <code>Alaska is mentioned as a state</code>
    - question_span <code>state was mentioned earlier</code>
    - 实体检查通过，蕴含 entailed <code>Sentence d2.s11 mentions Alaska, confirming that a U.S. state was mentioned earlier in the first article.</code>
    - 证据 69520 / d2.s11 <code>Hannah had come to see a former colleague, and despite the grim setting, the two women soon were laughing and talking of their adventures decades earlier, when both had been dispatched by the Department of the Interior to serve as schoolteachers in Alaska.</code>

题面条件覆盖

- c1 / generation_lost / <code>published an article in the twentieth century about an individual who served in an area separated by the Bering Strait</code> / 无 / <code>Evidence in d2 (1996 review) discusses Hannah Breece, who served as a schoolteacher in Alaska, an area across the Bering Strait, and the article was published in the 20th century. No candidate addresses this condition.</code>
- c2 / covered / <code>great aunt to the editor</code> / a2 / <code>Candidate a2 provides an entailed answer with supporting evidence.</code>
- c3 / covered / <code>state was mentioned earlier</code> / a3 / <code>Candidate a3 provides an entailed answer with supporting evidence.</code>
- c4 / generation_lost / <code>Sometime between 24 and 25 years later, the magazine published another article about the native inhabitants of the country whose state was mentioned earlier</code> / 无 / <code>The 2021 article (d3) about Thanksgiving discusses the native Wampanoag people of the United States, roughly 25 years after the 1996 article. No candidate addresses this condition.</code>
- c5 / generation_lost / <code>highlighted a source with a subjective letter from a passenger describing their experience with the natives</code> / 无 / <code>The 2021 article (d3) cites Edward Winslow’s 1621 letter as a source describing the Indians, satisfying the condition. No candidate addresses this condition.</code>
- c6 / generation_lost / <code>full name of the individual who wrote the letter</code> / 无 / <code>The letter in d1 is authored by Edward Winslow; his full name is given in the document title. No candidate provides this answer.</code>

### query_id 254

题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s</code>

- v3 a1.2 <code>Elliott Hall of Music is located in West Lafayette, Indiana, USA.</code>
  - v3 证据 33001 / d2.s17 <code>The Elliott Hall of Music is a theater located on the campus of Purdue University in West Lafayette, Indiana.</code>
  - 删除原因 no_question_span
- v3 a2.1 <code>Elliott Hall of Music is a theater located on the campus of Purdue University.</code>
  - v3 证据 33001 / d2.s17 <code>The Elliott Hall of Music is a theater located on the campus of Purdue University in West Lafayette, Indiana.</code>
  - 删除原因 no_question_span
- v3 a3.1 <code>Purdue University is a public land‑grant research university.</code>
  - v3 证据 79982 / d5.s9, d5.s55 <code>established: 6 May 1869<br>Purdue University is a public land-grant research university in West Lafayette, Indiana, United States, and the flagship campus of the Purdue University system.</code>
  - 删除原因 no_question_span
- v3 a3.2 <code>Purdue University was established on 6 May 1869.</code>
  - v3 证据 79982 / d5.s8 <code>founder: John Purdue</code>
  - 删除原因 no_question_span
- v3 a4.2 <code>Bala S. Manian received an Academy of Motion Pictures Arts &amp; Sciences technical award in 1999.</code>
  - v3 证据 71066 / d3.s11 <code>Manian&#x27;s innovative contributions to the film industry were recognized with an Academy of Motion Pictures Arts &amp; Sciences technical award for special effects advances in 1999.</code>
  - 删除原因 no_question_span
- v3 a5.1 <code>Patti Poppe earned a BS in industrial engineering from Purdue University in 1989.</code>
  - v3 证据 8143 / d1.s20, d1.s21 <code>She has bachelor&#x27;s and master&#x27;s degrees in industrial engineering from Purdue University, in 1989 and 1991, and a master&#x27;s degree in management from Stanford University&#x27;s Graduate School of Business in 2005.<br>Career</code>
  - 删除原因 no_question_span
- v3 a5.2 <code>Patti Poppe later became CEO of CMS Energy and PG&amp;E, two Fortune 500 companies.</code>
  - v3 证据 8143 / d1.s14, d1.s15 <code>She was president and CEO of CMS Energy from July 2016 to December 2020.<br>In November 2020, it was announced that she would be leaving CMS Energy and joining PG&amp;E as CEO starting January 4, 2021.</code>
  - 删除原因 no_question_span
- v3 a6.1 <code>The Bangles’ third studio album “Everything” was released on 18 October 1988.</code>
  - v3 证据 84659 / d6.s10, d6.s22 <code>released: 18 October 1988<br>Everything is the third studio album by American pop rock band the Bangles.</code>
  - 删除原因 no_question_span

题面条件覆盖

- c1 / no_evidence / <code>name of the band</code> / 无 / <code>No evidence of a band name in any source.</code>
- c3 / unresolved / <code>released in the last 2 years of the 1980s</code> / 无 / <code>Source d6.s10 states the album was released on 18 October 1988, which is within 1988‑1989.</code>
- c6 / no_evidence / <code>opened in the second half of the 1800s</code> / 无 / <code>No source provides the opening year of the university.</code>
- c7 / no_evidence / <code>winner of an Academy Award in the 1990s earned a PhD in the 1970s at this university</code> / 无 / <code>No source mentions an Academy‑Award winner with a 1970s PhD from the university.</code>

### query_id 631

题面前 30 词 <code>A West African company in a year between 2013 and 2022 inclusive, appointed a managing director in the late 1990s. This individual started their career in advertising in West Africa</code>

- v3 a1.1 <code>The statement of profit or loss shows a loss after tax of (41,596) thousand Ghana cedis for 2022, i.e., a net loss of GHS 41.6 million.</code>
  - v3 证据 36831 / d2.s80, d2.s81 <code>443 ----------Giving Loss after Tax of (41,<br>596) (13,</code>
  - 删除原因 no_question_span
- v3 a2.1 <code>The narrative summary states that, despite revenue growth, the company posted a net loss of GHS 41.6 million in 2022.</code>
  - v3 证据 36831 / d2.s133 <code>OPERATING AND FINANCIAL REVIEW Fan Milk Plc financial results for the year ended 31 December 2022 shows a growth in revenue of about 15% Despite the revenue growth, the company posted a net loss of GHS 41.6 million.</code>
  - 删除原因 no_question_span

题面条件覆盖

- c1 / unresolved / <code>West African company</code> / 无 / <code>Fan Milk Plc is identified as a West African company in multiple source sentences (e.g., d1.s16, d2.s54).</code>
- c2 / unresolved / <code>in a year between 2013 and 2022 inclusive</code> / 无 / <code>Financial statements for years within this range are present, such as the 2022 report (d2.s1‑d2.s69) and the 2019 report (d4.s22).</code>
- c3 / no_evidence / <code>appointed a managing director in the late 1990s</code> / 无 / <code>No source sentence confirms an appointment of a managing director in the late 1990s.</code>
- c4 / unresolved / <code>started their career in advertising in West Africa at another company</code> / 无 / <code>Ziobeieton Yeo started his advertising career at Ogilvy &amp; Mather Ivory Coast in 1999 (d1.s26).</code>
- c5 / unresolved / <code>founder worked in the kitchens of a hotel in Europe, preparing meals for customers&#x27; dogs as their first assignment</code> / 无 / <code>David Ogilvy’s first assignment was preparing meals for dogs at the Hotel Majestic in Paris (d3.s15‑d3.s16).</code>
- c7 / unresolved / <code>its net worth also increased to around 260 million</code> / 无 / <code>The 2019 annual report states the net worth increased from GH¢234.58 million to GH¢259.6 million (d4.s22), which is approximately 260 million.</code>
- c8 / no_evidence / <code>they declared that they had increased revenue by around 9% compared to the previous year</code> / 无 / <code>No source sentence reports a revenue increase of about 9%; the closest figures are a 15% increase (d2.s90) and other percentages that do not match 9%.</code>
- c9 / unresolved / <code>According to the company&#x27;s annual report and financial statement for the year ending December 31, 2022, what was their net loss?</code> / 无 / <code>The 2022 report lists a loss after tax of GH¢41.6 million (d2.s69, d2.s115).</code>

### query_id 642

题面前 30 词 <code>A TV show aired in the 1990s. Two actors that starred in it attended the same university. The show won fewer than four wards and was nominated for more than</code>

- v3 a1.1 <code>The television series aired from 22 April 1990 to 20 June 1993.</code>
  - v3 证据 57865 / d5.s18, d5.s19 <code>first_aired: 22 April 1990<br>last_aired: 20 June 1993</code>
  - 删除原因 no_question_span
- v3 a2.1 <code>Hugh Laurie attended Selwyn College, Cambridge.</code>
  - v3 证据 6857 / d2.s14 <code>alma mater: Selwyn College, Cambridge (BA)</code>
  - 删除原因 no_question_span
- v3 a2.2 <code>Stephen Fry attended Queens&#x27; College, Cambridge.</code>
  - v3 证据 13336 / d3.s14 <code>alma_mater: * Paston College, * Norfolk College of Arts &amp; Technology, * City College Norwich, * Queens&#x27; College, Cambridge (MA)</code>
  - 删除原因 no_question_span
- v3 a4.1 <code>Anne Dudley composed the series&#x27; main theme music.</code>
  - v3 证据 57865 / d5.s33, d5.s34 <code>The theme (called &quot;Jeeves and Wooster&quot;) is an original piece of music in the jazz/swing style written by composer Anne Dudley for the programme.<br>Dudley uses variations of the theme as a basis for all of the episodes&#x27; scores and was nominated for a British Academy Television Award for her work on the third series.Awards for Jeeves and Wooster (1990) from Internet Movie Database</code>
  - 删除原因 no_question_span
- v3 a6.1 <code>A 2010 review of the series described Stephen Fry and Hugh Laurie as its &quot;alpha and omega&quot;.</code>
  - v3 证据 91266 / d8.s18, d8.s19 <code>Fry and Laurie are naturally the alpha and omega of the thing, but all the characters in between are at least as good.<br>Gussie Fink-Nottle is all that was ever meant by &quot;newt fancier&quot;, Aunts Dahlia and Agatha miracles of certainty and purpose, and Madeline Bassett (who thinks the stars are God&#x27;s daisy chain) as eminently and sweetly smackable as you could wish.</code>
  - 删除原因 no_question_span
- v3 a7.1 <code>The reviewer, Lucy Mangan, wrote a house‑decorating article for the same newspaper in 2011.</code>
  - v3 证据 5550 / d1.s2, d1.s3 <code>title: Lucy Mangan: My husband&#x27;s a shady character<br>author: Lucy Mangan</code>
  - 删除原因 no_question_span
- 补生成（无 v3 父断言）
  - v4 r9 <code>Anne Dudley composed the main theme music for Jeeves and Wooster.</code>
    - question_span <code>What was the first name and surname of the composer who created the show&#x27;s main theme?</code>
    - 实体检查通过，蕴含 entailed <code>The answer states that Anne Dudley composed the main theme music for Jeeves and Wooster, which is directly supported by source sentences d5.s29‑d5.s30.</code>
    - 证据 57865 / d5.s29, d5.s30 <code>The theme (called &quot;Jeeves and Wooster&quot;) is an original piece of music in the jazz/swing style written by composer Anne Dudley for the programme.<br>Dudley uses variations of the theme as a basis for all of the episodes&#x27; scores and was nominated for a British Academy Television Award for her work on the third series.Awards for Jeeves and Wooster (1990) from Internet Movie Database</code>

题面条件覆盖

- c1 / generation_lost / <code>A TV show aired in the 1990s</code> / 无 / <code>Source d5.s16‑d5.s17 confirms the series first aired on 22 April 1990 and last aired on 20 June 1993.</code>
- c2 / generation_lost / <code>Two actors that starred in it attended the same university</code> / 无 / <code>Source d2.s13 shows Hugh Laurie attended Selwyn College, Cambridge; source d3.s14 shows Stephen Fry attended Queens&#x27; College, Cambridge – both part of the University of Cambridge.</code>
- c3 / generation_lost / <code>The show won fewer than four wards</code> / 无 / <code>Source d5.s40‑d5.s41 lists three BAFTA wins for the series, which is fewer than four.</code>
- c4 / generation_lost / <code>was nominated for more than two</code> / 无 / <code>Source d4 lists multiple BAFTA nominations for the series, exceeding two, and d5.s41‑d5.s42 notes further nominations.</code>
- c5 / no_evidence / <code>One of the awards it won was due to the work of an artist who had also worked on famous musicians&#x27; music videos and missed out on the same award with one of the previous projects they had worked on</code> / 无 / <code>No source links the award‑winning artist (Anne Dudley) to music‑video work or to a missed nomination for a prior project.</code>
- c7 / generation_lost / <code>The writer of this review wrote an article for the same paper about decorating their house in the following year</code> / 无 / <code>Source d8 is a 2010 review of the series by Lucy Mangan; source d1 is a 2011 house‑decorating article by the same author in the same newspaper.</code>
- c8 / covered / <code>What was the first name and surname of the composer who created the show&#x27;s main theme?</code> / r9 / <code>Candidate r9 correctly answers &quot;Anne Dudley&quot; and is supported by source d5.s29‑d5.s30.</code>

### query_id 925

题面前 30 词 <code>A very influential figure in the formation of a well-known club was fatally wounded whilst trying to recruit a star player in his hometown. The influential figure was known to</code>

- v3 a1.1 <code>Ewert Nene was a co‑founder of Kaizer Chiefs.</code>
  - v3 证据 85168 / d4.s8 <code>Ewert Nene, one of the co-founders of Kaizer Chiefs in 1970 was not only flamboyant but was an astute business man who will be remembered for the contribution he has made in the development of what is currently the biggest sporting brand in the continent.</code>
  - 删除原因 no_question_span
- v3 a2.1 <code>Ewert Nene was popularly known as “The Lip”.</code>
  - v3 证据 12022 / d2.s20 <code>As Kaizer Chiefs turned 50 years this week, one felt that the tributes and speeches made were only about the brand and its chairperson and had nothing to do with the club&#x27;s real founders, notably Ewert &quot;The Lip&quot; Nene.</code>
  - 删除原因 invalid_evidence
- v3 a3.1 <code>Ewert Nene was stabbed to death on 10 August 1976.</code>
  - v3 证据 92666 / d6.s29 <code>The murder that HAUNTS Chiefs • August 10 will mark exactly 44 years since the flamboyant Kaizer Chiefs team manager Ewert Nene was brutally stabbed to death in the Ekurhuleni township of KwaThema on his way to sign Teenage Dladla for the AmaKhosi.</code>
  - 删除原因 invalid_evidence
- v3 a3.2 <code>He was on a mission to sign 21‑year‑old Nelson “Teenage” Dladla.</code>
  - v3 证据 92666 / d6.s30 <code>Affectionately known as &#x27;The Lip&#x27; because of his gift of the gab, legend has it that Nene could convince a lion out of making a meal of him!</code>
  - 删除原因 invalid_evidence
- v3 a3.3 <code>The mission took place in Kwa‑Thema, his hometown.</code>
  - v3 证据 92666 / d6.s30 <code>Affectionately known as &#x27;The Lip&#x27; because of his gift of the gab, legend has it that Nene could convince a lion out of making a meal of him!</code>
  - 删除原因 invalid_evidence
- v3 a4.1 <code>Teenage Dladla joined Kaizer Chiefs in 1976 despite Nene’s death.</code>
  - v3 证据 85168 / d4.s7 <code>Even though Teenage joined the Club in the same year, Ewert never got to see him dazzling the fans with his trickery.</code>
  - 删除原因 invalid_evidence
- v3 a4.2 <code>Teenage Dladla played for Kaizer Chiefs.</code>
  - v3 证据 91531 / d5.s15 <code>Nelson &quot;Teenage&quot; Dladla (born 10 June 1954) is a retired South African former soccer player who played as a midfielder for Pilkington Young Brothers and most notably Kaizer Chiefs.</code>
  - 删除原因 invalid_evidence

题面条件覆盖

- c2 / generation_lost / <code>fatally wounded whilst trying to recruit a star player in his hometown</code> / 无 / <code>Source sentences d2.s77‑d2.s78 describe Ewert Nene (nicknamed &quot;The Lip&quot;) being stabbed to death while on a mission to sign a 21‑year‑old player from KwaThema, Springs. d5.s21‑d5.s30 also recount the stabbing during the recruitment of Nelson &quot;Teenage&quot; Dladla.</code>
- c3 / generation_lost / <code>influential figure was known to be persuasive and not short of words</code> / 无 / <code>d2.s20‑d2.s21 call him &quot;The Lip&quot; because of his &quot;incessant, fast‑talking style&quot;; d6.s30‑d6.s31 refer to his &quot;gift of the gab&quot; and being a &quot;motormouth&quot;.</code>
- c4 / generation_lost / <code>star player went on to play for the team he was being recruited for, even after the unfortunate incident</code> / 无 / <code>d5.s15‑d5.s16 state Nelson &quot;Teenage&quot; Dladla played for Kaizer Chiefs; d2.s9‑d2.s10 note that Teenage became an instant hit with Chiefs supporters after the recruitment.</code>
- c5 / generation_lost / <code>influential figure’s nickname</code> / 无 / <code>Multiple sources (d2.s20‑d2.s21, d6.s30‑d6.s31, d4.s6‑d4.s9) identify Ewert Nene’s nickname as &quot;The Lip&quot;.</code>

### query_id 391

题面前 30 词 <code>I am looking for the interviewer of an interview published in 2009 who believes that accessing a personal archive is a privilege. Prior to December 2022, the interviewer worked in</code>

- v3 a1.1 <code>María Constanza Guzmán authored the interview titled &quot;An Interview with Suzanne Jill Levine&quot; published in Words Without Borders in October 2009.</code>
  - v3 证据 79255 / d6.s1, d6.s3, d6.s4 <code>---<br>author: María Constanza Guzmán<br>date: 2009-10-01</code>
  - 删除原因 no_question_span
- v3 a3.1 <code>María Constanza Guzmán is an assistant professor in the Hispanic Studies Department at York University.</code>
  - v3 证据 40779 / d3.s6 <code>María Constanza Guzmán is assistant professor in the School of Translation and the Hispanic Studies Department at York University.</code>
  - 删除原因 no_question_span

题面条件覆盖

- c1 / unresolved / <code>published in 2009</code> / 无 / <code>Source sentence d1.s41 records the interview was published in 2009.</code>
- c2 / unresolved / <code>accessing a personal archive is a privilege</code> / 无 / <code>Source sentence d1.s6 contains the exact phrasing about a personal archive being a privilege.</code>
- c3 / unresolved / <code>worked in the Hispanic Studies Department of a University</code> / 无 / <code>Source sentence d3.s6 identifies María Constanza Guzmán as an assistant professor in the Hispanic Studies Department at York University.</code>
- c4 / no_evidence / <code>University in the Northern Hemisphere</code> / 无 / <code>No source sentence provides the geographic location of the university.</code>
- c5 / unresolved / <code>work to be a “creative act”</code> / 无 / <code>Source sentence d4.s11 states that translation is a creative act, referring to the interviewee.</code>
- c6 / unresolved / <code>mom speak Yiddish</code> / 无 / <code>Source sentence d5.s17 records the interviewee’s mother spoke Yiddish to her father.</code>
- c7 / unresolved / <code>learned French at age twelve</code> / 无 / <code>Source sentence d5.s18 records the interviewee entering French at age twelve.</code>
- c8 / unresolved / <code>too much ego</code> / 无 / <code>Source sentence d5.s7 quotes a client saying the interviewee had &quot;too much ego&quot;.</code>
- c9 / unresolved / <code>first partner was a literary critic from Uruguay</code> / 无 / <code>Source sentences d5.s24‑d5.s25 describe the interviewee’s first partner as Emir Rodriguez Monegal, a literary critic from Uruguay.</code>

### query_id 39

题面前 30 词 <code>There is a researcher at a university that had 23,819 undergraduate applicants in 2022 who is working on a research subject regarding a type of cell death. This type of</code>

- v3 a1.1 <code>Oxford University received 23,819 undergraduate applications in 2022.</code>
  - v3 证据 43788 / d3.s7 <code>The University received 23,819 applications in 2022, down from a record high of 24,338 in 2021.</code>
  - 删除原因 no_question_span
- v3 a3.1 <code>Ejung Moon’s research includes ferroptosis, as shown by a 2022 paper titled &quot;ACSL3 regulates lipid droplet biogenesis and ferroptosis sensitivity in clear cell renal cell carcinoma&quot;.</code>
  - v3 证据 40201 / d2.s6, d2.s7 <code>ACSL3 regulates lipid droplet biogenesis and ferroptosis sensitivity in clear cell renal cell carcinoma<br>Timothy D Klasson # 1, Edward L LaGory # 1, Hongjuan Zhao 1, Star K Huynh 1, Ioanna Papandreou 2, Eui Jung Moon 1 3, Amato J Giaccia 4 5</code>
  - 删除原因 no_question_span

题面条件覆盖

- c1 / generation_lost / <code>had 23,819 undergraduate applicants in 2022</code> / 无 / <code>Source d3.s7 reports that the University received 23,819 applications in 2022, providing evidence for the condition, but no candidate addresses it.</code>
- c2 / generation_lost / <code>working on a research subject regarding a type of cell death</code> / 无 / <code>Source d9 lists ferroptosis among the researcher’s skills/interests, confirming she works on this subject, but no candidate addresses it.</code>
- c3 / unresolved / <code>type of cell death is dependent on iron and distinct from other forms of cell death like necrosis</code> / 无 / <code>Candidate a3 provides an exact definition that matches the source sentences d7.s5‑d7.s6, fully satisfying the condition.</code>
- c4 / generation_lost / <code>did her undergraduate degree at an all-women university in an Asian country</code> / 无 / <code>Source d9 shows the researcher earned a B.S. at Ewha Womans University, an all‑women university in South Korea (Asia), but no candidate addresses this.</code>

### query_id 97

题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with</code>

- v3 a1.1 <code>Limoblaze has a B.Sc. in Biochemistry.</code>
  - v3 证据 95894 / d6.s13 <code>&quot;Omo I have a Bsc in Biochemistry and a master&#x27;s in Business Management from the University of Hull England.</code>
  - 删除原因 invalid_evidence
- v3 a1.2 <code>Limoblaze holds a Master’s degree in Business Management.</code>
  - v3 证据 95894 / d6.s13 <code>&quot;Omo I have a Bsc in Biochemistry and a master&#x27;s in Business Management from the University of Hull England.</code>
  - 删除原因 added_detail
    - 实体检查 <code>{&quot;passed&quot;: false, &quot;missing_numbers&quot;: [], &quot;missing_names&quot;: [&quot;Limoblaze&quot;], &quot;missing_quotes&quot;: [], &quot;subject_pronoun_exception&quot;: false}</code>
- v3 a2.1 <code>Limoblaze became engaged to his partner in 2021.</code>
  - v3 证据 31 / d1.s2, d1.s4, d1.s9 <code>title: Wedding Bells: Limoblaze Proposes to His Best Friend, Favour Emma<br>date: 2021-09-07<br>In a special surprise proposal graced by prominent Nigerian singer turn Pastor Banky W alongside his gorgeous Wife Adesua Etomi, Limoblaze took the next leap of faith to quit bachelorhood.</code>
  - 删除原因 invalid_evidence
- v3 a3.1 <code>In 2019 Limoblaze won the Best International Act award at the Premier Gospel Awards.</code>
  - v3 证据 20930 / d3.s15 <code>In 2019, Limoblaze shocked the UK gospel community by beating the likes of Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle to win Best International Act at the Premier Gospel Awards.</code>
  - 删除原因 invalid_evidence
- v3 a4.1 <code>Limoblaze released an album titled &quot;Blind&quot; in 2016.</code>
  - v3 证据 10051 / d2.s56 <code>ALBUM: BLIND (2016)</code>
  - 删除原因 invalid_evidence
- 补生成（无 v3 父断言）
  - v4 a4 <code>Limoblaze won Best International Act at the Premier Gospel Awards in 2019, beating Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle.</code>
    - question_span <code>in 2019, they bagged an international award ahead of other top artists in that category</code>
    - 实体检查通过，蕴含 entailed <code>The candidate correctly states that Limoblaze won Best International Act at the Premier Gospel Awards in 2019, beating Jonathan McReynolds, Todd Dulyaney, Tasha Cobbs and Joe Mettle, which exactly matches condition c5.</code>
    - 证据 20930 / d3.s15 <code>In 2019, Limoblaze shocked the UK gospel community by beating the likes of Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle to win Best International Act at the Premier Gospel Awards.</code>

题面条件覆盖

- c1 / generation_lost / <code>bachelor&#x27;s degree in biochemistry</code> / 无 / <code>Source d4.s24 says he studied Biochemistry at the Federal University of Agriculture Makurdi; source d6.s13 (tweet) explicitly says &quot;I have a Bsc in Biochemistry&quot;.</code>
- c2 / generation_lost / <code>master&#x27;s degree in business management</code> / 无 / <code>Source d6.s13 (tweet) states &quot;I have a master&#x27;s in Business Management from the University of Hull England&quot;.</code>
- c3 / generation_lost / <code>had released 5 albums</code> / 无 / <code>Source d4.s30‑d4.s41 lists five studio albums (Blind 2016, Before Now 2018, Afrobeats Raps &amp; Jesus 2019, Bridges 2020, God&#x27;s Favourite Baby 2021).</code>
- c4 / no_evidence / <code>journey in the music industry began with music production</code> / 无 / <code>No source in the provided inventory confirms that the artist’s career began with music production.</code>
- c5 / covered / <code>in 2019, they bagged an international award ahead of other top artists in that category</code> / a4 / <code>Candidate a4 provides a correct statement supported by source d3.s15 / d4.s86 that Limoblaze won Best International Act at the 2019 Premier Gospel Awards, beating the listed artists.</code>
- c6 / generation_lost / <code>got engaged to their spouse in 2021</code> / 无 / <code>Source d1.s2‑d1.s9 reports Limoblaze’s proposal to Favour Emma in September 2021; source d4.s98 confirms the proposal in 2021.</code>
- c7 / generation_lost / <code>album released in 2016</code> / 无 / <code>Source d2.s53 lists &quot;ALBUM: BLIND (2016)&quot;; source d4.s37 also lists &quot;Blind (2016)&quot; as his debut album.</code>

### query_id 999

题面前 30 词 <code>The band was formed between 2013 and 2016, with one member being three years older than another member who studied art in college. Prior to December 2023, their music genres</code>

- v3 a1.1 <code>TENDER formed in 2015.</code>
  - v3 证据 71858 / d4.s12 <code>Tender (styled as TENDER) is a British electronic duo formed in London, England, in 2015.</code>
  - 删除原因 no_question_span
- v3 a2.1 <code>TENDER is a British duo.</code>
  - v3 证据 71858 / d4.s12 <code>Tender (styled as TENDER) is a British electronic duo formed in London, England, in 2015.</code>
  - 删除原因 no_question_span
- v3 a2.2 <code>Current members are James Cullen and Dan Cobb.</code>
  - v3 证据 71858 / d4.s11 <code>current_members: * James Cullen, * Dan Cobb</code>
  - 删除原因 no_question_span
- v3 a3.1 <code>The single &quot;Nadir&quot; was released on 20 July 2017.</code>
  - v3 证据 19108 / d1.s2, d1.s3 <code>title: Nadir (Acoustic) - Single<br>date: 2017-07-20</code>
  - 删除原因 no_question_span
- v3 a4.1 <code>&quot;Nadir&quot; explores the stagnancy of a dying relationship and reflects on long‑term relationships.</code>
  - v3 证据 61392 / d3.s9, d3.s13 <code>Despite how vibrant and entrancing it is at first listen, &quot;Nadir&quot; explores the stagnancy of a dying relationship.<br>The song is about being in an unchanging and static relationship at its worst and the process of freeing yourself from that.</code>
  - 删除原因 no_question_span
- v3 a5.1 <code>&quot;Nadir&quot; was featured on the soundtrack of the Netflix film To All The Boys I&#x27;ve Loved Before.</code>
  - v3 证据 71858 / d4.s14 <code>Their music has been featured in a number of television shows and movies, most notably the Netflix film To All the Boys I&#x27;ve Loved Before and television shows How To Get Away With Murder and Never Have I Ever.</code>
  - 删除原因 no_question_span
- 补生成（无 v3 父断言）
  - v4 a1 <code>Tender was formed in 2015.</code>
    - question_span <code>was formed between 2013 and 2016</code>
    - 实体检查通过，蕴含 entailed <code>The candidate states that Tender was formed in 2015, which matches the source sentence d4.s12 that says the duo was formed in 2015 – a year that falls between 2013 and 2016.</code>
    - 证据 71858 / d4.s12 <code>Tender (styled as TENDER) is a British electronic duo formed in London, England, in 2015.</code>

题面条件覆盖

- c1 / covered / <code>was formed between 2013 and 2016</code> / a1 / <code>Evidence present (d4.s12) and a valid entailed candidate (a1).</code>
- c2 / no_evidence / <code>one member being three years older than another member who studied art in college</code> / 无 / <code>No source sentences provide information about age differences or art studies for any member.</code>
- c3 / no_evidence / <code>their music genres included pop and rock</code> / 无 / <code>Genre information in d4.s8 lists Electronic, electropop, indie; pop and rock are not mentioned.</code>
- c4 / generation_lost / <code>released in July between 2015 and 2018</code> / 无 / <code>Source sentences d1.s2‑d1.s3 show the single &quot;Nadir&quot; was released on 20 July 2017, satisfying the condition, but no candidate was provided.</code>
- c5 / unresolved / <code>explores the connection in long-term relationships</code> / 无 / <code>Evidence (d3.s9, d3.s10) supports that the song explores a dying relationship and references long‑term relationships; candidate a3 addresses this but lacks the explicit word &quot;connection&quot;.</code>
- c6 / no_evidence / <code>movie released in August between 2016 and 2019</code> / 无 / <code>The soundtrack appearance is confirmed (d2.s8, d5 entries), but no source provides the film’s release month (August) or a release year within 2016‑2019.</code>

### query_id 772

题面前 30 词 <code>A township was established in the 1960s to accommodate migrant workers. Initially, the streets of this township were named and numbered with a prefix but have since been renamed according</code>

- v3 a1.1 <code>Zama Dance School was founded in 1984 in Gugulethu.</code>
  - v3 证据 93372 / d4.s6 <code>Zama Dance School was founded in 1984 in Gugulethu, a township in South Africa, with the goal of using ballet to build confidence among young children in South Africa living under apartheid.</code>
  - 删除原因 no_question_span
- v3 a2.1 <code>The school started in a church hall with just six dancers.</code>
  - v3 证据 93372 / d4.s61 <code>The school started in a church hall with just six dancers, but after Arlene teamed up with Pick n Pay&#x27;s Raymond Ackerman* five years later in 1989, a trust was established, and a purpose-designed studio was built in the heart of Gugulethu.</code>
  - 删除原因 no_question_span
- v3 a3.1 <code>Vuyokazi is the school&#x27;s secretary.</code>
  - v3 证据 93372 / d4.s54 <code>I must also mention Vuyokazi, the school&#x27;s secretary.</code>
  - 删除原因 no_question_span
- v3 a4.1 <code>Vuyokazi is the longest‑serving employee at the school.</code>
  - v3 证据 93372 / d4.s55, d4.s56 <code>Thank goodness for Vuyo who worked alongside Arlene for many years.<br>She is our longest serving employee and a valuable part of the team today.</code>
  - 删除原因 no_question_span

题面条件覆盖

- c1 / generation_lost / <code>township was established in the 1960s to accommodate migrant workers</code> / 无 / <code>Evidence exists in d2.s30‑d2.s31 describing Gugulethu’s 1960 establishment for single male migrant workers, but no candidate addresses this condition.</code>
- c2 / generation_lost / <code>streets of this township were named and numbered with a prefix but have since been renamed according to an article from the late 2010s</code> / 无 / <code>Evidence exists in d5.s27‑d5.s30 describing the original NY‑prefixed street names and later renamings, but no candidate addresses this condition.</code>
- c5 / generation_lost / <code>school established in the 1980s that started in a church in this township</code> / 无 / <code>Evidence exists in d4.s54‑d4.s56 stating that Vuyokazi is the school’s secretary and the longest‑serving employee, but the provided candidate does not convey this information.</code>

## 支持（3/3）

- trajectory_id 590__rep6 / unit_id 1 / 断言 a1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>William &quot;Bill&quot; Towns was a British car designer.</code>
  - Judge supported / <code>The passage explicitly states &quot;William \&quot;Bill\&quot; Towns was a British car designer.&quot;</code>
  - 句子 c1.s5 <code>William &quot;Bill&quot; Towns was a British car designer.</code>
  - 相关片段 c1 <code>---<br>title: William Towns<br>date: 2020-06-09<br>---<br>William &quot;Bill&quot; Towns was a British car designer. Towns began his training as a designer at Rootes in 1954, where he was mainly involved in the styling of seats and door handles. Later he was also involved with the styling of their Hillman Hunter.<br><br>Subject ID: 1792<br><br>MoreWilliam &quot;Bill&quot; Towns …</code>
- trajectory_id 229__rep2 / unit_id 6 / 断言 a4 / query_id 229
  - 题面前 30 词 <code>I am looking for the full name of (Person A) who meets this information:- - (Person A) was elected a fellow of the American Mathematical Society between 2005 and 2020</code>
  - 断言 <code>Robin Pemantle authored a 1997 paper titled “The probability that Brownian motion almost covers a line”.</code>
  - Judge supported / <code>The passage lists the title &quot;The probability that Brownian motion almost covers a line&quot;, the author Robin Pemantle, and the date 1997, directly confirming the claim.</code>
  - 句子 c57.s2 <code>title: Title: The probability that Brownian motion almost covers a line</code>
  - 句子 c57.s3 <code>author: Authors Robin Pemantle</code>
  - 句子 c57.s4 <code>date: 1997-01-23</code>
  - 相关片段 c57 <code>---<br>title: Title: The probability that Brownian motion almost covers a line<br>author: Authors Robin Pemantle<br>date: 1997-01-23<br>---<br>Mathematics &gt; Probability<br><br>[Submitted on 23 Jan 1997]<br><br>Title:The probability that Brownian motion almost covers a line<br><br>View PDFAbstract: Lower and upper estimates are given for the probability that the epsilon-enlargement of planar Brownian motion …</code>
- trajectory_id 97__rep5 / unit_id 2 / 断言 a4 / query_id 97
  - 题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with</code>
  - 断言 <code>Limoblaze won Best International Act at the Premier Gospel Awards in 2019, beating Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle.</code>
  - Judge supported / <code>The passage explicitly states that Limoblaze won Best International Act at the Premier Gospel Awards in 2019, beating Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle.</code>
  - 句子 c10.s15 <code>In 2019, Limoblaze shocked the UK gospel community by beating the likes of Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle to win Best International Act at the Premier Gospel Awards.</code>
  - 相关片段 c10 <code>… from Lecraes 12 second video response to Limos 2020 Set me free remix challenge submission, the respect is mutual. Limoblaze was featured on Reach Records Summer 2020 Playlist project, so hopefully he wont need to wait much longer for his dream collaboration.<br><br>In 2019, Limoblaze shocked the UK gospel community by beating the likes of Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle to win Best International Act at the Premier Gospel Awards. Speaking about the win he said: I do not look to awards for validation, but it tells me that people are paying attention to me and that my name is in the conversation. The Premier Gospel Awards was a highlight for me …</code>

## 部分支持（0/0）


## 仅规则支持（0/0）


## 未知（10/16）

- trajectory_id 1065__rep5 / unit_id 16 / 断言 a11 / query_id 1065
  - 题面前 30 词 <code>In a newsletter published in 2023, a special feature article is dedicated to a type of moss that has a yellow-green color, grows relatively low to the ground, and had</code>
  - 断言 <code>Brownseya serpentina</code>
  - Judge unknown / <code>The name Brownseya serpentina does not appear in any provided passage.</code>
  - unit_id 是第 4 块的起始单元，无引用编号。
- trajectory_id 590__rep6 / unit_id 11 / 断言 r8 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>The castle is Stobhall Castle.</code>
  - Judge unknown / <code>None of the provided passages refer to Stobhall Castle.</code>
  - unit_id 是第 3 块的起始单元，无引用编号。
- trajectory_id 590__rep6 / unit_id 11 / 断言 a1 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>William &quot;Bill&quot; Towns was a British car designer.</code>
  - Judge unknown / <code>No passage mentions William &quot;Bill&quot; Towns or his occupation as a car designer.</code>
  - unit_id 是第 3 块的起始单元，无引用编号。
- trajectory_id 1065__rep5 / unit_id 1 / 断言 a11 / query_id 1065
  - 题面前 30 词 <code>In a newsletter published in 2023, a special feature article is dedicated to a type of moss that has a yellow-green color, grows relatively low to the ground, and had</code>
  - 断言 <code>Brownseya serpentina</code>
  - Judge unknown / <code>The name Brownseya serpentina does not appear in any provided passage.</code>
  - unit_id 是第 1 块的起始单元，无引用编号。
- trajectory_id 1065__rep5 / unit_id 11 / 断言 a1 / query_id 1065
  - 题面前 30 词 <code>In a newsletter published in 2023, a special feature article is dedicated to a type of moss that has a yellow-green color, grows relatively low to the ground, and had</code>
  - 断言 <code>The TRILEPIDEA newsletter issue is dated December 2023.</code>
  - Judge unknown / <code>No passage mentions the TRILEPIDEA newsletter or a December 2023 date.</code>
  - unit_id 是第 3 块的起始单元，无引用编号。
- trajectory_id 1065__rep5 / unit_id 11 / 断言 a11 / query_id 1065
  - 题面前 30 词 <code>In a newsletter published in 2023, a special feature article is dedicated to a type of moss that has a yellow-green color, grows relatively low to the ground, and had</code>
  - 断言 <code>Brownseya serpentina</code>
  - Judge unknown / <code>No passage contains the name Brownseya serpentina.</code>
  - unit_id 是第 3 块的起始单元，无引用编号。
- trajectory_id 1065__rep5 / unit_id 6 / 断言 a1 / query_id 1065
  - 题面前 30 词 <code>In a newsletter published in 2023, a special feature article is dedicated to a type of moss that has a yellow-green color, grows relatively low to the ground, and had</code>
  - 断言 <code>The TRILEPIDEA newsletter issue is dated December 2023.</code>
  - Judge unknown / <code>No passage mentions the TRILEPIDEA newsletter or a December 2023 date.</code>
  - unit_id 是第 2 块的起始单元，无引用编号。
- trajectory_id 590__rep6 / unit_id 16 / 断言 r8 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>The castle is Stobhall Castle.</code>
  - Judge unknown / <code>The supplied passages do not reference Stobhall Castle or identify any castle as Stobhall Castle.</code>
  - unit_id 是第 4 块的起始单元，无引用编号。
- trajectory_id 229__rep2 / unit_id 1 / 断言 a4 / query_id 229
  - 题面前 30 词 <code>I am looking for the full name of (Person A) who meets this information:- - (Person A) was elected a fellow of the American Mathematical Society between 2005 and 2020</code>
  - 断言 <code>Robin Pemantle authored a 1997 paper titled “The probability that Brownian motion almost covers a line”.</code>
  - Judge unknown / <code>No passage provides evidence that Robin Pemantle authored a 1997 paper with that title.</code>
  - unit_id 是第 1 块的起始单元，无引用编号。
- trajectory_id 590__rep6 / unit_id 1 / 断言 r8 / query_id 590
  - 题面前 30 词 <code>Once, there was a British car designer who began his training as a designer between the years 1945-1955 (inclusive). He started his design career when he was 18. He completed</code>
  - 断言 <code>The castle is Stobhall Castle.</code>
  - Judge unknown / <code>No passage provides any information about a castle named Stobhall Castle.</code>
  - unit_id 是第 1 块的起始单元，无引用编号。
