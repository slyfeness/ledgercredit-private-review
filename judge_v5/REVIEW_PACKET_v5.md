# LedgerCredit M2 v5 私有核验包

答案实体已遮蔽。同一占位符表示该题被遮蔽的参考答案。题面前缀与模型选中的 question_span 分别列出。

## 断言

### 254
- 题面前 30 词 <code>What is the name of the band and their third full-length album, which was released in the last 2 years of the 1980s and the following year, after this album&#x27;s …</code>
- 实体对应表
  - <code>B</code> / <code>The Bangles</code> / <code>band</code>
  - <code>U</code> / <code>Purdue University</code> / <code>university</code>
  - <code>A</code> / <code>Bala S. Manian</code> / <code>Academy Award winner</code>
  - <code>C</code> / <code>Patti Poppe</code> / <code>CEO of two Fortune 500 companies</code>
- 原文跨度与断言
  - k1 / <code>released in the last 2 years of the 1980s and the following year</code> / <code>the band’s third full‑length album was released in the last two years of the 1980s and the following year</code>
  - k2 / <code>the band played a concert at an on-campus venue of a university</code> / <code>the band played a concert at an on‑campus venue of a university</code>
  - k3 / <code>is a land-grant institution</code> / <code>the university is a land‑grant institution</code>
  - k4 / <code>opened in the second half of the 1800s</code> / <code>the university opened in the second half of the 1800s</code>
  - k5 / <code>a winner of an Academy Award in the 1990s earned a PhD in the 1970s at this university</code> / <code>the Academy Award winner earned a PhD in the 1970s at this university</code>
  - k6 / <code>a person, who later became a CEO of two Fortune 500 Companies, graduated from this university with a BS in the same year of the band&#x27;s show at the same university</code> / <code>the person who later became a CEO of two Fortune 500 companies graduated from this university with a BS in the same year as the band’s concert</code>

### 642
- 题面前 30 词 <code>A TV show aired in the 1990s. Two actors that starred in it attended the same university. The show won fewer than four wards and was nominated for more than …</code>
- 实体对应表
  - <code>P</code> / <code>the TV show</code> / <code>TV show</code>
- 原文跨度与断言
  - k1 / <code>A TV show aired in the 1990s</code> / <code>The TV show aired sometime between 1990 and 1999.</code>
  - k2 / <code>Two actors that starred in it attended the same university</code> / <code>Two of the actors who starred in the TV show both attended the same university.</code>
  - k3 / <code>The show won fewer than four wards</code> / <code>The TV show won fewer than four awards.</code>
  - k4 / <code>was nominated for more than two</code> / <code>The TV show was nominated for more than two awards.</code>
  - k5 / <code>One of the awards it won was due to the work of an artist who had also worked on famous musicians&#x27; music videos and missed out on the same award with one of the previous projects they had worked on</code> / <code>One award the TV show won was for work by an artist who had also created music videos for famous musicians and had previously missed that same award with one of those music‑video projects.</code>
  - k6 / <code>A 2010 review of the show described the aforementioned pair of actors as its &#x27;alpha and omega.&#x27;</code> / <code>A 2010 review of the TV show called the two starring actors its &quot;alpha and omega&quot;.</code>
  - k7 / <code>The writer of this review wrote an article for the same paper about decorating their house in the following year</code> / <code>The writer of the 2010 review authored a house‑decorating article for the same newspaper in the following year.</code>

### 925
- 题面前 30 词 <code>A very influential figure in the formation of a well-known club was fatally wounded whilst trying to recruit a star player in his hometown. The influential figure was known to …</code>
- 实体对应表
  - <code>P</code> / <code>Ewert Nene</code> / <code>influential figure in the formation of Kaizer Chiefs</code>
- 原文跨度与断言
  - k1 / <code>very influential figure in the formation of a well-known club</code> / <code>P was a very influential figure in the formation of a well‑known club</code>
  - k2 / <code>fatally wounded whilst trying to recruit a star player in his hometown</code> / <code>P was fatally wounded whilst trying to recruit a star player in his hometown</code>
  - k3 / <code>influential figure was known to be persuasive and not short of words</code> / <code>P was known to be persuasive and not short of words</code>
  - k4 / <code>star player went on to play for the team he was being recruited for, even after the unfortunate incident</code> / <code>The star player that P was trying to recruit went on to play for the team P was recruiting for, even after the incident</code>

### 551
- 题面前 30 词 <code>There is a professional football player who was retired from playing as of 2020 after making over 300 appearances in their career. After their time as a player was finished, …</code>
- 实体对应表
  - <code>P</code> / <code>[答案实体]</code> / <code>professional football player</code>
- 原文跨度与断言
  - k1 / <code>was retired from playing as of 2020 after making over 300 appearances in their career</code> / <code>[答案实体] was retired from playing as of 2020 after making over 300 career appearances</code>
  - k2 / <code>After their time as a player was finished, they moved into a professional career</code> / <code>After retiring, [答案实体] moved into a professional career</code>
  - k3 / <code>In 2007, they played in a cup game where they were noted in a match report for saving a substitute&#x27;s shot</code> / <code>In 2007 [答案实体] played in a cup game and a match report noted him saving a substitute&#x27;s shot</code>
  - k4 / <code>In 2011, they were substituted after making a mistake that led to a goal</code> / <code>In 2011 [答案实体] was substituted after a mistake that led to a goal</code>
  - k5 / <code>They joined a new club in 2015, for whom they made 7 league appearances, one of which was in a draw where their team equalized in added time</code> / <code>In 2015 [答案实体] joined a new club, made 7 league appearances, and one of those appearances was in a draw where his team equalized in added time</code>
  - k6 / <code>The following season, he signed for a new club, for whom he only made 1 appearance</code> / <code>In the following season [答案实体] signed for a new club and made only 1 appearance</code>
  - k7 / <code>He finished his career on a different continent, before appearing in another player&#x27;s testimonial match in 2023</code> / <code>[答案实体] finished his career on a different continent and later appeared in a testimonial match in 2023</code>

### 1233
- 题面前 30 词 <code>This series, which aired in the 2000s, consists of hour-long episodes. It revolves around the protagonist&#x27;s fateful encounter with someone that leads to romance, only for their careers to ultimately …</code>
- 实体对应表
  - <code>S</code> / <code>[答案实体]</code> / <code>target series</code>
- 原文跨度与断言
  - k1 / <code>aired in the 2000s</code> / <code>The series aired in the 2000s.</code>
  - k2 / <code>consists of hour-long episodes</code> / <code>The series consists of hour-long episodes.</code>
  - k3 / <code>revolves around the protagonist&#x27;s fateful encounter with someone that leads to romance</code> / <code>The series revolves around the protagonist&#x27;s fateful encounter with someone that leads to romance.</code>
  - k4 / <code>only for their careers to ultimately pull them apart</code> / <code>In the series, the characters&#x27; careers ultimately pull them apart.</code>
  - k5 / <code>One of the lead actors debuted in 2004</code> / <code>One of the lead actors of the series debuted in 2004.</code>
  - k6 / <code>another rose to fame after securing victory in a 1990s talent competition organized by a broadcasting network</code> / <code>Another lead actor rose to fame after winning a 1990s talent competition organized by a broadcasting network.</code>

### 1243
- 题面前 30 词 <code>Before 2023, this individual was born to an actress who debuted in a major Hollywood film. Initially aspiring to become a lawyer, they studied and lived in the United States …</code>
- 实体对应表
  - <code>P</code> / <code>this individual</code> / <code>actor</code>
- 原文跨度与断言
  - k1 / <code>Before 2023, this individual was born to an actress who debuted in a major Hollywood film.</code> / <code>P was born to an actress who debuted in a major Hollywood film before 2023.</code>
  - k2 / <code>Initially aspiring to become a lawyer, they studied and lived in the United States for seven years.</code> / <code>P initially aspired to become a lawyer and studied and lived in the United States for seven years.</code>
  - k3 / <code>However, in 1990, they made their acting debut with another newcomer.</code> / <code>P made their acting debut in 1990 with another newcomer.</code>
  - k4 / <code>Years later, in an interview, the same actress revealed that this actor was quite selective about working with female co-stars, often preferring to work with other actresses over her.</code> / <code>In an interview, the actress said P was selective about working with female co‑stars, often preferring other actresses over her.</code>
  - k5 / <code>In addition to starring in numerous films, this individual also directed a movie, before the year 2000.</code> / <code>P directed a movie before the year 2000, in addition to starring in numerous films.</code>

### 97
- 题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with …</code>
- 实体对应表
  - <code>P</code> / <code>Limoblaze</code> / <code>artist</code>
- 原文跨度与断言
  - k1 / <code>a bachelor&#x27;s degree in biochemistry</code> / <code>the artist had a bachelor&#x27;s degree in biochemistry</code>
  - k2 / <code>a master&#x27;s degree in business management</code> / <code>the artist had a master&#x27;s degree in business management</code>
  - k3 / <code>had released 5 albums</code> / <code>the artist had released 5 albums</code>
  - k4 / <code>began with music production</code> / <code>the artist&#x27;s journey in the music industry began with music production</code>
  - k5 / <code>in 2019, they bagged an international award ahead of other top artists in that category</code> / <code>in 2019, the artist bagged an international award ahead of other top artists in that category</code>
  - k6 / <code>got engaged to their spouse in 2021</code> / <code>the artist got engaged to their spouse in 2021</code>

### 1254
- 题面前 30 词 <code>Before 2023, this individual was born in pre-partition India. During the 1950s, they relocated from one city to another, with the distance between the two cities, by walking, being approximately …</code>
- 实体对应表
  - <code>P</code> / <code>[答案实体]</code> / <code>actor</code>
- 原文跨度与断言
  - k1 / <code>Before 2023, this individual was born in pre-partition India.</code> / <code>The individual was born in pre-partition India before 2023.</code>
  - k2 / <code>During the 1950s, they relocated from one city to another, with the distance between the two cities, by walking, being approximately 383 to 556 kilometers.</code> / <code>In the 1950s they moved between two cities a walking distance of roughly 383–556 km.</code>
  - k3 / <code>During this time, they got a prominent role in a play.</code> / <code>During that period they obtained a prominent role in a play.</code>
  - k4 / <code>Notably, they portrayed the father of an actor who was merely four years younger.</code> / <code>They portrayed the father of an actor only four years younger than themselves.</code>
  - k5 / <code>Alongside their acting career, they were actively involved in theater since the 1960s.</code> / <code>They have been actively involved in theater since the 1960s alongside their acting career.</code>
  - k6 / <code>They got married and received numerous prestigious awards and accolades for their contributions to the industry.</code> / <code>They married and received many prestigious awards and accolades for industry contributions.</code>

### 1191
- 题面前 30 词 <code>Can you find the match number of the tournament and the year of the tournament based on the following clues?  1. During the winning moment, the score of one of …</code>
- 实体对应表
  - <code>P</code> / <code>the match</code> / <code>match</code>
- 原文跨度与断言
  - k1 / <code>During the winning moment, the score of one of the two batsmen was in the range of 85-100 runs (inclusive).</code> / <code>During the winning moment, the score of one of the two batsmen was between 85 and 100 runs inclusive.</code>
  - k2 / <code>They won the match with 45-60 balls (inclusive) remaining.</code> / <code>They won the match with between 45 and 60 balls remaining.</code>
  - k3 / <code>One of the unbeaten batsmen at the winning moment became the 3rd highest wicket-taker for their team in that tournament.</code> / <code>One of the unbeaten batsmen at the winning moment became the third highest wicket‑taker for their team in that tournament.</code>
  - k4 / <code>The batsman who had the highest score in that tournament for the losing team was dismissed by one of the unbeaten batsmen in that match.</code> / <code>The batsman who had the highest score in that tournament for the losing team was dismissed by one of the unbeaten batsmen in that match.</code>

### 69
- 题面前 30 词 <code>I need the last name of a certain individual that matches this description: 1. As of 2016, the individual stated that they dreamt about living in America had a degree …</code>
- 实体对应表
  - <code>P</code> / <code>Nicole [答案实体]</code> / <code>individual</code>
  - <code>S</code> / <code>Naetochukwu [答案实体]</code> / <code>spouse</code>
- 原文跨度与断言
  - k1 / <code>As of 2016, the individual stated that they dreamt about living in America had a degree in economics.</code> / <code>As of 2016, the individual stated that they dreamt about living in America and had a degree in economics.</code>
  - k2 / <code>In a 2022 news article, the individual was trolled on social media as being ugly, even trolled by an old school senior.</code> / <code>In a 2022 news article, the individual was trolled on social media as being ugly.</code>
  - k3 / <code>In a 2022 news article, the individual was trolled on social media as being ugly, even trolled by an old school senior.</code> / <code>In the 2022 news article, the individual was trolled by an old school senior.</code>
  - k4 / <code>It was also stated in the article that they began dating their spouse at the age of 22.</code> / <code>The individual began dating their spouse at the age of 22.</code>
  - k5 / <code>As of 2022, it was stated that the individual&#x27;s spouse was born in the United States</code> / <code>As of 2022, the individual&#x27;s spouse was born in the United States.</code>
  - k6 / <code>and the spouse&#x27;s father owned an investment company.</code> / <code>The spouse&#x27;s father owned an investment company.</code>

## 新抽轨迹的判定样本

### supported（15/26）
- 642__rep2 / unit_id 4 / 断言 k1
  - 题面前 30 词 <code>A TV show aired in the 1990s. Two actors that starred in it attended the same university. The show won fewer than four wards and was nominated for more than …</code>
  - 断言 <code>The TV show aired sometime between 1990 and 1999.</code>
  - 理由 <code>The passage gives the first and last air dates (1989‑1998), which fall within 1990‑1999.</code>
  - c16.s23 <code>first_aired: 5 July 1989</code>
  - c16.s24 <code>last_aired: 14 May 1998</code>
  - 片段 c16 <code>… Howard West, Andrew Scheinman, (1991–1993), Jerry Seinfeld (1996–1998), Alec Berg (1997–1998), Jeff Schaffer (1997–1998)<br>camera: Multi-camera<br>runtime: 22–24 minutes<br>company: * Giggling Goose Productions (1989, pilot), * Fred Barron Productions (1990, season 1), * West/Shapiro Productions, * Castle Rock Entertainment<br>network: NBC<br>first_aired: 5 July 1989<br>last_aired: 14 May 1998<br>related: Curb Your Enthusiasm<br><br>Seinfeld ( ) is an American television sitcom created by Larry David and Jerry Seinfeld that originally aired on NBC from July 5, 1989, to May 14, 1998, with a total of nine seasons …</code>
- 97__rep2 / unit_id 1 / 断言 k2
  - 题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with …</code>
  - 断言 <code>the artist had a master&#x27;s degree in business management</code>
  - 理由 <code>The passage explicitly states the artist has a master&#x27;s in Business Management.</code>
  - c1.s13 <code>&quot;Omo I have a Bsc in Biochemistry and a master&#x27;s in Business Management from the University of Hull England.</code>
  - 片段 c1 <code>… Thank you Jesus,&quot; excited Limoblaze captioned as he shares lovely photos from the graduation ceremony with his wife and friends.<br><br>View this post on Instagram<br><br>Before now, the reach records artist had shared a tweet in December listing all his academic achievements. &quot;Omo I have a Bsc in Biochemistry and a master&#x27;s in Business Management from the University of Hull England. I have a diploma in Business management too and Prince2 certification in project management.&quot; Limo wrote on twitter.<br><br>Recall December also witnessed the release of his latest project, Sunday In Lagos, and the announcement of his signing to US-based label, Reach Records. …</code>
- 401__rep5 / unit_id 5 / 断言 k6
  - 题面前 30 词 <code>What is the pen name of the author who was born in Indianna in the 1900s and was a first cousin of a different well-known author who died in the …</code>
  - 断言 <code>P passed away in the 1990s</code>
  - 理由 <code>The passage records [答案实体]&#x27;s death date as 11 March 1996, which is in the 1990s.</code>
  - c61.s10 <code>death_date: 11 March 1996</code>
  - 片段 c61 <code>---<br>title: [答案实体] - Wikipedia<br>author: Authority control databases<br>date: 2005-10-11<br>---<br>name: [答案实体] Ensley<br>pseudonym: [答案实体]<br>birth_date: 24 November 1907<br>birth_place: Indianapolis, Indiana<br>death_date: 11 March 1996<br>death_place: Tucson, Arizona<br>occupation: Author<br>genre: Fantasy<br>notableworks: * The Mabinogion tetralogy, * The Cross and the Sword, * Witch House, * The Sword Is Forged<br><br>[答案实体] (24 November 1907 – 11 March 1996) was the pen name of Evangeline Wilna …</code>
- 871__rep6 / unit_id 2 / 断言 k1
  - 题面前 30 词 <code>In the 1970s, a TV show was aired in which a divorcee main character had two daughters, one of which felt neglected by a narrow-minded girl. This TV show was …</code>
  - 断言 <code>the TV show aired in the 1970s</code>
  - 理由 <code>The passage states the show aired from December 16 1975 to May 28 1984, confirming it aired in the 1970s.</code>
  - c6.s28 <code>One Day at a Time is an American television sitcom that aired on CBS from December 16, 1975, to May 28, 1984.</code>
  - 片段 c6 <code>… Patricia Fass Palmer, Perry Grant, Katherine Green, Allan Manings, Bud Wiser<br>camera: Multi-camera setup, videotape<br>runtime: 24 minutes<br>company: T.A.T. Communications Company(seasons 1–7)Embassy Television(seasons 8–9)<br>channel: CBS<br>first_aired: 16 December 1975<br>last_aired: 28 05 1984<br>related: One Day at a Time (2017–2020)<br><br>One Day at a Time is an American television sitcom that aired on CBS from December 16, 1975, to May 28, 1984. It stars Bonnie Franklin as a divorced mother raising two teenage daughters, played by Mackenzie Phillips and Valerie Bertinelli, set in Indianapolis.<br><br>Background<br><br>The series was created by Whitney Blake and Allan Manings, a husband-and-wife writing duo who had both been actors …</code>
- 619__rep2 / unit_id 3 / 断言 k1
  - 题面前 30 词 <code>Born in Europe but later forging a distinguished career on the opposite shores of the Atlantic, this second-generation veteran rose to prominence within a North American force integral to the …</code>
  - 断言 <code>P was born in Europe and later built a distinguished career in North America</code>
  - 理由 <code>The passage states Dallaire was born in Denekamp, Netherlands (Europe) and joined the Canadian army, showing a distinguished North American career.</code>
  - c15.s8 <code>- June 25, 1946, Denekamp, Netherlands (age 78)</code>
  - c15.s10 <code>The son of a Canadian soldier, Dallaire joined the Canadian army in 1964 and earned a B.S. degree at the Royal Military College in Kingston, Ontario, in 1969.</code>
  - 片段 c15 <code>---<br>title: Roméo Dallaire<br>author: Peter Saracino Freelance Defense Journalist<br>date: 2018-11-23<br>---<br>Roméo Dallaire<br><br>- Born:<br><br>- June 25, 1946, Denekamp, Netherlands (age 78)<br><br>Roméo Dallaire (born June 25, 1946, Denekamp, Netherlands) is a Canadian army officer who led the ill-fated United Nations peacekeeping mission (1993–94) in Rwanda.<br><br>The son of a Canadian soldier, Dallaire joined the Canadian army in 1964 and earned a B.S. degree …</code>
- 1206__rep8 / unit_id 2 / 断言 k4
  - 题面前 30 词 <code>This research publication, published before July 2021, was co-authored by eight individuals. The study focused on developing methods to produce novel baked goods with enhanced consumer value by incorporating unconventional …</code>
  - 断言 <code>by December 2023 at the latest, one of the authors held the position of Associate Professor</code>
  - 理由 <code>The author list includes Nataliia Cherevychna identified as &quot;PhD, Associate Professor*&quot;, confirming an author held that position.</code>
  - c8.s42 <code>Nataliia Cherevychna</code>
  - c8.s43 <code>PhD, Associate Professor*</code>
  - 片段 c8 <code>… During processing and long-term storage of fruits, ox-<br><br>idation processes occur in them, which lead to qualitative<br><br>FORMATION OF<br><br>QUALITY INDICATORS<br><br>OF PRODUCTS BASED<br><br>ON FRUITS AND<br><br>BERRIES<br><br>Oksana Davydova<br><br>Corresponding author<br><br>Doctor of Economic Sciences, Professor,<br><br>Head of Department*<br><br>E-mail: davydova_oks@ukr.net<br><br>Nataliia Cherevychna<br><br>PhD, Associate Professor*<br><br>Dmytro Kramarenko<br><br>PhD, Associate Professor*<br><br>Svitlana Sysoieva<br><br>PhD, Associate Professor*<br><br>Krystyna Nechepurenko<br><br>PhD*<br><br>*Department of Hotel and Restaurant Business<br><br>Simon Kuznets Kharkiv<br><br>National University of Economics<br><br>Nauky аve., 9-A, Kharkiv, Ukraine, 61166<br><br>Fruits and berries are an integral part …</code>
- 97__rep2 / unit_id 7 / 断言 k6
  - 题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with …</code>
  - 断言 <code>the artist got engaged to their spouse in 2021</code>
  - 理由 <code>The passage reports Limoblaze got engaged in 2021.</code>
  - c35.s7 <code>Limoblaze is Engaged!!</code>
  - 片段 c35 <code>---<br>title: Wedding Bells: Limoblaze Proposes to His Best Friend, Favour Emma<br>author: Vikoko<br>date: 2021-09-07<br>---<br>Wedding Bells: Limoblaze Proposes to His Best Friend, Favour Emma<br><br>Limoblaze is Engaged!! The multi-award-winning Afrogospel star finally proposes to his long time best friend, Favour Emma, and She said Yes!!<br><br>In a special surprise proposal graced by prominent Nigerian singer turn Pastor Banky W alongside his gorgeous Wife Adesua Etomi, Limoblaze took the next …</code>
- 1247__rep5 / unit_id 11 / 断言 k2
  - 题面前 30 词 <code>An American film released between 2013 and 2023 with an ensemble cast. Two of the actors in this film have previously worked together on a TV show. This film&#x27;s gross …</code>
  - 断言 <code>the film was released in a year between 2013 and 2023</code>
  - 理由 <code>Passage states that &quot;Heaven Is for Real (2014)&quot; was directed, giving a release year within 2013‑2023.</code>
  - c53.s14 <code>He has since directed films such as The Man in the Iron Mask (1998), We Were Soldiers (2002), Secretariat (2010) and Heaven Is for Real (2014).</code>
  - 片段 c53 <code>… came to prominence by writing the screenplay for the historical drama film Braveheart (1995). His work on the film earned him a nomination for the Academy Award for Best Original Screenplay and a Writers Guild of America Award in the same category. He has since directed films such as The Man in the Iron Mask (1998), We Were Soldiers (2002), Secretariat (2010) and Heaven Is for Real (2014).<br><br>Early life and education<br><br>Born in Jackson, Tennessee, he lived in Memphis and Henderson County, Tennessee before moving to Virginia. Wallace began writing stories at the age of seven. He graduated from E.C. Glass High School in Lynchburg, Virginia and attended Duke …</code>
- 1209__rep8 / unit_id 4 / 断言 k4
  - 题面前 30 词 <code>This series, released prior to 2015, is known by four other titles. The story follows a protagonist who, after losing their beloved to a crime, dedicated their life to uncovering …</code>
  - 断言 <code>The actor who plays a main lead started his career with a role in a series that aired in the 1990s.</code>
  - 理由 <code>The actor’s break into the industry was in the 1999 series School 2, which aired in the 1990s.</code>
  - c16.s19 <code>Chun made his break into the entertainment industry in the KBS teen drama School 2 (1999).</code>
  - 片段 c16 <code>… Korea<br>education: Sangji University - B.A. and M.A. in Physical Education<br>occupation: Actor<br>years_active: 1997–present<br>agent: KJ Company<br>module: transparent %천정명 千正明<br><br>child: yes<br>headercolor: transparent<br>hangul: %천정명<br>hanja: 千正明<br><br>Chun Jung-myung (, born November 29, 1980) is a South Korean actor. Chun made his break into the entertainment industry in the KBS teen drama School 2 (1999). He is best known for his leading roles in TV dramas such as Fashion 70&#x27;s (2005), Goodbye Solo (2006), What&#x27;s Up Fox? (2006), Cinderella&#x27;s Sister (2010), The Duo, Glory Jane (2011), [答案实体] (2014), Heart to Heart (2015), and The Master of Revenge …</code>
- 1209__rep8 / unit_id 2 / 断言 k3
  - 题面前 30 词 <code>This series, released prior to 2015, is known by four other titles. The story follows a protagonist who, after losing their beloved to a crime, dedicated their life to uncovering …</code>
  - 断言 <code>The story follows a protagonist who, after losing their beloved to a crime, devoted their life to uncovering the truth.</code>
  - 理由 <code>The plot description says the protagonist’s first love was murdered, he became a prosecutor, and devoted his career to finding the truth.</code>
  - c8.s21 <code>Cha Woo-jin&#x27;s first love, Seung-hee, was murdered 15 years ago.</code>
  - c8.s22 <code>Obsessed with finding her killer, Woo-jin became a prosecutor and has since devoted his career to putting violent criminals behind bars.</code>
  - c8.s23 <code>With ten days left before the statute of limitations on Seung-hee&#x27;s case runs out, Woo-jin meets a 17-year-old high school girl named Jo Eun-bi who looks exactly like Seung-hee.</code>
  - 片段 c8 <code>… first_aired: 24 August 2014<br>last_aired: 26 October 2014<br><br>[答案实体] () is a 2014 South Korean television series starring Chun Jung-myung and Kim So-hyun. It aired on OCN from August 24 to October 26, 2014 on Sundays at 23:00 for 10 episodes.<br><br>Plot<br><br>Cha Woo-jin&#x27;s first love, Seung-hee, was murdered 15 years ago. Obsessed with finding her killer, Woo-jin became a prosecutor and has since devoted his career to putting violent criminals behind bars. With ten days left before the statute of limitations on Seung-hee&#x27;s case runs out, Woo-jin meets a 17-year-old high school girl …</code>
- 619__rep2 / unit_id 7 / 断言 k2
  - 题面前 30 词 <code>Born in Europe but later forging a distinguished career on the opposite shores of the Atlantic, this second-generation veteran rose to prominence within a North American force integral to the …</code>
  - 断言 <code>P is a second‑generation veteran who rose to prominence in a North American force that is integral to the continent’s defence</code>
  - 理由 <code>Passage states he is the son of a Canadian soldier (second‑generation) and notes his promotion to brigadier general, indicating prominence in the Canadian force.</code>
  - c31.s9 <code>Roméo Dallaire (born June 25, 1946, Denekamp, Netherlands) is a Canadian army officer who led the ill-fated United Nations peacekeeping mission (1993–94) in Rwanda.</code>
  - c31.s12 <code>He was promoted in 1989 to the rank of brigadier general.</code>
  - 片段 c31 <code>---<br>title: Roméo Dallaire<br>author: Peter Saracino Freelance Defense Journalist<br>date: 2018-11-23<br>---<br>Roméo Dallaire<br><br>- Born:<br><br>- June 25, 1946, Denekamp, Netherlands (age 78)<br><br>Roméo Dallaire (born June 25, 1946, Denekamp, Netherlands) is a Canadian army officer who led the ill-fated United Nations peacekeeping mission (1993–94) in Rwanda.<br><br>The son of a Canadian soldier, Dallaire joined the Canadian army in 1964 and earned a B.S. degree at the Royal Military College in Kingston, Ontario, in 1969. During his career as an artilleryman, he held various appointments in Canada and Germany, …</code>
- 1209__rep8 / unit_id 2 / 断言 k1
  - 题面前 30 词 <code>This series, released prior to 2015, is known by four other titles. The story follows a protagonist who, after losing their beloved to a crime, dedicated their life to uncovering …</code>
  - 断言 <code>The series was released before the year 2015.</code>
  - 理由 <code>The passage states the series first aired on 24 August 2014, which is before 2015.</code>
  - c8.s16 <code>first_aired: 24 August 2014</code>
  - 片段 c8 <code>… TV series) - Wikipedia<br>date: 2014-07-05<br>---<br>genre: Crime drama Mystery Thriller<br>writer: Kim Yong-kyun Kim Pyung-joong<br>director: Jang Hyuk-rin<br>starring: Chun Jung-myungKim So-hyun<br>country: South Korea<br>language: Korean<br>num_episodes: 10<br>producer: Han Ji-sung<br>runtime: 60 minutes<br>company: MiiN Pictures<br>network: OCN<br>first_aired: 24 August 2014<br>last_aired: 26 October 2014<br><br>[答案实体] () is a 2014 South Korean television series starring Chun Jung-myung and Kim So-hyun. It aired on OCN from August 24 to October 26, 2014 on Sundays at 23:00 for 10 episodes.<br><br>Plot<br><br>Cha Woo-jin&#x27;s first love, …</code>
- 1206__rep8 / unit_id 1 / 断言 k1
  - 题面前 30 词 <code>This research publication, published before July 2021, was co-authored by eight individuals. The study focused on developing methods to produce novel baked goods with enhanced consumer value by incorporating unconventional …</code>
  - 断言 <code>was published before July 2021</code>
  - 理由 <code>The passage lists the publication date as 2021-04-30, which is before July 2021.</code>
  - c3.s3 <code>date: 2021-04-30</code>
  - 片段 c3 <code>---<br>title: [答案实体]<br>date: 2021-04-30<br>---<br>[答案实体]<br><br>Abstract<br><br>The object of research: technology for the production of waffles of increased consumer value with a fat filling using non-traditional plant raw materials.<br><br>Investigated problem: the problem of the …</code>
- 97__rep6 / unit_id 2 / 断言 k5
  - 题面前 30 词 <code>As of 2021, an artist with a bachelor&#x27;s degree in biochemistry and a master&#x27;s degree in business management had released 5 albums. Their journey in the music industry began with …</code>
  - 断言 <code>in 2019, the artist bagged an international award ahead of other top artists in that category</code>
  - 理由 <code>The passage reports the artist won Best International Act in 2019, beating several top artists.</code>
  - c9.s15 <code>In 2019, Limoblaze shocked the UK gospel community by beating the likes of Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle to win Best International Act at the Premier Gospel Awards.</code>
  - 片段 c9 <code>… from Lecraes 12 second video response to Limos 2020 Set me free remix challenge submission, the respect is mutual. Limoblaze was featured on Reach Records Summer 2020 Playlist project, so hopefully he wont need to wait much longer for his dream collaboration.<br><br>In 2019, Limoblaze shocked the UK gospel community by beating the likes of Jonathan McReynolds, Todd Dulaney, Tasha Cobbs and Joe Mettle to win Best International Act at the Premier Gospel Awards. Speaking about the win he said: I do not look to awards for validation, but it tells me that people are paying attention to me and that my name is in the conversation. The Premier Gospel Awards was a highlight for me …</code>
- 401__rep5 / unit_id 5 / 断言 k1
  - 题面前 30 词 <code>What is the pen name of the author who was born in Indianna in the 1900s and was a first cousin of a different well-known author who died in the …</code>
  - 断言 <code>P was born in Indianna in the 1900s</code>
  - 理由 <code>The passage states [答案实体] was born on 24 November 1907 (1900s) in Indianapolis, Indiana.</code>
  - c61.s7 <code>pseudonym: [答案实体]</code>
  - c61.s8 <code>birth_date: 24 November 1907</code>
  - 片段 c61 <code>---<br>title: [答案实体] - Wikipedia<br>author: Authority control databases<br>date: 2005-10-11<br>---<br>name: [答案实体] Ensley<br>pseudonym: [答案实体]<br>birth_date: 24 November 1907<br>birth_place: Indianapolis, Indiana<br>death_date: 11 March 1996<br>death_place: Tucson, Arizona<br>occupation: Author<br>genre: Fantasy<br>notableworks: * The Mabinogion tetralogy, * The Cross and the Sword, * Witch House, * The Sword Is Forged<br><br>[答案实体] (24 November 1907 …</code>

### partial（4/4）
- 408__rep4 / unit_id 2 / 断言 k2
  - 题面前 30 词 <code>There is a software developer who, sometime after 2010 but before 2023, claimed to have designed and created a solar-powered fridge. They were known to live a rustic lifestyle sometime …</code>
  - 断言 <code>Joey Hess was known to live a rustic lifestyle sometime after 2012 and before 2023 and described his location as “in a hole in the map.”</code>
  - 理由 <code>Passage indicates Joey Hess lives off‑grid in a solar‑powered cabin (rustic lifestyle) after 2012, but does not contain the phrase “in a hole in the map.”</code>
  - 归类 partial_evidence
  - c7.s16 <code>He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary.</code>
  - 片段 c7 <code>… the debian-installer, as well as other tools like debconf. He wrote the ikiwiki wiki engine; and co-founded (with me) the Branchable hosting service for ikiwiki. He wrote git-annex, and ran a couple of successful crowdfunding campaigns to work on it full time. He lives in the eastern US, off-grid, in a solar-powered cabin, conserving power when necessary. He has retired from Debian.<br><br>The interview was done over email. This is a write-up of the messages into a linear form, to make it easier to read. All questions are by me, all answers by Joey, except in some places edited …</code>
- 1209__rep8 / unit_id 3 / 断言 k2
  - 题面前 30 词 <code>This series, released prior to 2015, is known by four other titles. The story follows a protagonist who, after losing their beloved to a crime, dedicated their life to uncovering …</code>
  - 断言 <code>The series is known by four alternative titles.</code>
  - 理由 <code>The passage lists alternative titles for the series, showing it is known by other names, but it does not explicitly state that there are exactly four titles.</code>
  - 归类 partial_evidence
  - c14.s35 <code>- 리셋 ( Korea, Republic of)</code>
  - c14.s36 <code>- Riset ( Korea, Republic of)</code>
  - 片段 c14 <code>… Name | Airdate | Trailer |<br><br>|---|---|---|<br><br>| 1x10: Episode 10 | Oct 26, 2014 | |<br><br>| 1x09: Episode 9 | Oct 19, 2014 | |<br><br>| 1x08: Episode 8 | Oct 12, 2014 |<br><br>Cast<br><br>Extra Details<br><br>Also known as:<br><br>- 리셋 ( Korea, Republic of)<br><br>- Riset ( Korea, Republic of)<br><br>- Crying Game<br><br>- Ten Days Ago</code>
- 619__rep2 / unit_id 7 / 断言 k4
  - 题面前 30 词 <code>Born in Europe but later forging a distinguished career on the opposite shores of the Atlantic, this second-generation veteran rose to prominence within a North American force integral to the …</code>
  - 断言 <code>P later commanded forces in a contentious war in the 1990s and critically examined that war in a book</code>
  - 理由 <code>Passage confirms he commanded UNAMIR in the 1990s; another passage mentions his book, but no single passage contains both facts together.</code>
  - 归类 partial_evidence
  - c31.s13 <code>In 1993 Dallaire took command of the UN Assistance Mission for Rwanda (UNAMIR).</code>
  - 片段 c31 <code>… in Kingston, Ontario, in 1969. During his career as an artilleryman, he held various appointments in Canada and Germany, including command of the 5e Régiment d&#x27;Artillerie Légère du Canada in Quebec. He was promoted in 1989 to the rank of brigadier general.<br><br>In 1993 Dallaire took command of the UN Assistance Mission for Rwanda (UNAMIR). As a lightly armed force of approximately 2,500 troops, UNAMIR was given a mandate to oversee the peace agreement ending a civil war. The death of the Rwandan president, however, whose plane was shot down over Kigali airport in April 1994, triggered …</code>
- 1209__rep8 / unit_id 3 / 断言 k5
  - 题面前 30 词 <code>This series, released prior to 2015, is known by four other titles. The story follows a protagonist who, after losing their beloved to a crime, dedicated their life to uncovering …</code>
  - 断言 <code>The actress who plays another main character debuted at a young age and later became recognized through a supporting role in another series.</code>
  - 理由 <code>The passage notes the actress began her career as a child actress, confirming an early debut, but does not mention a later supporting role that gave her recognition.</code>
  - 归类 partial_evidence
  - c15.s26 <code>Kim began her career as a child actress in 2006, initially gaining attention for playing pivotal roles in Moon Embracing the Sun (2012) and Missing You (2013).</code>
  - 片段 c15 <code>… is known for her leading roles in the youth series Who Are You: School 2015 (2015), historical dramas The Emperor: Owner of the Mask (2017), The Tale of Nokdu (2019), River Where the Moon Rises (2021), and the action-comedy Good Boy (2025).<br><br>Kim began her career as a child actress in 2006, initially gaining attention for playing pivotal roles in Moon Embracing the Sun (2012) and Missing You (2013). She took on her first leading role in teen drama Ma Boy (2012) and transitioned into adult roles in several television series. She also hosted MBC&#x27;s music program Music Core and survival reality show Under Nineteen in 2019.<br><br>Kim has been dubbed …</code>

### unknown（10/31）
- 1206__rep8 / unit_id 2 / 断言 k5
  - 题面前 30 词 <code>This research publication, published before July 2021, was co-authored by eight individuals. The study focused on developing methods to produce novel baked goods with enhanced consumer value by incorporating unconventional …</code>
  - 断言 <code>another author co-authored a paper focused on creating quality indicators for botanical products</code>
  - 理由 <code>There is no evidence linking any of the authors to a paper on quality indicators for botanical products.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c8 <code>---<br>title: Formation of quality indicators of products based on fruits and berries<br>author: Authors<br>date: 2018-04-01<br>---<br>Available via license: CC BY 4.0<br><br>Content may be subject to copyright.<br><br>73<br><br>Technology and Equipment of Food Production: food technology<br><br>Therefore, under current conditions, nutrition must meet<br><br>not only …</code>
- 401__rep5 / unit_id 4 / 断言 k3
  - 题面前 30 词 <code>What is the pen name of the author who was born in Indianna in the 1900s and was a first cousin of a different well-known author who died in the …</code>
  - 断言 <code>P taught chemical engineering</code>
  - 理由 <code>There is no evidence in the passages that [答案实体] taught chemical engineering.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c49 <code>… 27, 1969) was an American author, Olympic athlete, scientist, expert on guided missiles, university president, and public servant. He was first cousin of the author [答案实体]. Furnas participated in the 5,000-meter event at the 1920 Olympic Games in Antwerp, Belgium.<br><br>He taught chemical engineering at Yale University, and directed the airplane division of Curtiss-Wright during World War II. He became the ninth chancellor of the private University of Buffalo in 1954. After guiding the University through the merger process with the State University of New York …</code>
- 642__rep2 / unit_id 2 / 断言 k7
  - 题面前 30 词 <code>A TV show aired in the 1990s. Two actors that starred in it attended the same university. The show won fewer than four wards and was nominated for more than …</code>
  - 断言 <code>The writer of the 2010 review authored a house‑decorating article for the same newspaper in the following year.</code>
  - 理由 <code>No evidence of a writer authoring a house‑decorating article the following year.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c6 <code>… was released on September 17, 2010 to 2,625 theaters nationwide and worldwide by Lionsgate. It has been shown in its 3D format. The film gained a strong cult following among audiences and fans, forming a big fanbase. Co-director Ben Gluck, stars briefly in the film as the announcer on the radio of Garn and Debbie&#x27;s car. The film received an Annie Award nomination for Best Animated Feature (losing to How to Train Your Dragon). It was also supposed to received a Golden Globe nomination in the …</code>
- 401__rep5 / unit_id 4 / 断言 k2
  - 题面前 30 词 <code>What is the pen name of the author who was born in Indianna in the 1900s and was a first cousin of a different well-known author who died in the …</code>
  - 断言 <code>P was a first cousin of a different well-known author who died in the 60s</code>
  - 理由 <code>No passage explicitly states that [答案实体] was a first cousin of another author who died in the 1960s.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c49 <code>… Buffalo<br>term_start1: 1962<br>term_end1: 1966<br>predecessor1: Himself as Chancellor<br>successor1: Martin Meyerson<br>party: Republican<br><br>Clifford Cook Furnas (October 24, 1900 – April 27, 1969) was an American author, Olympic athlete, scientist, expert on guided missiles, university president, and public servant. He was first cousin of the author [答案实体]. Furnas participated in the 5,000-meter event at the 1920 Olympic Games in Antwerp, Belgium.<br><br>He taught chemical engineering at Yale University, and directed the airplane division of Curtiss-Wright during World War II. He became the ninth chancellor of …</code>
- 1206__rep8 / unit_id 2 / 断言 k6
  - 题面前 30 词 <code>This research publication, published before July 2021, was co-authored by eight individuals. The study focused on developing methods to produce novel baked goods with enhanced consumer value by incorporating unconventional …</code>
  - 断言 <code>one of the authors has an academic background in commodities within the field of customs</code>
  - 理由 <code>No passage shows an author with an academic background in commodities or customs.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c10 <code>---<br>date: 2024-05-13<br>---<br>| # | ID | Abstract |<br><br>|---|---|---|<br><br>| 1 | abs-1 |<br><br>Ornamental plants are one of the agricultural commodities that have high economic value. In Indonesia, the ornamental plant business has shown significant growth in recent years. Behind the significant growth, there are various challenges that must be faced by farmers or business actors. Therefore, an effective business development …</code>
- 642__rep2 / unit_id 2 / 断言 k6
  - 题面前 30 词 <code>A TV show aired in the 1990s. Two actors that starred in it attended the same university. The show won fewer than four wards and was nominated for more than …</code>
  - 断言 <code>A 2010 review of the TV show called the two starring actors its &quot;alpha and omega&quot;.</code>
  - 理由 <code>No 2010 review calling the actors &quot;alpha and omega&quot; is present.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c6 <code>---<br>title: Alpha and Omega<br>date: 2010-09-17<br>---<br>Alpha and Omega is a 2010 3D American computer-animated comedy-drama film, produced by Crest Animation Productions and Richard Rich. The film is directed by Anthony Bell and Ben Gluck, starring the voices of Justin Long, Hayden Panettiere, Christina Ricci, Chris Carmack, Dennis Hopper (in his final film appearance …</code>
- 642__rep2 / unit_id 1 / 断言 k2
  - 题面前 30 词 <code>A TV show aired in the 1990s. Two actors that starred in it attended the same university. The show won fewer than four wards and was nominated for more than …</code>
  - 断言 <code>Two of the actors who starred in the TV show both attended the same university.</code>
  - 理由 <code>No passage provides information about the actors&#x27; university attendance.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c2 <code>… - Wikipedia<br>date: 2011-01-24<br>---<br>This is a list of comedy television series (including web television and miniseries) which feature lesbian, gay, bisexual, and transgender characters. Non-binary, pansexual, asexual, and graysexual characters are also included. The orientation can be portrayed on-screen, described in the dialogue or mentioned.<br><br>1930s<br><br>**Table 1**<br><br>| Show | Character | Actor | Notes | Network Series run |<br>|---|---|---|---|---|<br>| Byng Ho!&#x27;Queue For Song | Bawdy but British | Douglas Byng | Douglas Byng was the first female impersonator on UK …</code>
- 871__rep6 / unit_id 2 / 断言 k10
  - 题面前 30 词 <code>In the 1970s, a TV show was aired in which a divorcee main character had two daughters, one of which felt neglected by a narrow-minded girl. This TV show was …</code>
  - 断言 <code>the actor began his show business at the beginning of his 30s</code>
  - 理由 <code>There is no evidence about an actor beginning show business in his early 30s.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c12 <code>… for a man who is the godfather of a major organized crime family, but he does it because he wants to be a better parent to his own children than his parents were to him. He tries (unsuccessfully) to hide the nature of his business and give his children a &quot;normal&quot; upbringing, and does all he can to</code>
- 401__rep5 / unit_id 1 / 断言 k4
  - 题面前 30 词 <code>What is the pen name of the author who was born in Indianna in the 1900s and was a first cousin of a different well-known author who died in the …</code>
  - 断言 <code>P became a chancellor in a university whose English translation of their motto is &quot;Sound Mind in a Sound Body&quot; as of 2023</code>
  - 理由 <code>No university with the motto translation &quot;Sound Mind in a Sound Body&quot; is mentioned, nor any chancellorship for the subject.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c5 <code>… Gulf Coast University, will deliver the keynote address before University of Virginia Rector George Martin formally installs Henry as chancellor. The college&#x27;s eighth chancellor will then deliver her inaugural address.<br><br>A biologist with extensive experience in higher education, Henry spent 16 years in a variety of positions at Florida Gulf Coast University. She was a founding faculty member at FGCU, was faculty senate president and served as a member of the University Board of Trustees. Henry served as dean of the FGCU College of Arts and …</code>
- 619__rep2 / unit_id 2 / 断言 k3
  - 题面前 30 词 <code>Born in Europe but later forging a distinguished career on the opposite shores of the Atlantic, this second-generation veteran rose to prominence within a North American force integral to the …</code>
  - 断言 <code>P began his career during a mid‑20th‑century conflict characterised by tension rather than direct combat</code>
  - 理由 <code>No passage links the start of his career to a specific mid‑20th‑century tension‑based conflict.</code>
  - 无引用句。以下片段来自本次判定的分块，供核对。
  - 片段 c10 <code>… Germany (aged 60)<br><br>What was George Patton&#x27;s childhood like?<br><br>Where was George Patton educated?<br><br>What was George Patton most famous for?<br><br>How did George Patton die?<br><br>George Patton (born November 11, 1885, San Gabriel, California, U.S.—died December 21, 1945, Heidelberg, Germany) was a U.S. Army officer who was an outstanding practitioner of mobile tank warfare in the European and Mediterranean theatres during World War II. His strict discipline, toughness, and self-sacrifice elicited exceptional pride within his ranks, and the general was colourfully referred to as …</code>
