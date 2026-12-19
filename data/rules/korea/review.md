# Korea rule cards: review list (step 3.1b)

Source: MFDS Notice 2026-19 (in force 2026-03-18). Annex 1: 1077 entries; Annex 2: 248 entries.

Interpretive choices:
- English/INCI names come from other official lists with the same CAS number (1004 entries bridged) and 89 curated names.
- A source card's English names are used only when all its CAS numbers are in the Korean entry, or the Korean entry is a group ("및 그 염류") that falls inside the source card. A single salt never takes a whole group's names.
- Curated names cover entries with no CAS link to the other lists (e.g. Diazolidinyl Urea, MDM Hydantoin, Cyclopentasiloxane, Sodium Lauroyl Sarcosinate, Benzophenone-4, the hair dye salts). Each is checked against EU CosIng by scripts/verify_korea_curated.py: 80 are INCI names whose CosIng CAS matches the Korean entry; 6 are CosIng INCI names for Korean entries with no CAS (Methylchloroisothiazolinone, rh-Oligopeptide-1, Triethanolamine, Triisopropanolamine, Polyacrylamide, Henna). Unverifiable synonyms (Iscotrizinol, Bemotrizinol, Sulisobenzone and the like) were dropped.
- Annex 1 entries banned only above a threshold or when a quality standard is not met (asbestos in talc, peroxide value of limonene and terpenes, secondary amines, petroleum impurities, microplastics in rinse-off products) are conditional: WARN, not FAIL. Plain Talc and Limonene therefore WARN.
- Annex 2 preservative limits are applied whatever the function: Sodium Lauroyl Sarcosinate ("rinse-off only; other products banned") FAILs in leave-on; Triethanolamine is capped at 2.5% in leave-on.
- 점막 (mucosa) = lip, eye and oral products (as approved for Japan); 두발용 제품류 = hair care and perm/straightening; 손발톱용 = nail products.
- Annex 1 entries marked 1) (62) are allowed only as hair dye ingredients meeting Annex 2: FAIL outside hair dyes.
- Zinc oxide and titanium dioxide UV caps (25%) are WARN only, because both are also colorants.
- Remarks about aerosols, children under 13, amines, pH and nitrosamines are shown in the message, not checked.

Rule contract (2026-12-18):
- Names: Korean names and chemical names are printed in the MFDS annexes; English names come from the CAS bridge and are printed in the ASEAN annexes or China STSC (data/sources/asean, data/sources/china are listed as sources). "X and its salts" passes as ASEAN's printed "X (INN) and its salts" (contract nameForm). Curated names are in curated-aliases.json (CosIng-verified).
- Annex 2 quotes: the name cell and every line of the limit cell. The 100% limits that mark the other product type as unrestricted (e.g. leave-on only entries) are derived, not printed, so annex-2 keeps the LIMIT_IN_QUOTE gap for them.

## Bridged names dropped (not printed in the saved sources) — 0

## Conditional bans (WARN) — 63
- 무기 나이트라이트(소듐나이트라이트 제외)
- 디에칠렌글라이콜 (다만, 비의도적 잔류물로서 0.1% 이하인 경우는 제외)
- 과산화물가가 20mmol/L을 초과하는 d-리모넨
- 과산화물가가 20mmol/L을 초과하는 dl-리모넨
- 과산화물가가 20mmol/L을 초과하는 l-리모넨
- 「마약류 관리에 관한 법률」 제2조에 따른 마약류(다만, 같은 법 제2조제4호 단서에 따른 대마씨유 및 대마씨추출물의 테트라하이드로칸나비놀 및 칸나비디올에 대하여는 「식품의 기준 및 규격」에서 정한 기준에 적합한 경우는 제외)
- 메칠유게놀(다만, 식물추출물에 의하여 자연적으로 함유되어 다음 농도 이하인 경우에는 제외. 향료원액을 8% 초과하여 함유하는 제품 0.01%, 향료원액을 8% 이하로 함유하는 제품 0.004%, 방향용 크림 0.002%, 사용 후 씻어내는 제품 0.001%, 기타 0.0002%)
- 메탄올(에탄올 및 이소프로필알콜의 변성제로서만 알콜 중 5%까지 사용)
- 2급 아민함량이 0.5%를 초과하는 모노알킬아민, 모노알칸올아민 및 그 염류
- 미세플라스틱(세정, 각질제거 등의 제품*에 남아있는 5mm 크기 이하의 고체플라스틱)
- 바륨염(바륨설페이트 및 색소레이크희석제로 사용한 바륨염은 제외)
- 방사성물질(다만, 제품에 포함된 방사능의 농도 등이 「생활주변방사선 안전관리법」 제15조의 규정에 적합한 경우 제외)
- 브루신(에탄올의 변성제는 제외)
- 사프롤(천연에센스에 자연적으로 함유되어 그 양이 최종제품에서 100ppm을 넘지 않는 경우는 제외)
- 석유 정제과정에서 얻어지는 부산물(증류물, 가스오일류, 나프타, 윤활그리스, 슬랙왁스, 탄화수소류, 알칸류, 백색 페트롤라툼을 제외한 페트롤라툼, 연료오일, 잔류물). 다만, 정제과정이 완전히 알려져 있고 발암물질을 함유하지 않음을 보여줄 수 있으면 예외로 한다.
- 부타디엔 0.1%를 초과하여 함유하는 석유정제물(가스류, 탄화수소류, 알칸류, 증류물, 라피네이트)
- 디메칠설폭사이드(DMSO)로 추출한 성분을 3% 초과하여 함유하고 있는 석유 유래물질
- 벤조[a]피렌 0.005%를 초과하여 함유하고 있는 석유화학 유래물질, 석탄 및 목타르 유래물질
- 설폰아미드 및 그 유도체(톨루엔설폰아미드/포름알데하이드수지, 톨루엔설폰아미드/에폭시수지는 제외)
- 과산화물가가 10mmol/L을 초과하는 Cedrus atlantica의 오일 및 추출물
- 셀렌 및 그 화합물(셀레늄아스파테이트는 제외)
- (8-[(4-아미노-2-니트로페닐)아조]-7-하이드록시-2-나프틸)트리메칠암모늄 및 그 염류(베이직브라운 17의 불순물로 있는 베이직레드 118 제외)
- 과산화물가가 10mmol/L을 초과하는 Abies balsamea잎의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는 Abies sibirica 잎의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는 Abies alba열매의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는 Abies alba 잎의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는 Abies pectinata잎의 오일 및 추출물
- 아크릴아마이드(다만, 폴리아크릴아마이드류에서 유래되었으며, 사용 후 씻어내지 않는 바디화장품에 0.1ppm, 기타 제품에 0.5ppm 이하인 경우에는 제외)
- 에스텔의 유리알릴알코올농도가 0.1%를 초과하는 알릴에스텔류
- 과산화물가가 10mmol/L을 초과하는 이소디프렌
- 인체 세포.조직 및 그 배양액(다만, 배양액 중 별표 3의 인체 세포.조직 배양액 안전기준에 적합한 경우는 제외)
- 자일렌(다만, 화장품 원료의 제조공정에서 용매로 사용되었으나 완전히 제거할 수 없는 잔류용매로서 화장품법 시행규칙 [별표 3] 자. 손발톱용 제품류 중 1), 2), 3), 5)에 해당하는 제품 중 0.01%이하, 기타 제품 중 0.002% 이하인 경우 제외)
- 카본블랙(다만, 불순물 중 벤조피렌과 디벤즈(a,h)안트라센이 각각 5ppb 이하이고 총 다환방향족탄화수소류(PAHs)가 0.5ppm 이하인 경우에는 제외)
- 과산화물가가 10mmol/L을 초과하는 Cupressus sempervirens 잎의 오일 및 추출물
- 대한민국약전(식품의약품안전처 고시) ‘탤크’항 중 석면기준에 적합하지 않은 탤크
- 과산화물가가 10mmol/L을 초과하는 테르펜 및 테르페노이드(다만, 리모넨류는 제외)
- 과산화물가가 10mmol/L을 초과하는 신핀 테르펜 및 테르페노이드(sinpine terpenes and terpenoids)
- 과산화물가가 10mmol/L을 초과하는 테르펜 알코올류의 아세테이트
- 과산화물가가 10mmol/L을 초과하는 테르펜하이드로카본
- 과산화물가가 10mmol/L을 초과하는 α-테르피넨
- 과산화물가가 10mmol/L을 초과하는 γ-테르피넨
- 과산화물가가 10mmol/L을 초과하는 테르피놀렌
- 과산화물가가 10mmol/L을 초과하는 피누스(Pinus)속을 스팀증류하여 얻은 투르펜틴
- 과산화물가가 10mmol/L을 초과하는 투르펜틴검(피누스(Pinus)속)
- 과산화물가가 10mmol/L을 초과하는 투르펜틴 오일 및 정제오일
- 과산화물가가 10mmol/L을 초과하는 Thuja Occidentalis나무줄기의 오일
- 과산화물가가 10mmol/L을 초과하는 Thuja Occidentalis잎의 오일 및 추출물
- 2급 아민함량이 5%를 초과하는 패티애씨드디알킬아마이드류 및 디알칸올아마이드류
- 페루발삼(Myroxylon pereirae의 수지)[다만, 추출물(extracts) 또는 증류물(distillates)로서 0.4% 이하인 경우는 제외]
- 푸로쿠마린류(예 : 트리옥시살렌, 8-메톡시소랄렌, 5-메톡시소랄렌)(천연에센스에 자연적으로 함유된 경우는 제외. 다만, 자외선차단제품 및 인공선탠제품에서는 1ppm 이하이어야 한다.)
- 과산화물가가 10mmol/L을 초과하는 Pinus nigra잎과 잔가지의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는 Pinus mugo잎과 잔가지의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는Pinus mugo pumilio 잎과 잔가지의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는 Pinus cembra아세틸레이티드 잎 및 잔가지의 추출물
- 과산화물가가 10mmol/L을 초과하는 Pinus cembra잎과 잔가지의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는Pinus species잎과 잔가지의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는 Pinus sylvestris잎과 잔가지의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는 Pinus palustris잎과 잔가지의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는 Pinus pumila잎과 잔가지의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는Pinus pinaste 잎과 잔가지의 오일 및 추출물
- 과산화물가가 10mmol/L을 초과하는Picea mariana잎의 오일 및 추출물
- 형광증백제(다만, Fluorescent Brightener 367은 손발톱용 제품류 중 베이스코트, 언더코트, 네일폴리시, 네일에나멜, 탑코트에 0.12% 이하일 경우는 제외)
- 4-히드록시-3-메톡시신나밀알코올의벤조에이트(천연에센스에 자연적으로 함유된 경우는 제외)

## Restrictions kept as full text (WARN) — 38
- Preservatives: 4,4-디메칠-1,3-옥사졸리딘(디메칠옥사졸리딘) — 0.05% (다만, 제품의 pH는 6을 넘어야 함)
- Preservatives: 무기설파이트 및 하이드로젠설파이트류 — 유리 SO2로 0.2%
- Preservatives: 벤조익애씨드, 그 염류 및 에스텔류 — 산으로서 0.5% (다만, 벤조익애씨드 및 그 소듐염은 사용 후 씻어내는 제품에는 산으로서 2.5%)
- Preservatives: 벤질알코올 — 1.0% (다만, 두발 염색용 제품류에 용제로 사용할 경우에는 10%)
- Preservatives: 보레이트류(소듐보레이트, 테트라보레이트) — 밀납, 백납의 유화의 목적으로 사용 시 0.76% (이 경우, 밀납.백납 배합량의 1/2을 초과할 수 없다) | 기타 목적에는 사용금지
- Preservatives: 5-브로모-5-나이트로-1,3-디옥산 — 사용 후 씻어내는 제품에 0.1% (다만, 아민류나 아마이드류를 함유하고 있는 제품에는 사용금지) | 기타 제품에는 사용금지
- Preservatives: 아이오도프로피닐부틸카바메이트(아이피비씨) — .사용 후 씻어내는 제품에 0.02% .사용 후 씻어내지 않는 제품에 0.01% .다만, 데오드란트에 배합할 경우에는 0.0075% | .입술에 사용되는 제품, 에어로졸(스프레이에 한함) 제품, 바디로션 및 바디크림에는 사용금지 .영유아용 제품류 또는 만 13세 이하 어린이가 사용할 수 있음을 특정하여 표시하는 제품에는 사용금지(목욕용제품, 샤워젤류 및 샴푸류는 제외)
- Preservatives: 알킬(C12-C22)트리메칠암모늄 브로마이드 및 클로라이드(브롬화세트리모늄 포함) — 두발용 제품류를 제외한 화장품에 0.1%
- Preservatives: 클로헥시딘, 그 디글루코네이트, 디아세테이트 및 디하이드로클로라이드 — .점막에 사용하지 않고 씻어내는 제품에 클로헥시딘으로서 0.1%, .기타 제품에 클로헥시딘으로서 0.05%
- Preservatives: 트리클로산 — 사용 후 씻어내는 인체세정용 제품류, 데오도런트(스프레이 제품 제외), 페이스파우더, 피부결점을 감추기 위해 국소적으로 사용하는 파운데이션(예 : 블레미쉬컨실러)에 0.3% | 기타 제품에는 사용금지
- Preservatives: 트리클로카반(트리클로카바닐리드) — 0.2% (다만, 원료 중 3,3',4,4'-테트라클로로아조벤젠 1ppm 미만, 3,3',4,4'-테트라클로로아족시벤젠 1ppm 미만 함유하여야 함)
- Preservatives: 피록톤올아민(1-하이드록시-4-메칠-6(2,4,4-트리메칠펜틸)2-피리돈 및 그 모노에탄올아민염) — 사용 후 씻어내는 제품에 1.0%, 기타 제품에 0.5%
- Preservatives: p-하이드록시벤조익애씨드, 그 염류 및 에스텔류 (다만, 에스텔류 중 페닐은 제외) — .단일성분일 경우 0.4%(산으로서) .혼합사용의 경우 0.8%(산으로서)
- UV filters: 벤조페논-3(옥시벤존) — 2.4% (다만, 얼굴, 손 및 입술에 사용되는 제품에는 5%)
- UV filters: 징크옥사이드 — 25%
- UV filters: 티타늄디옥사이드 — 25%
- Hair dyes: 6-메톡시-N2-메칠-2,3-피리딘디아민 하이드로클로라이드 및 디하이드로클로라이드염 — ·0.68% ·디하이드로클로라이드염으로서 1.0 % | 기타제품에는 사용금지
- Other: 과산화수소 및 과산화수소 생성물질 — .두발용 제품류에 과산화수소로서 3% .손톱경화용 제품에 과산화수소로서 2% | 기타 제품에는 사용금지
- Other: 리튬하이드록사이드 — .헤어스트레이트너 제품에 4.5% .제모제에서 pH조정 목적으로 사용되는 경우 최종 제품의 pH는 12.7이하 | 기타 제품에는 사용금지
- Other: 머스크자일렌 — .향수류 향료원액을 8% 초과하여 함유하는 제품에 1.0%, 향료원액을 8% 이하로 함유하는 제품에 0.4% .기타 제품에 0.03%
- Other: 머스크케톤 — .향수류 향료원액을 8% 초과하여 함유하는 제품 1.4%, 향료원액을 8% 이하로 함유하는 제품 0.56% .기타 제품에 0.042%
- Other: 무기설파이트 및 하이드로젠설파이트류 — 산화염모제에서 유리 SO2로 0.67% | 기타 제품에는 사용금지
- Other: 베헨트리모늄 클로라이드 — (단일성분 또는 세트리모늄 클로라이드, 스테아트리모늄클로라이드와 혼합사용의 합으로서) .사용 후 씻어내는 두발용 제품류 및 두발 염색용 제품류에 5.0% .사용 후 씻어내지 않는 두발용 제품류 및 두발 염색용 제품류에 3.0% | 세트리모늄 클로라이드 또는 스테아트리모늄 클로라이드와 혼합 사용하는 경우 세트리모늄 클로라이드 및 스테아트리모늄 클로라이드의 합은 ‘사용 후 씻어내지 않는 두발용 제품류’에 1.0% 이하, ‘사용 후 씻어내는 두발용 제품류 및 두발 염색용 제품류’에 2.5% 이하여야 함)
- Other: 1,3-비스(하이드록시메칠)이미다졸리딘-2-치온 — 두발용 제품류 및 손발톱용 제품류에 2% (다만, 에어로졸(스프레이에 한함) 제품에는 사용금지) | 기타 제품에는 사용금지
- Other: 살리실릭애씨드 및 그 염류 — .인체세정용 제품류에 살리실릭애씨드로서 2% .사용 후 씻어내는 두발용 제품류에 살리실릭애씨드로서 3% | .영유아용 제품류 또는 만 13세 이하 어린이가 사용할 수 있음을 특정하여 표시하는 제품에는 사용금지(다만, 샴푸는 제외) .기능성화장품의 유효성분으로 사용하는 경우에 한하며 기타 제품에는 사용금지
- Other: 세트리모늄 클로라이드, 스테아트리모늄 클로라이드 — (단일성분 또는 혼합사용의 합으로서) .사용 후 씻어내는 두발용 제품류 및 두발용 염색용 제품류에 2.5% .사용 후 씻어내지 않는 두발용 제품류 및 두발 염색용 제품류에 1.0%
- Other: 시스테인, 아세틸시스테인 및 그 염류 — 퍼머넌트웨이브용 제품에 시스테인으로서 3.0~7.5% (다만, 가온2욕식 퍼머넌트웨이브용 제품의 경우에는 시스테인으로서 1.5~5.5%, 안정제로서 치오글라이콜릭애씨드 1.0%를 배합할 수 있으며, 첨가하는 치오글라이콜릭애씨드의 양을 최대한 1.0%로 했을 때 주성분인 시스테인의 양은 6.5%를 초과할 수 없다)
- Other: 실버나이트레이트 — 속눈썹 및 눈썹 착색용도의 제품에 4% | 기타 제품에는 사용금지
- Other: 아세틸헥사메칠테트라린 — .사용 후 씻어내지 않는 제품 0.1% (다만, 하이드로알콜성 제품에 배합할 경우 1%, 순수향료 제품에 배합할 경우 2.5%, 방향크림에 배합할 경우 0.5%) .사용 후 씻어내는 제품 0.2%
- Other: 에칠라우로일알지네이트 하이드로클로라이드 — 비듬 및 가려움을 덜어주고 씻어내는 제품(샴푸)에 0.8% | 기타 제품에는 사용금지
- Other: 에탄올.붕사.라우릴황산나트륨(4:1:1)혼합물 — 외음부세정제에 12% | 기타 제품에는 사용금지
- Other: 에티드로닉애씨드 및 그 염류(1-하이드록시에칠리덴-디-포스포닉애씨드 및 그 염류) — .두발용 제품류 및 두발염색용 제품류에 산으로서 1.5% .인체 세정용 제품류에 산으로서 0.2% | 기타 제품에는 사용금지
- Other: 징크피리치온 — 비듬 및 가려움을 덜어주고 씻어내는 제품(샴푸, 린스) 및 탈모증상의 완화에 도움을 주는 화장품에 총 징크피리치온으로서 1.0% | 기타 제품에는 사용금지
- Other: 치오글라이콜릭애씨드, 그 염류 및 에스텔류 — .퍼머넌트웨이브용 및 헤어스트레이트너 제품에 치오글라이콜릭애씨드로서 11% (다만, 가온2욕식 헤어스트레이트너 제품의 경우에는 치오글라이콜릭애씨드로서 5%, 치오글라이콜릭애씨드 및 그 염류를 주성분으로 하고 제1제 사용 시 조제하는 발열 2욕식 퍼머넌트웨이브용 제품의 경우 치오글라이콜릭애씨드로서 19%에 해당하는 양) .제모용 제품에 치오글라이콜릭애씨드로서 5% .염모제에 치오글라이콜릭애씨드로서 1% .사용 후 씻어내는 두발용 제품류에 2% | 기타 제품에는 사용금지
- Other: 칼슘하이드록사이드 — .헤어스트레이트너 제품에 7% .제모제에서 pH조정 목적으로 사용되는 경우 최종 제품의 pH는 12.7이하 | 기타 제품에는 사용금지
- Other: 퀴닌 및 그 염류 — .샴푸에 퀴닌염으로서 0.5% .헤어로션에 퀴닌염로서 0.2% | 기타 제품에는 사용금지
- Other: 포타슘하이드록사이드 또는 소듐하이드록사이드 — .손톱표피 용해 목적일 경우 5%, pH 조정 목적으로 사용되고 최종 제품이 제5조제5항에 pH기준이 정하여 있지 아니한 경우에도 최종 제품의 pH는 11이하 .제모제에서 pH조정 목적으로 사용되는 경우 최종 제품의 pH는 12.7이하
- Other: 폴리아크릴아마이드류 — .사용 후 씻어내지 않는 바디화장품에 잔류 아크릴아마이드로서 0.00001% .기타 제품에 잔류 아크릴아마이드로서 0.00005%
