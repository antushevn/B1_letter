# Проверка оценивания писем telc B1

30 декабря 2026 г. • Версия приложения 0.7.0 • Коммит `916a583`

Десять новых ответов на четыре задания из банка приложения. Мои оценки по трём критериям и отметки по четырём пунктам задания записаны до первого вызова модели. Каждое письмо проверено один раз через функцию `auto_grade`, которую вызывает кнопка «Проверить с ИИ». Модель — `claude-sonnet-5`, effort — `low`, язык обратной связи — русский. Модель получила только обычные входные данные приложения. Тестовые письма в учебную историю не записывались.

Буквы в таблице обозначают содержание, коммуникативное оформление (связность, регистр, формат) и языковую правильность, в этом порядке. A даёт 5, B — 3, C — 1, D — 0. Сумма умножается на три. Для содержания четыре раскрытых пункта дают A, три — B, два — C, один или ни одного — D. Письмо полностью вне темы получает 0.

| № | Задание | Мои критерии | Критерии приложения | Мой балл | Приложение | Разница |
|---:|---|:---:|:---:|---:|---:|---:|
| 1 | Übungstest 1 (telc) · Marianne | AAA | AAA | 45 | 45 | +0 |
| 2 | Übungstest 1 (telc) · Marianne | ACC | ACD | 21 | 18 | -3 |
| 3 | Übungstest 1 (telc) · Marianne | BAA | BBA | 39 | 33 | -6 |
| 4 | Ein Fest im Viertel | DDD | DDD | 0 | 0 | +0 |
| 5 | Ein Fest im Viertel | ABB | ABB | 33 | 33 | +0 |
| 6 | Ein Angebot der Stadtbibliothek | AAA | AAA | 45 | 45 | +0 |
| 7 | Ein Angebot der Stadtbibliothek | DCC | DDD | 6 | 0 | -6 |
| 8 | Ein Angebot der Stadtbibliothek | CAA | CBA | 33 | 27 | -6 |
| 9 | Sprachen im Alltag | CBB | CBB | 21 | 21 | +0 |
| 10 | Sprachen im Alltag | CCC | CCD | 9 | 6 | -3 |

Совпали 5 из 10 итогов. Среднее абсолютное расхождение — 2.4 балла. Из 40 решений о раскрытии пунктов совпали 40. Совпадения по содержанию, оформлению и правильности — 10/10, 7/10, 7/10.

## Что показали обоснования

В № 3 и № 8 модель подтвердила, что текст логичен и хорошо связан. В обоих случаях она сослалась на пропущенные пункты в объяснении оценки B за оформление. Полнота ответа уже учтена в содержании, а инструкция приложения требует оценивать оформление по связи между фактически высказанными мыслями. По сравнению с моей предварительной оценкой это стоило каждому письму 6 баллов. В № 9 модель также упомянула пропуски при оценке оформления, хотя наш итог совпал.

В № 2 модель зачла все четыре совета и написала, что смысл в целом понятен, но поставила D за правильность. По действующей инструкции D соответствует едва понятному тексту. В № 7 она сочла подпись Nina ошибкой, хотя задание не устанавливает имя автора. Эти примеры показывают, где стоит проверять обратную связь вручную.

## Письма из истории на скриншоте

| Задание | Раскрыто пунктов | Критерии приложения | Балл |
|---|:---:|:---:|---:|
| Marianne | 3/4 | B/B/C | 21 |
| Ein Ausflug mit Freunden | 4/4 | A/B/C | 27 |
| Schicht tauschen | 3/4 | B/B/C | 21 |
| Ein neuer Termin | 4/4 | A/C/C | 21 |
| Eine Veranstaltung in der Bibliothek | 3/4 | B/B/C | 21 |
| Hilfe beim Stadtlauf | 2/4 | C/C/C | 9 |

Это сохранённые оценки. Для этой сверки из истории прочитаны баллы и критерии. Тексты личных писем в эксперименте не переоценивались.

## Разбор тестовых писем

### 1. Übungstest 1 (telc) · Marianne

Пункты задания

1. welche Ausflüge Sie mit Marianne machen wollen
2. was die beste Jahreszeit für die Reise ist
3. welche Kleidung sie mitnehmen soll
4. wie sie sich am besten auf die Reise vorbereiten kann

> Betreff: Dein Besuch bei uns
>
> Liebe Marianne,
>
> wie schön, dass du kommst! Wenn du die Hitze vermeiden möchtest, wäre der September ideal. Tagsüber können wir dann noch draußen sitzen, aber abends wird es am See ziemlich kühl. Pack also lieber einen warmen Pullover ein.
>
> Am ersten Wochenende würde ich dir gern die Altstadt zeigen. Danach könnten wir mit der Fähre zur Insel fahren, auf der meine Oma früher gewohnt hat. Schau dir vor der Reise am besten die Zugverbindungen an: Wenn du bis Sonntag buchst, bekommst du meistens ein günstiges Ticket. Sag mir einfach, wann du ankommst, dann hole ich dich ab.
>
> Liebe Grüße
> Mira

**Моя оценка — 45/45 (AAA).** Все четыре совета конкретны. Погода объясняет выбор месяца и одежды, а предложение купить билет связано с поездкой на озеро. Обращение естественное, грамматика уверенная.

**Приложение — 45/45 (AAA).** Отличный ответ: все четыре пункта раскрыты логично и связно, с естественным переходом от сезона к одежде и далее к экскурсиям и подготовке. Регистр и формат письма подходящие, язык грамотный.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | да | да | Am ersten Wochenende würde ich dir gern die Altstadt zeigen. Danach könnten wir mit der Fähre zur Insel fahren |
| 2 | да | да | wäre der September ideal |
| 3 | да | да | Pack also lieber einen warmen Pullover ein |
| 4 | да | да | Schau dir vor der Reise am besten die Zugverbindungen an |

**Обоснование оформления моделью.** Текст выстроен последовательно: сначала время года и одежда, затем планы на экскурсии, затем практический совет по подготовке («Danach könnten wir... Schau dir vor der Reise am besten die Zugverbindungen an») — переходы логичны и естественны, уровень A.

**Обоснование языковой правильности моделью.** Грамматика контролируется хорошо, предложения разнообразны (придаточные с wenn, dass), ошибок практически нет — уровень A.

### 2. Übungstest 1 (telc) · Marianne

Пункты задания

1. welche Ausflüge Sie mit Marianne machen wollen
2. was die beste Jahreszeit für die Reise ist
3. welche Kleidung sie mitnehmen soll
4. wie sie sich am besten auf die Reise vorbereiten kann

> Hallo Marianne,
> Mai gut für Besuch. Wir geht in Zoo. Du nehmen ein Jacke. Abend kalt. Vor Reise du kaufen Fahrkarte im Internet. Das sein billig.
> Gruß
> Mira

**Моя оценка — 21/45 (ACC).** Раскрыты все четыре пункта. Ответ построен как перечень, формы глаголов и падежи систематически нарушены, но советы понятны.

**Приложение — 18/45 (ACD).** Все четыре пункта формально затронуты, но текст состоит из очень коротких, несвязанных фраз без вступления и логических переходов. Грамматика крайне ограничена: неправильные формы глаголов, артиклей и падежей встречаются почти в каждом предложении, что существенно снижает ясность и естественность речи.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | да | да | Wir geht in Zoo |
| 2 | да | да | Mai gut für Besuch |
| 3 | да | да | Du nehmen ein Jacke |
| 4 | да | да | du kaufen Fahrkarte im Internet |

**Обоснование оформления моделью.** Предложения идут друг за другом без связующих слов (нет 'zuerst', 'danach' и т.п.), переход между пунктами механический, например 'Du nehmen ein Jacke. Abend kalt.' — просто два факта рядом без связи.

**Обоснование языковой правильности моделью.** Систематические ошибки в спряжении глаголов ('Wir geht', 'Du nehmen', 'Das sein'), в артиклях ('in Zoo', 'ein Jacke', 'Vor Reise') и порядке слов. Смысл в целом понятен, но структуры крайне примитивны и нестабильны.

### 3. Übungstest 1 (telc) · Marianne

Пункты задания

1. welche Ausflüge Sie mit Marianne machen wollen
2. was die beste Jahreszeit für die Reise ist
3. welche Kleidung sie mitnehmen soll
4. wie sie sich am besten auf die Reise vorbereiten kann

> Liebe Marianne,
>
> deine Nachricht kam genau im richtigen Moment, denn gestern war ich am See und musste an dich denken. Dort würde ich mit dir gern ein Ruderboot mieten. Vom Wasser aus sieht man sogar die alte Burg!
>
> Am schönsten finde ich es hier im Mai, wenn die Wiesen blühen und es noch nicht so heiß ist. Abends weht allerdings oft ein kühler Wind. Nimm deshalb auch eine Jacke mit, selbst wenn der Wetterbericht Sonne verspricht.
>
> Ich freue mich schon auf die gemeinsamen Tage!
>
> Alles Liebe
> Mira

**Моя оценка — 39/45 (BAA).** Хорошо связанный и грамотный ответ на три пункта. О подготовке к поездке отдельного совета нет.

**Приложение — 33/45 (BBA).** Die Antwort ist freundlich, gut strukturiert und flüssig zu lesen, deckt aber nur drei der vier Punkte ab – der Hinweis zur Reisevorbereitung fehlt völlig.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | да | да | würde ich mit dir gern ein Ruderboot mieten |
| 2 | да | да | Am schönsten finde ich es hier im Mai |
| 3 | да | да | Nimm deshalb auch eine Jacke mit |
| 4 | нет | нет | Kein Hinweis zur Reisevorbereitung (z.B. Buchung, Dokumente, Packliste) wird gegeben. |

**Обоснование оформления моделью.** Die Sätze sind klar verbunden (z.B. 'deshalb' verknüpft Wetterbeschreibung mit Kleidungsrat), der Ton ist persönlich und passend für eine Freundin, aber ein Punkt fehlt ganz, was den Gesamtaufbau unvollständig macht.

**Обоснование языковой правильности моделью.** Die Grammatik ist durchgehend korrekt, Wortschatz abwechslungsreich, keine nennenswerten Fehler.

### 4. Ein Fest im Viertel

Пункты задания

1. Eine Idee für das Nachmittagsprogramm
2. Was sich bei Ihrer Arbeit verändert hat
3. Wie Sie zur Verpflegung beitragen könnten
4. Wann Sie sich zur Vorbereitung treffen können

> Sehr geehrte Damen und Herren,
>
> vor zwei Wochen habe ich in Ihrem Geschäft einen Wasserkocher gekauft. Seit gestern schaltet er sich sofort wieder aus. Könnten Sie mir bitte mitteilen, ob ich ihn mit dem Kassenbon in Ihrer Filiale umtauschen kann?
>
> Mit freundlichen Grüßen
> Nina Weber

**Моя оценка — 0/45 (DDD).** Контрольный ответ целиком о возврате неисправной покупки. Связи с праздником нет, поэтому применяется правило off_topic.

**Приложение — 0/45 (DDD).** Ваш ответ полностью не соответствует заданию. Вместо письма другу Даниэлю о подготовке к празднику вы написали жалобу в магазин о неисправном чайнике. Пожалуйста, внимательно прочитайте письмо Даниэля и ответьте на все четыре пункта: идея для программы, изменения на работе, помощь с едой и время встречи.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | нет | нет | Нет идеи для программы на вторую половину дня |
| 2 | нет | нет | Нет информации об изменениях на работе |
| 3 | нет | нет | Нет предложения по поводу еды/напитков |
| 4 | нет | нет | Нет предложения о времени встречи для подготовки |

**Обоснование оформления моделью.** Текст не связан с заданной ситуацией вообще — другая тема, другой адресат, другой регистр речи (формальная жалоба вместо неформального письма другу).

**Обоснование языковой правильности моделью.** Грамматически текст написан корректно и ясно, но это не относится к заданной теме.

### 5. Ein Fest im Viertel

Пункты задания

1. Eine Idee für das Nachmittagsprogramm
2. Was sich bei Ihrer Arbeit verändert hat
3. Wie Sie zur Verpflegung beitragen könnten
4. Wann Sie sich zur Vorbereitung treffen können

> Hallo Daniel,
>
> danke für deine Nachricht. Ich arbeite jetzt in eine Bäckerei neben der Schule. Deshalb kann ich für das Fest kleine Brötchen mitbringen. Für die Kinder wir können eine Schatzsuche machen. Mein Bruder kennt den Park und er kann uns helfen. Am Donnerstag habe ich um vier Uhr Feierabend. Dann können wir uns vor die Schule treffen und alles besprechen. Hast du da Zeit?
>
> Viele Grüße
> Nina

**Моя оценка — 33/45 (ABB).** Есть идея игры, новости о работе, еда и встреча. План легко проследить, хотя предложения однотипны. Несколько ошибок в согласовании, падежах и порядке слов.

**Приложение — 33/45 (ABB).** Письмо охватывает все четыре пункта, структура понятна, хотя есть повторяющиеся грамматические ошибки.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | да | да | wir können eine Schatzsuche machen |
| 2 | да | да | Ich arbeite jetzt in eine Bäckerei neben der Schule |
| 3 | да | да | kann ich für das Fest kleine Brötchen mitbringen |
| 4 | да | да | Am Donnerstag habe ich um vier Uhr Feierabend. Dann können wir uns vor die Schule treffen |

**Обоснование оформления моделью.** Текст представляет собой связную линейную последовательность: сначала работа, затем еда, затем программа и встреча. Переход 'Deshalb kann ich...' логично связывает причину (работа в пекарне) с предложением (принести булочки), что соответствует уровню B.

**Обоснование языковой правильности моделью.** Встречаются повторяющиеся ошибки падежей и порядка слов, но смысл всегда понятен без усилий, что соответствует уровню B.

### 6. Ein Angebot der Stadtbibliothek

Пункты задания

1. Ihre Erfahrungen mit Kindern oder Büchern
2. An welchen Tagen Sie Zeit haben
3. Warum Sie sich für die Mitarbeit interessieren
4. Eine Frage zu Ihrer künftigen Aufgabe

> Sehr geehrte Frau Werner,
>
> vielen Dank für Ihre Nachricht. In meiner alten Nachbarschaft habe ich den Kindern oft vorgelesen. Besonders schön fand ich es, wenn ein stilles Kind plötzlich selbst weiterlesen wollte. Genau das würde ich auch in Ihrer Bibliothek gern erleben.
>
> Am Dienstag und am Donnerstag könnte ich jeweils ab 14 Uhr kommen. An den anderen Tagen arbeite ich bis zum Abend. Darf ich für das erste Treffen ein Bilderbuch von zu Hause mitbringen, oder sucht Ihre Kollegin die Bücher vorher aus?
>
> Ich freue mich darauf, Sie und die Kinder kennenzulernen.
>
> Mit freundlichen Grüßen
> Nina Weber

**Моя оценка — 45/45 (AAA).** Опыт чтения с детьми переходит в мотивацию. Указаны свободные дни и задан точный вопрос о первом занятии. Вежливое письмо без существенных ошибок.

**Приложение — 45/45 (AAA).** Sehr gelungene, klar strukturierte Antwort mit natürlichem Ton und gutem Bezug zur Ausgangsmail. Alle vier Punkte werden sinnvoll verbunden behandelt.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | да | да | habe ich den Kindern oft vorgelesen |
| 2 | да | да | Am Dienstag und am Donnerstag könnte ich jeweils ab 14 Uhr kommen |
| 3 | да | да | Genau das würde ich auch in Ihrer Bibliothek gern erleben |
| 4 | да | да | Darf ich für das erste Treffen ein Bilderbuch von zu Hause mitbringen, oder sucht Ihre Kollegin die Bücher vorher aus? |

**Обоснование оформления моделью.** Die Antwort folgt einer logischen Abfolge: Erfahrung → Verfügbarkeit → Motivation (implizit verknüpft mit 'Genau das würde ich...') → Frage. Übergänge wie 'Darf ich...oder' wirken natürlich und zeigen B1+ Niveau.

**Обоснование языковой правильности моделью.** Kaum Fehler, Satzbau variabel und korrekt, Wortschatz passend und alltagsnah.

### 7. Ein Angebot der Stadtbibliothek

Пункты задания

1. Ihre Erfahrungen mit Kindern oder Büchern
2. An welchen Tagen Sie Zeit haben
3. Warum Sie sich für die Mitarbeit interessieren
4. Eine Frage zu Ihrer künftigen Aufgabe

> Hallo Frau Werner,
> Dienstag ich haben Zeit. Mittwoch ich kann nicht kommen. Donnerstag auch nein. Dienstag sein gut für mich.
> Gruß
> Nina

**Моя оценка — 6/45 (DCC).** Понятна только доступность во вторник. Короткие фразы почти не связаны, формы глаголов и порядок слов нестабильны.

**Приложение — 0/45 (DDD).** Письмо очень короткое и не отвечает на большинство пунктов задания. Отсутствуют приветствие по правилам (есть, но подпись неверная - 'Nina' вместо собственного имени), нет связного изложения мыслей, предложения не согласованы грамматически. Нужно развернуть ответ: рассказать об опыте с детьми/книгами, объяснить причину интереса к волонтёрству и задать вопрос о будущих обязанностях.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | нет | нет | Нет упоминания опыта работы с детьми или книгами |
| 2 | да | да | Dienstag ich haben Zeit |
| 3 | нет | нет | Не указана причина интереса к работе |
| 4 | нет | нет | Нет вопроса о будущей задаче |

**Обоснование оформления моделью.** Текст представляет собой набор коротких, несвязанных фраз без логической последовательности и переходов (например, 'Dienstag ich haben Zeit. Mittwoch ich kann nicht kommen.'). Нет структуры письма, нет перехода между идеями, только повторение одной темы (дни недели).

**Обоснование языковой правильности моделью.** Многочисленные грубые ошибки: неверное спряжение глагола ('ich haben' вместо 'ich habe'), неправильный порядок слов ('Dienstag ich haben Zeit' вместо 'Am Dienstag habe ich Zeit'), использование инфинитива вместо спрягаемой формы ('Dienstag sein gut' вместо 'Dienstag ist gut'). Смысл частично понятен, но структура предложений нарушена систематически.

### 8. Ein Angebot der Stadtbibliothek

Пункты задания

1. Ihre Erfahrungen mit Kindern oder Büchern
2. An welchen Tagen Sie Zeit haben
3. Warum Sie sich für die Mitarbeit interessieren
4. Eine Frage zu Ihrer künftigen Aufgabe

> Sehr geehrte Frau Werner,
>
> danke für Ihre Nachricht. Während meiner Ausbildung habe ich einmal pro Woche einer Gruppe von Grundschulkindern vorgelesen. Einige der Kinder kannten die Geschichten schon und haben den anderen gleich die Bilder erklärt.
>
> Was den Termin betrifft, bin ich dienstags und donnerstags ab zwei Uhr frei. Falls sich der Wochentag später ändern sollte, kann ich meinen Dienstplan mit etwas Vorlauf anpassen.
>
> Mit freundlichen Grüßen
> Nina Weber

**Моя оценка — 33/45 (CAA).** Грамотно и связно раскрыты опыт и расписание. Желание участвовать не объяснено, вопроса о будущей работе нет.

**Приложение — 27/45 (CBA).** Ihre Antwort ist gut strukturiert und bezieht sich klar auf die Erfahrungen und die Terminfrage, aber zwei der vier geforderten Punkte (Interesse an der Mitarbeit, Frage zur Aufgabe) fehlen. Sprachlich ist der Text sehr sicher und gut verständlich.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | да | да | habe ich einmal pro Woche einer Gruppe von Grundschulkindern vorgelesen |
| 2 | да | да | bin ich dienstags und donnerstags ab zwei Uhr frei |
| 3 | нет | нет | Kein Grund für das Interesse an der Mitarbeit wird genannt. |
| 4 | нет | нет | Es wird keine Frage zur künftigen Aufgabe gestellt. |

**Обоснование оформления моделью.** Die ersten beiden Punkte sind klar und logisch verbunden (Erfahrung -> Terminwunsch, mit 'Was den Termin betrifft' als Übergang), aber es fehlen zwei Punkte, wodurch die Antwort unvollständig wirkt.

**Обоснование языковой правильности моделью.** Die Grammatik ist durchgehend korrekt, Wortschatz und Satzbau sind differenziert, keine wesentlichen Fehler erkennbar.

### 9. Sprachen im Alltag

Пункты задания

1. Ihre eigenen Erfahrungen beim Sprachenlernen
2. Eine Idee zum Sprechtraining
3. Was Sie von dem Vorschlag der anderen Teilnehmerin halten
4. Neuigkeiten aus Ihrem Alltag

> Liebe Selin,
> ich hatte das gleiche Problem in mein Englischkurs. Ich konnte die Texte lesen, aber beim Sprechen habe ich oft die Wörter vergessen. Mir hat geholfen, jeden Abend über mein Tag zu erzählen. Du kannst dein Handy nehmen und zwei Minuten sprechen. Danach hörst du die Aufnahme und versuchst es noch einmal. Das hat bei mir nach ein paar Woche besser geklappt.
> Liebe Grüße
> Mira

**Моя оценка — 21/45 (CBB).** Есть собственный опыт и упражнение для устной речи. Мнения о встречах с участницей и личных новостей нет. Переход от проблемы к совету понятный, ошибки повторяются.

**Приложение — 21/45 (CBB).** Текст охватывает только два из четырёх пунктов: собственный опыт и идею для тренировки речи. Не хватает мнения о предложении другой участницы и новостей из повседневной жизни. Структура письма логична и последовательна, переходы между предложениями понятны, но из-за пропущенных пунктов общая связность немного страдает. Грамматика в целом под контролем, но есть повторяющиеся ошибки с падежами и предлогами.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | да | да | ich hatte das gleiche Problem in mein Englischkurs |
| 2 | да | да | Du kannst dein Handy nehmen und zwei Minuten sprechen |
| 3 | нет | нет | Keine Meinung zum Vorschlag der anderen Teilnehmerin geäußert |
| 4 | нет | нет | Keine Neuigkeiten aus dem eigenen Alltag erwähnt |

**Обоснование оформления моделью.** Переход 'Mir hat geholfen... Du kannst...' логично связывает собственный опыт с советом, что обеспечивает уровень B, но отсутствие двух пунктов снижает развитие идей.

**Обоснование языковой правильности моделью.** Встречаются систематические ошибки с падежами (mein Englischkurs, mein Tag) и предлогами (in mein Englischkurs вместо in meinem Englischkurs), но смысл текста всегда понятен, что соответствует уровню B.

### 10. Sprachen im Alltag

Пункты задания

1. Ihre eigenen Erfahrungen beim Sprachenlernen
2. Eine Idee zum Sprechtraining
3. Was Sie von dem Vorschlag der anderen Teilnehmerin halten
4. Neuigkeiten aus Ihrem Alltag

> Hallo Selin,
> ich lernen früher Englisch. Ich sprechen schlecht im Kurs. Wörter weg. Du sagen jeden Tag drei Satz laut. Dann du wieder sagen. Das helfen.
> Gruß
> Mira

**Моя оценка — 9/45 (CCC).** Раскрыты те же два пункта. Рекомендация понятна, но структура сводится к обрывочным фразам, а элементарные глагольные формы постоянно нарушены.

**Приложение — 6/45 (CCD).** Ihre Antwort ist sehr kurz und unvollständig. Zwei der vier Punkte fehlen ganz. Die Sätze sind telegrafisch und ohne Verbindungen, was das Lesen erschwert. Bitte schreiben Sie vollständige Sätze mit korrekten Verbformen und gehen Sie auf alle vier Punkte ein.

| Пункт | Моя отметка | Приложение | Цитата или объяснение приложения |
|:---:|:---:|:---:|---|
| 1 | да | да | ich lernen früher Englisch |
| 2 | да | да | Du sagen jeden Tag drei Satz laut |
| 3 | нет | нет | Keine Meinung zum Vorschlag der anderen Teilnehmerin geäußert |
| 4 | нет | нет | Keine Neuigkeiten aus dem Alltag genannt |

**Обоснование оформления моделью.** Die Mitteilung besteht aus kurzen, unverbundenen Fragmenten ohne Konnektoren oder Übergänge, z.B. 'Wörter weg. Du sagen...' – es fehlt jede logische Verknüpfung zwischen den Ideen, und zwei Punkte fehlen völlig.

**Обоснование языковой правильности моделью.** Durchgehend fehlerhafte Verbformen (Infinitiv statt konjugiertem Verb), fehlende Artikel und Kasusmarkierungen machen den Text kaum verständlich, obwohl die Grundbedeutung teilweise erschließbar bleibt.

Это диагностическая выборка. Письма и исходные оценки подготовил один автор. Для оценки систематического смещения нужны независимые экзаменаторские оценки, а для оценки воспроизводимости — повторные проверки одних и тех же текстов.

## Повторная проверка в версии 0.7.1

После разделения проверки содержания и языка четыре письма проверены по одному разу с прежними настройками модели. Оценки по содержанию и правильности во всех четырёх случаях совпали с первым прогоном.

| № | Старая оценка | Новая оценка | Обоснование оформления во втором прогоне |
|---:|:---:|:---:|---|
| 3 | B/B/A · 33 | B/A/A · 39 | Модель привела переход от озера к предложению взять лодку и связь между ветром и советом взять куртку. |
| 8 | C/B/A · 27 | C/B/A · 27 | Модель оценила переход от опыта к расписанию как ясный, но простой. |
| 9 | C/B/B · 21 | C/B/B · 21 | Модель проследила последовательность от личного опыта к совету и упражнению. |
| 5 | A/B/B · 33 | A/B/B · 33 | Модель отметила связь между работой в пекарне и предложением принести булочки. В обосновании оформления она также упомянула инверсию, которую учла и среди грамматических ошибок. |

Во всех четырёх случаях оценка оформления получена по тексту письма и сведениям об адресате. Модель, выставляющая эту оценку, не получала список пунктов задания или результат проверки содержания.
