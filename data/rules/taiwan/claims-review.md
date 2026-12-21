# Taiwan claims: review list (step 4.2)

Source: Taiwan Claims Criteria (化粧品標示宣傳廣告涉及虛偽誇大或醫療效能認定準則, MOHW 2019-06-04, in force 2019-07-01, unamended) and its 4 annexes. 60 cards; 170 Annex 2 items extracted for the tests.

Interpretive choices:
- Annex 1 (34 items, false or exaggerated) and Annex 4 (20 items, medical efficacy) FAIL, one card per item, matched on the printed Chinese wording. The English patterns are my reading of the same items.
- Art.5(1) disease wording (treat, cure, heal, therapeutic, disease names such as eczema, psoriasis, dermatitis, rosacea) FAILs. The disease names are my reading of the article; the criteria list none.
- Art.5(2) drug or medical-device efficacy (drug, medical device, 醫療級, 藥品級) FAILs.
- Annex 2 wording PASSes (no card). Items marked *1 (抗屑, 抗痘, 抗菌, 改善黑眼圈 / 泡泡眼) WARN: allowed only with objective, impartial test data. Annex 2 note 6 lets wording be used across product types, so Annex 2 is not limited by category.
- Annex 3 oral-care claims (caries and enamel; tooth sensitivity; plaque and gums) WARN in oral products with the conditions (配合正確刷牙習慣, evidence, ingredient limits) and FAIL in other categories.
- Oral claims are kept out of the Art.5(1) disease card and Annex 4 item 10 (疼痛): Annexes 2 and 3 allow '降低牙周病發生率', '減少牙齦炎之發生率' and '減低敏感性牙齒疼痛' for toothpaste.
- Annex 4 item 13 '除毛、脫毛' (hair removal) FAILs as printed, also for depilatory products.
- Annex 4 item 20 '藥用、藥皂' : the transition marked *1 ended five years after the Act took effect (2024-07-01), so it FAILs now.
- Softened wording does not lower these to WARN (noSoftening), as for Japan and Korea.
- Not covered: Art.2 overall impression (images, sounds, product names read together), Art.3(1)-(3) (untrue, unsupported, outside the cosmetic definition) beyond the listed wording, whether the evidence for *1 / Annex 3 claims exists, and the '配合正確刷牙習慣' note on Annex 2 item 14 claims.

## Patterns

- Taiwan Claims Criteria Annex 1/1: 活化毛囊 | `活化毛囊|\bactivat\w* (the )?(hair )?follicles?`
- Taiwan Claims Criteria Annex 1/2: 刺激毛囊細胞 | `刺激毛囊細胞|\bstimulat\w* (the )?(hair )?follicles?`
- Taiwan Claims Criteria Annex 1/3: 增加毛囊角質細胞增生 | `增加毛囊角質細胞增生`
- Taiwan Claims Criteria Annex 1/4: 刺激毛囊讓髮絲再次生長不易脫落 | `刺激毛囊讓髮絲再次生長`
- Taiwan Claims Criteria Annex 1/5: 刺激毛囊不萎縮 | `刺激毛囊不萎縮`
- Taiwan Claims Criteria Annex 1/6: 堅固毛囊刺激新生秀髮 | `堅固毛囊|刺激新生秀髮|\bstrengthen\w* (the )?(hair )?follicles?`
- Taiwan Claims Criteria Annex 1/7: 增強(增加)自體免疫力 | `(增強|增加)(\(增加\))?自體免疫力|\b(boost|strengthen|enhanc)\w* (the )?(skin'?s? )?immun`
- Taiwan Claims Criteria Annex 1/8: 增強淋巴引流 | `增強淋巴引流|\blymphatic drainage\b`
- Taiwan Claims Criteria Annex 1/9: 改善微血管循環、功能強化微血管、增加血管含氧量提高肌膚帶氧率 | `改善微血管循環|功能強化微血管|增加血管含氧量|提高肌膚帶氧率|\bmicro-?circulation\b|\bcapillar(y|ies)\b`
- Taiwan Claims Criteria Annex 1/10: 促進細胞活動、深入細胞膜作用、減弱角化細胞、刺激細胞呼吸作用，提高肌膚細胞帶氧率 | `促進細胞活動|深入細胞膜|減弱角化細胞|刺激細胞呼吸|肌膚細胞帶氧率|\bcell(ular)? (respiration|activity)\b|\bcell membranes?\b`
- Taiwan Claims Criteria Annex 1/11: 進入甲母細胞和甲床深度滋潤 | `進入甲母細胞|甲床深度滋潤|\bnail (matrix|bed)\b`
- Taiwan Claims Criteria Annex 1/12: 刺激增長新的健康細胞、增加細胞新陳代謝 | `刺激增長新的健康細胞|增加細胞新陳代謝|\bnew (healthy )?cells\b|\bcell(ular)? (regeneration|metabolism)\b|\bregenerat\w* (skin )?cells\b`
- Taiwan Claims Criteria Annex 1/13: 促進肌膚神經醯胺合成 | `促進肌膚神經醯胺合成|\b(boost|stimulat|promot|increas)\w* ceramide (production|synthesis)\b`
- Taiwan Claims Criteria Annex 1/14: 維持上皮組織機能的運作 | `維持上皮組織機能`
- Taiwan Claims Criteria Annex 1/15: 放鬆肌肉牽引、減少肌肉牽引 | `放鬆肌肉牽引|減少肌肉牽引|\brelax\w* (the )?(facial )?muscles?\b`
- Taiwan Claims Criteria Annex 1/16: 重建皮脂膜、重建角質層 | `重建皮脂膜|重建角質層|\brebuild\w* (the )?(skin'?s? )?(barrier|stratum corneum|lipid barrier)\b`
- Taiwan Claims Criteria Annex 1/17: 促進(刺激)膠原蛋白合成、促進(刺激)膠原蛋白增生 | `(促進|刺激)(\((促進|刺激)\))?膠原蛋白(合成|增生)|\b(boost|stimulat|promot|increas)\w* collagen( production| synthesis)?\b`
- Taiwan Claims Criteria Annex 1/18: 有效預防落髮/抑制落髮/減少落髮、有效預防掉髮/抑制掉髮/減少掉髮 | `(預防|抑制|減少)(落髮|掉髮)|\b(prevent|reduc|stop)\w* hair ?(loss|fall)\b|\banti[- ]?hair ?(loss|fall)\b`
- Taiwan Claims Criteria Annex 1/19: 頭頂不再光禿禿、頭頂不再光溜溜 | `頭頂不再光禿禿|頭頂不再光溜溜|\bbald(ness)?\b`
- Taiwan Claims Criteria Annex 1/20: 避免稀疏、避免髮量稀少問題 | `避免稀疏|避免髮量稀少|\bprevent\w* (hair )?thinning\b`
- Taiwan Claims Criteria Annex 1/21: 預防(防止)肥胖紋、預防(防止)妊娠紋、緩減妊娠紋產生 | `(預防|防止)(\((預防|防止)\))?(肥胖紋|妊娠紋)|緩減妊娠紋產生|\b(prevent\w*|anti[- ]?)stretch ?marks?\b`
- Taiwan Claims Criteria Annex 1/22: 瘦身、減肥 | `瘦身|減肥|\bslimming\b|\bweight ?loss\b|\blose weight\b`
- Taiwan Claims Criteria Annex 1/23: 去脂、減脂、消脂、燃燒脂肪、減緩臀部肥油囤積 | `去脂|減脂|消脂|燃燒脂肪|減緩臀部肥油囤積|\bfat[- ]?burn|\bburns? fat\b|\breduc\w* (body )?fat\b`
- Taiwan Claims Criteria Annex 1/24: 預防脂肪細胞堆積 | `預防脂肪細胞堆積|\bfat cells?\b`
- Taiwan Claims Criteria Annex 1/25: 刺激脂肪分解酵素 | `刺激脂肪分解酵素|\blipolys|\blipolytic\b`
- Taiwan Claims Criteria Annex 1/26: 纖（孅）體、塑身、雕塑曲線 | `纖體|孅體|纖（孅）體|塑身|雕塑曲線|\bbody (contouring|sculpting|shaping)\b`
- Taiwan Claims Criteria Annex 1/27: 消除掰掰肉、消除蝴蝶袖、告別小腹婆 | `消除掰掰肉|消除蝴蝶袖|告別小腹婆`
- Taiwan Claims Criteria Annex 1/28: 減少橘皮組織 | `減少橘皮組織|\breduc\w* (the appearance of )?cellulite\b`
- Taiwan Claims Criteria Annex 1/29: 豐胸、隆乳、使胸部堅挺不下垂、感受托高集中的驚人效果 | `豐胸|隆乳|使胸部堅挺不下垂|托高集中|\bbreast (enhanc|enlarg|firm|lift|augment)\w*`
- Taiwan Claims Criteria Annex 1/30: 漂白、使乳暈漂成粉紅色 | `漂白|乳暈漂成粉紅色`
- Taiwan Claims Criteria Annex 1/31: 消除浮腫 | `消除浮腫|\b(o)?edema\b`
- Taiwan Claims Criteria Annex 1/32: 不過敏、零過敏、減過敏、抗過敏、舒緩過敏、修護過敏、過敏測試 | `不過敏|零過敏|減過敏|抗過敏|舒緩過敏|修護過敏|過敏測試|\bhypo-?allergenic\b|\banti[- ]?allerg|\ballergy[- ](tested|free)\b|\bnon-?allergenic\b`
- Taiwan Claims Criteria Annex 1/33: 醫藥級 | `醫藥級|\b(medical|pharmaceutical|pharma)[- ]grade\b`
- Taiwan Claims Criteria Annex 1/34: 鎮靜劑、鎮定劑 | `鎮靜劑|鎮定劑|\bsedative\b|\btranquil+i[sz]er\b`
- Taiwan Claims Criteria Annex 4/1: 換膚 | `換膚|\b(skin )?resurfacing\b|\bchemical peel\b`
- Taiwan Claims Criteria Annex 4/2: 平撫肌膚疤痕 | `平撫(肌膚)?疤痕|\bsmooth\w* (out )?scars?\b`
- Taiwan Claims Criteria Annex 4/3: 痘疤保證絕對完全消失 | `痘疤.{0,6}消失|\bscars?\b.{0,20}\b(disappear|gone)\b`
- Taiwan Claims Criteria Annex 4/4: 除疤、去痘疤 | `除疤|去痘疤|去疤|\b(remov|fad|reduc|eliminat|eras|heal)\w* (acne |pimple )?scars?\b|\bscar (removal|reduction)\b`
- Taiwan Claims Criteria Annex 4/5: 減少孕斑、減少褐斑 | `減少孕斑|減少褐斑|\bmelasma\b|\bchloasma\b`
- Taiwan Claims Criteria Annex 4/6: 消除(揮別)黑眼圈、消除(揮別)熊貓眼、消除(揮別)泡泡眼、消除(揮別)眼袋 | `(消除|揮別)(\((消除|揮別)\))?(黑眼圈|熊貓眼|泡泡眼|眼袋)|\b(eliminat|eras|remov|get rid of)\w* (your )?(dark circles|eye bags|under-eye bags|puffy eyes)\b`
- Taiwan Claims Criteria Annex 4/7: 預防(消除)橘皮組織、預防(消除)海綿組織 | `(預防|消除)(\((預防|消除)\))?(橘皮組織|海綿組織)|\b(prevent|eliminat|eras|remov)\w* cellulite\b|\banti-?cellulite\b`
- Taiwan Claims Criteria Annex 4/8: 消除狐臭 | `消除狐臭|\bbromhidrosis\b|\bosmidrosis\b`
- Taiwan Claims Criteria Annex 4/9: 預防抵抗感染、避免抵抗感染、加強抵抗感染 | `(預防|避免|加強)抵抗感染|抵抗感染|\b(prevent|fight|resist)\w* infections?\b`
- Taiwan Claims Criteria Annex 4/10: 消炎、抑炎、退紅腫、消腫止痛、發炎、疼痛 | `^(?!.*(牙|齒|口腔|口氣|\btooth|\bteeth\b|\bgums?\b|\boral\b|\bdental\b|\bplaque\b|\bcavit|\bmouth)).*(消炎|抑炎|退紅腫|消腫止痛|發炎|疼痛)|^(?!.*(牙|齒|口腔|口氣|\btooth|\bteeth\b|\bgums?\b|\boral\b|\bdental\b|\bplaque\b|\bcavit|\bmouth)).*(\banti-?inflammat|\binflammation\b|\b(reliev|sooth|eas)\w* pain\b|\bpainkill|\banalgesic\b)`
- Taiwan Claims Criteria Annex 4/11: 殺菌、抑制潮濕所產生的黴菌 | `殺菌|抑制潮濕所產生的黴菌|\bkills? (\d+(\.\d+)?% of )?(bacteria|germs|microbes)\b|\bsteriliz|\bdisinfect|\bantifungal\b|\banti-fungal\b`
- Taiwan Claims Criteria Annex 4/12: 防止瘀斑出現 | `防止瘀斑|\bbruis`
- Taiwan Claims Criteria Annex 4/13: 除毛、脫毛 | `除毛|脫毛|\bhair remov|\bremoves? (unwanted )?hair\b|\bdepilat`
- Taiwan Claims Criteria Annex 4/14: 修復受傷肌膚、修復受損肌膚 | `修復受傷肌膚|修復受損肌膚|\b(repair|heal)\w* (injured|damaged|wounded) skin\b|\bwounds?\b`
- Taiwan Claims Criteria Annex 4/15: 治療肌膚鬆弛、減輕肌膚鬆弛 | `(治療|減輕)肌膚鬆弛|\b(treat|reduc)\w* (skin )?sagging\b`
- Taiwan Claims Criteria Annex 4/16: 皺紋填補、消除皺紋、消除細紋、消除表情紋、消除法令紋、消除魚尾紋、消除伸展紋 | `皺紋填補|消除(皺紋|細紋|表情紋|法令紋|魚尾紋|伸展紋)|\b(eliminat|eras|remov|get rid of)\w* (all )?(wrinkles|fine lines|expression lines|crow'?s feet|stretch ?marks)\b|\bwrinkle fill`
- Taiwan Claims Criteria Annex 4/17: 微針滾輪、雷(鐳)射、光療、微晶瓷、鑽石微雕 | `微針滾輪|雷射|鐳射|雷\(鐳\)射|光療|微晶瓷|鑽石微雕|\bmicro-?needl|\bmicrodermabrasion\b|\blaser (treatment|therapy|effect|results?)\b|\blight therapy\b`
- Taiwan Claims Criteria Annex 4/18: 生髮、毛髮生長、促進毛髮生長、刺激毛髮生長 | `生髮|毛髮生長|(促進|刺激)毛髮生長|\bhair (re)?growth\b|\bgrows? (new )?hair\b`
- Taiwan Claims Criteria Annex 4/19: 睫毛（毛髮）增多 | `睫毛(\(毛髮\)|（毛髮）)?增多|毛髮增多|\blash growth\b|\bgrows? (your )?(eye)?lashes\b|\bmore (eye)?lashes\b`
- Taiwan Claims Criteria Annex 4/20: 藥用、藥皂、藥水、藥劑 | `藥用|藥皂|藥水|藥劑|\bmedicated\b|\bmedicinal\b`
- Taiwan Claims Criteria Art.5(1): Prevention, relief, diagnosis or treatment of disease | `^(?!.*(牙|齒|口腔|口氣|\btooth|\bteeth\b|\bgums?\b|\boral\b|\bdental\b|\bplaque\b|\bcavit|\bmouth)).*(治療|治癒|根治|痊癒|療效|疾病|濕疹|異位性皮膚炎|皮膚炎|乾癬|牛皮癬|香港腳|足癬|灰指甲|脂漏性|酒糟|白斑症|富貴手|\btreats?\b|\btreating\b|\bcures?\b|\bheals?\b|\btherapeutic\b|\bdiseases?\b|\beczema\b|\bpsoriasis\b|\bdermatitis\b|\brosacea\b|athlete'?s foot\b|\bvitiligo\b)`
- Taiwan Claims Criteria Art.5(2): Drug or medical-device efficacy | `醫療級|藥品級|醫療器材|\bmedical device\b|\bdrug\b|\bclinical[- ]grade\b`
- Taiwan Claims Criteria Annex 2 note 1: Annex 2 wording marked *1 (anti-dandruff, anti-acne, antibacterial, dark circles) | `抗屑|抗痘|抗菌|(幫助|改善|淡化|調理)(黑眼圈|熊貓眼|泡泡眼)|\banti-?dandruff\b|\banti-?acne\b|\banti-?bacterial\b|\bdark circles\b|\bpuffy eyes\b`
- Taiwan Claims Criteria Annex 3/1: Caries and enamel (fluoride, total fluorine 1500 ppm or less, or another ingredient with these effects) | `齲齒|蛀牙|琺瑯質|強健牙齒|抗酸蝕|牙齦問題|固齒護齦|強健牙齦|牙齦\(組織\)|\bcavit(y|ies)\b|\bcaries\b|\benamel\b|\bacid erosion\b`
- Taiwan Claims Criteria Annex 3/2: Tooth sensitivity (potassium citrate 5.53% or less, potassium nitrate 5% or less, or another ingredient) | `敏感性牙齒|牙齒因冷、?熱、?碰觸|抗敏感|\bsensitive teeth\b|\b(tooth|dental|dentin) (hyper)?sensitivity\b`
- Taiwan Claims Criteria Annex 3/3: Plaque and gums (triclosan 0.3% or less, or another ingredient) | `(減少|抑制)牙菌斑|牙齦炎|牙結石|牙齦出血|牙齦流血|牙齦護理|減少牙齦問題|口腔問題之發生率|細菌滋生之發生率|\bgingivitis\b|\btartar\b|\bbleeding gums\b|\b(reduc|prevent|fight)\w* plaque\b`
