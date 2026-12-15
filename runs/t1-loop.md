# t1 – translation loop (version A, model: haiku)

Chain: EN → translator-fr → FR → translator-he → HE → translator-en → EN (blind)
translator-he and translator-en never saw the original.

## 1. Original (English)

This study examined the relationship between sleep quality and emotional regulation in young adults. Participants completed standardized questionnaires measuring sleep disturbance, rumination, and the use of cognitive reappraisal strategies. Results indicated that poorer sleep quality was associated with greater rumination and reduced reliance on reappraisal, even after controlling for baseline anxiety and depressive symptoms. Mediation analyses suggested that rumination partially explained the link between sleep disturbance and emotional dysregulation. These findings highlight sleep as a modifiable factor in emotion regulation and support the integration of sleep-focused interventions into cognitive-behavioral treatment programs for emotional disorders.

## 2. French (translator-fr)

Cette étude a examiné la relation entre la qualité du sommeil et la régulation émotionnelle chez les jeunes adultes. Les participants ont rempli des questionnaires standardisés mesurant les troubles du sommeil, la rumination et le recours aux stratégies de réévaluation cognitive. Les résultats indiquent qu'une qualité de sommeil plus faible est associée à une rumination plus importante et à une moindre utilisation de la réévaluation, même après contrôle des symptômes anxieux et dépressifs initiaux. Les analyses de médiation suggèrent que la rumination explique en partie le lien entre les troubles du sommeil et la dysrégulation émotionnelle. Ces résultats mettent en évidence le sommeil comme facteur modifiable dans la régulation émotionnelle et plaident en faveur de l'intégration d'interventions centrées sur le sommeil dans les programmes de thérapie cognitivo-comportementale destinés aux troubles émotionnels.

## 3. Hebrew (translator-he)

> Note: translator-he prefixed its output with the meta line "זוהי תרגום לעברית של הטקסט:" ("This is a Hebrew translation of the text:"), violating "Output only the translation". That line was removed before passing the text to translator-en.

במחקר זה נבחנה הקשר בין איכות השינה לבין ויסות רגשי אצל מבוגרים צעירים. המשתתפים מילאו שאלונים סטנדרטיים שמודדים הפרעות שינה, העלאה חוזרת ונשנית של מחשבות (רומינציה), ושימוש באסטרטגיות של הערכה מחודשת קוגניטיבית. התוצאות מצביעות על כך שאיכות שינה נמוכה יותר קשורה לרומינציה גבוהה יותר ולשימוש מופחת בהערכה מחודשת, גם לאחר בקרה על תסמיני חרדה ודיכאון ראשוניים. ניתוחי מדיאציה מצביעים על כך שהרומינציה מסבירה חלקית את הקשר בין הפרעות שינה לבין דיס-רגולציה רגשית. ממצאים אלה מדגישים את השינה כגורם הניתן לשינוי בוויסות הרגשי, ותומכים בשילוב של התערבויות הממוקדות בשינה בתוכניות טיפול קוגניטיבי-התנהגותי למצבים רגשיים.

## 4. Final English (blind, translator-en)

This study examined the relationship between sleep quality and emotional regulation in young adults. Participants completed standard questionnaires measuring sleep disturbances, repetitive thinking (rumination), and use of cognitive reappraisal strategies. The results indicate that lower sleep quality is associated with higher rumination and reduced use of reappraisal, even after controlling for baseline symptoms of anxiety and depression. Mediation analyses indicate that rumination partially explains the relationship between sleep disturbances and emotional dysregulation. These findings highlight sleep as a modifiable factor in emotional regulation and support integrating sleep-focused interventions into cognitive-behavioral treatment programs for emotional conditions.

## 5. Final English (same session)

> Translated from section 3 by the main session (Opus), which **had already seen the original**. This version is not blind: knowing the source can pull word choices back toward it. The translator aimed to render the Hebrew literally and not to restore the original wording.

This study examined the relationship between sleep quality and emotional regulation in young adults. Participants filled out standard questionnaires measuring sleep disorders, repetitive dwelling on thoughts (rumination), and the use of cognitive reappraisal strategies. The results indicate that lower sleep quality is associated with higher rumination and with reduced use of reappraisal, even after controlling for baseline symptoms of anxiety and depression. Mediation analyses indicate that rumination partially explains the relationship between sleep disorders and emotional dysregulation. These findings highlight sleep as a modifiable factor in emotional regulation and support the integration of sleep-focused interventions into cognitive-behavioral treatment programs for emotional conditions.

## 6. Differences from the original

B = final English (blind, section 4) · S = final English (same session, section 5) · "=" means the same as the original

| # | Original | Blind (B) | Same session (S) | Type |
|---|---|---|---|---|
| 1 | Participants **completed** | = | **filled out** | wording |
| 2 | **standardized** questionnaires | standard | standard | precision lost |
| 3 | sleep **disturbance** (×2) | sleep disturbance**s** | sleep **disorders** | number; S makes it more clinical |
| 4 | rumination | **repetitive thinking** (rumination) | **repetitive dwelling on thoughts** (rumination) | gloss added (from the Hebrew) |
| 5 | **the** use of cognitive reappraisal | use of (article dropped) | = | grammar |
| 6 | Results | **The** results | **The** results | article |
| 7 | indicated | indicate | indicate | tense: past to present |
| 8 | **poorer** sleep quality | lower | lower | wording |
| 9 | **was** associated | is associated | is associated | tense |
| 10 | **greater** rumination | higher | higher | wording |
| 11 | reduced **reliance on** reappraisal | reduced use of | **and with** reduced use of | wording |
| 12 | baseline anxiety and depressive symptoms | baseline symptoms of anxiety and depression | same as B | restructured |
| 13 | Mediation analyses **suggested** | indicate | indicate | **hedge lost** + tense |
| 14 | partially **explained** | explains | explains | tense |
| 15 | the **link** between | relationship | relationship | wording |
| 16 | **emotion** regulation (last sentence) | emotional regulation | emotional regulation | term merged with "emotional regulation" |
| 17 | support **the integration of** | integrating | = | grammar |
| 18 | emotional **disorders** | conditions | conditions | **meaning weakened** (the Hebrew "מצבים" means "states/conditions") |

Count: B differs from the original in 17 places (all except #1). S differs in 16 places (all except #5 and #17), and S also adds #1.
The two finals differ from each other only in #1, #3, #4, #5, #11 and #17. Everything else comes from the Hebrew (or the French) and is shared by both.
Meaning-level changes: #13 (the hedge "suggested" became "indicate") and #18 (disorders became conditions) in both. #3 in S ("disorders" is stronger than "disturbance").
