# DO SPRAWDZENIA: ćwiczenia „Czytania kanji” (kursy kana i nihon)

Napisane przez AI, wymaga sprawdzenia przez osobę znającą japoński.

## 1. Teksty reguł i nazwy (src/bridge.py, `_YT["pl"]`)
Terminy: „sinoczytanie” = on'yomi, „japoczytanie” = kun'yomi, „czytanie całego słowa” = jukujikun.

```
"pl": {"on": "sinoczytanie (on)", "kun": "japoczytanie (kun)", "juku": "czytanie całego słowa",
           "t_kind": "Sinoczytanie czy japoczytanie?", "t_read": "Jak czytasz %s w tym słowie?",
           "t_word": "W którym słowie %s czyta się 「%s」?", "sub_on": "sino", "sub_kun": "japo",
           "r_okuri": "Po znaku stoi kana (okurigana): to typowy znak japoczytania.",
           "r_alone": "Kanji samo jako całe słowo czyta się zwykle po japońsku.",
           "r_comp": "W złożeniu kilku kanji zwykle obowiązuje sinoczytanie.",
           "r_comp_kun": "Wyjątek: to złożenie czyta się po japońsku, choć składa się z samych kanji.",
           "r_alone_on": "Wyjątek: ten pojedynczy znak czyta się po chińsku (podobnie 本 ほん, 茶 ちゃ, 肉 にく).",
           "r_suru": "Rzeczownik sinojapoński + する: czasownik, a kanji czytamy po chińsku.",
           "r_okuri_on": "Mimo kany po znaku tu jest sinoczytanie.",
           "r_juku": "Jukujikun: znaki pokazują znaczenie, a wymowę ma całe słowo naraz.",
           "c_rendaku": "W złożeniu pierwszy dźwięk się udźwięcznił (rendaku): %s → %s.",
           "c_handaku": "W złożeniu h zmieniło się w p: %s → %s.",
           "c_sokuon": "Końcówka skróciła się do っ (podwojenie spółgłoski): %s → %s."},
```

## 2. Automatyczny podział na on/kun (langs/yomi.py)
Rodzaj czytania wyliczony z danych (JmdictFurigana + listy czytań animCJK), nie ręcznie.
Słów: 2536. Odrzucone jako niepewne (nie trafiają do ćwiczeń): 四、十日、一日中、春雨、年中、お母さん、お父さん、弟子、踵、肺、蜂蜜、海苔、刺身、お茶、緑茶、上着、茶色、真っ直ぐ、百合、蜜蜂、病院、美容院、櫂、切符、席、切符売り場、入口、後ろ、金槌、文字、講義、割引、入院、退院、小さい、生きる、持ち上げる、の後ろに、奈良、生け花、絵、浮世絵、試合、葉書、切手、続く、個人的、個人、生きている、生、脂っぽい、場合、下さい、全て、生き、反応、続ける、取引、物語、続き、人達、納得、厳しい、役割、世界中

Słowa ze zmianą dźwięku (rendaku, h→p, っ), warto przejrzeć wyrywkowo (188):
三つ【みっつ】、四つ【よっつ】、六つ【むっつ】、八つ【やっつ】、三百【さんびゃく】、六百【ろっぴゃく】、八百【はっぴゃく】、三千【さんぜん】、八千【はっせん】、三日【みっか】、三日月【みかづき】、火山【かざん】、花火【はなび】、一足【いっそく】、村人【むらびと】、北海道【ほっかいどう】、一本【いっぽん】、三本【さんぼん】、六本【ろっぽん】、下山【げざん】、東西【とうざい】、西日【にしび】、南北【なんぼく】、北口【きたぐち】、南口【みなみぐち】、東口【ひがしぐち】、西口【にしぐち】、子供【こども】、作家【さっか】、神父【しんぷ】、旦那【だんな】、忍者【にんじゃ】、先輩【せんぱい】、人々【ひとびと】、血管【けっかん】、笑顔【えがお】、背骨【せぼね】、肋骨【ろっこつ】、前髪【まえがみ】、人参【にんじん】、昆布【こんぶ】、台所【だいどころ】、井戸【いど】、石鹸【せっけん】、障子【しょうじ】、縁側【えんがわ】、近所【きんじょ】、蛇口【じゃぐち】、上着【うわぎ】、手袋【てぶくろ】、下着【したぎ】、一回【いっかい】、夕方【ゆうがた】、決して【けっして】、時々【ときどき】、子供時代【こどもじだい】、夕暮れ【ゆうぐれ】、月曜日【げつようび】、火曜日【かようび】、水曜日【すいようび】、木曜日【もくようび】、金曜日【きんようび】、土曜日【どようび】、日曜日【にちようび】、日付【ひづけ】、誕生日【たんじょうび】、明け方【あけがた】、洪水【こうずい】、運河【うんが】、蜜蜂【みつばち】、毛皮【けがわ】、喫茶店【きっさてん】、学校【がっこう】、薬局【やっきょく】、宿泊所【しゅくはくじょ】、国境【こっきょう】、切符【きっぷ】、罰金【ばっきん】、出発【しゅっぱつ】、登山道【とざんどう】、登山【とざん】、切符売り場【きっぷうりば】、一方通行【いっぽうつうこう】、入口【いりぐち】、出口【でぐち】、仕事【しごと】、鉛筆【えんぴつ】、定規【じょうぎ】、金槌【かなづち】、言葉【ことば】、文法【ぶんぽう】、昔話【むかしばなし】、借金【しゃっきん】、出張【しゅっちょう】、小学校【しょうがっこう】、中学校【ちゅうがっこう】、骨折【こっせつ】、松葉杖【まつばづえ】、出血【しゅっけつ】、血液型【けつえきがた】、嫉妬深い【しっとぶかい】、嫉妬【しっと】、満足【まんぞく】、根性【こんじょう】、素晴らしい【すばらしい】、名付ける【なづける】、一緒に【いっしょに】、絶対【ぜったい】、札幌【さっぽろ】、名古屋【なごや】、平仮名【ひらがな】、生け花【いけばな】、折り紙【おりがみ】、仏教【ぶっきょう】、江戸時代【えどじだい】、国歌【こっか】、結果【けっか】、発展【はってん】、人数【にんずう】、手立て【てだて】、国家【こっか】、経済【けいざい】、発見【はっけん】、実験【じっけん】、実践【じっせん】、番組【ばんぐみ】、雑誌【ざっし】、記念日【きねんび】、結婚式【けっこんしき】、手紙【てがみ】、一般的【いっぱんてき】、人間的【にんげんてき】、我慢強い【がまんづよい】、熱心【ねっしん】、立派【りっぱ】、質素【しっそ】、頻繁【ひんぱん】、一定【いってい】、一方【いっぽう】、一生懸命【いっしょうけんめい】、その結果【そのけっか】、大丈夫【だいじょうぶ】、頑張って【がんばって】、人間【にんげん】、一緒【いっしょ】、中国【ちゅうごく】、実際【じっさい】、結婚【けっこん】、発表【はっぴょう】、一般【いっぱん】
