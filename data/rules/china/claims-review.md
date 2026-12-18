# China claim cards: review list (step 2.3)

Status words are verbatim in the cited source; the claim patterns (which label wording
triggers each rule) are our interpretation. Regulation Art.16 source: https://www.gov.cn/gongbao/content/2020/content_5525087.htm

| Card | Citation | Verdict | Pattern (abridged) |
|---|---|---|---|
| Hair dye (染发) | NMPA 2021 No.49 Classification Table 1/01 | WARN (register as special) | `^(?!.*(protect\|preserv\|maintain\|lock\|keep\|extend\|护色\|锁色\|固色)).*(染发\|染髮\|hair ?dye\|\bdyes? (the )?hair\|\bhair colou?r(s\|ing\|ant)?\b\|\bcolou?rs? (th...` |
| Perm or straightening (烫发) | NMPA 2021 No.49 Classification Table 1/02 | WARN (register as special) | `(烫发\|烫直\|拉直头发\|头发拉直\|\bperm(s\|ed\|ing)?\b\|permanent wav\|hair straighten\|straighten(s\|ing)? (the )?hair\|hair relaxer\|relax(es\|ing)? (the )?hair)` |
| Spot removal and whitening (祛斑美白) | NMPA 2021 No.49 Classification Table 1/03 | WARN (register as special) | `^(?!.*(teeth\|tooth\|牙)).*(祛斑\|淡斑\|美白\|增白\|亮白\|提亮肤色\|痘印\|whiten\|skin[- ]lighten\|lighten(s\|ing)? (the )?(skin\|complexion)\|dark spots?\|age spots?\|sun sp...` |
| Sun protection (防晒) | NMPA 2021 No.49 Classification Table 1/04 | WARN (register as special) | `(防晒\|\bspf\b\|\bpa ?\+\|sun ?screen\|sun ?block\|sun protection\|protects? (the )?(skin \|lips )?(against\|from) (the )?(sun\|uv)\|\buv[ab]?[- ](protection\|...` |
| Anti-hair-loss (防脱发) | NMPA 2021 No.49 Classification Table 1/05 | WARN (register as special) | `(防脱\|脱发\|掉发\|固发\|hair ?loss\|hair ?fall\|hair shedding\|reduc(es\|ing) shedding\|thinning hair\|hair thinning)` |
| For pregnant or breastfeeding women | NMPA 2021 No.49 Classification Table 3/C | WARN (register as special) | `(孕妇\|孕期\|孕产\|哺乳\|pregnan\|breast[- ]?feeding\|nursing mothers?\|lactating\|expecting mothers?\|(mums?\|moms?\|mothers?)[- ]to[- ]be)` |
| Hair growth or hormone-regulating (促进生发) | NMPA 2021 No.49 Classification Table 1/05 note | FAIL | `((?<!产)生发\|育发\|毛发再生\|头发再生\|调节激素\|^(?!.*\b(reduc\|slow\|inhibit\|minimi[sz]\|unwanted\|remov\|less)).*\bhair (re)?growth\|\bgrows? (new \|back \|more )?hair\|...` |
| Antibacterial or anti-inflammatory acne products | NMPA 2021 No.49 Classification Table 1/06 note | FAIL | `^(?=.*(痘\|粉刺\|acne\|pimples?\|breakouts?\|blemish\|comedo\|blackheads?\|whiteheads?))(?=.*(杀菌\|抗菌\|抑菌\|除菌\|消炎\|抗炎\|调节激素\|anti[- ]?bacteri\|anti[- ]?microb\|k...` |
| Scars, scalds, burns or broken skin | NMPA 2021 No.49 Classification Table 1/08 note | FAIL | `(疤痕\|瘢痕\|祛疤\|去疤\|烫伤\|烧伤\|伤口\|破损\|\bscars?\b\|\bscarring\b\|\bscalds?\b\|\bburns?\b\|\bwounds?\b\|broken skin)` |
| Deodorant by inhibiting microbes | NMPA 2021 No.49 Classification Table 1/14 note | FAIL | `^(?=.*(除臭\|体臭\|异味\|狐臭\|腋臭\|odou?r\|deodor\|smell\|\bb\.?o\.?\b))(?=.*(菌\|微生物\|bacteri\|microb\|germ))` |
| Pathological hyperhidrosis | NMPA 2021 No.49 Classification Table 1/20 note | FAIL | `(多汗症\|病理性多汗\|hyperhidrosis\|excessive (sweating\|perspiration))` |
| Medical terms or medical effects | NMPA 2021 No.77 Labeling Measures Art.19(1) | FAIL | `(治疗\|治愈\|疗效\|药效\|医治\|根治\|处方\|消炎\|抗炎\|止痒\|湿疹\|皮炎\|银屑病\|牛皮癣\|抗过敏\|脱敏\|药妆\|医学护肤\|械字号\|\bcures?\b\|\bcured\b\|\bheals?\b\|\bhealing\b\|\btreat(s\|ing\|ment)? (of...` |
| False, exaggerated or absolute words | NMPA 2021 No.77 Labeling Measures Art.19(2) | FAIL | `(最\|第一\|首选\|顶级\|极品\|万能\|百分之百\|永久\|彻底\|特效\|奇效\|神效\|立竿见影\|\bbest\b\|number one\|\bno\. ?1\b\|#1\b\|\bthe most\b\|\bforever\b\|\bmiracle\|\bpermanently\b\|100 ?...` |
| Endorsement by doctors, hospitals or state bodies | NMPA 2021 No.77 Labeling Measures Art.19(9) | FAIL | `(医生推荐\|医师推荐\|皮肤科医生推荐\|专家推荐\|医院推荐\|医院专用\|医疗机构\|dermatologists?[- ](recommended\|approved\|endorsed\|developed)\|doctors?[- ](recommended\|approved\|endorsed)\...` |
| Assertions or guarantees of efficacy or safety | NMPA 2021 No.77 Labeling Measures Art.19(10) | FAIL | `(保证\|无副作用\|零副作用\|无任何副作用\|无刺激\|零刺激\|绝对安全\|100 ?% ?安全\|guarantee\|no side[- ]effects?\|zero side[- ]effects?\|without side[- ]effects?\|100 ?% safe\|completely...` |
