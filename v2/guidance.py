"""Native tooltip text for flags that would otherwise expose script names."""
import re
gates={
'v12_college_funded':('Endow the colonial college through Decisions.','Выделите средства на колониальный колледж в решениях.'),
'v12_conscience_act':('Pass the colonial act on freedom of conscience.','Примите колониальный закон о свободе совести.'),
'g2_federal_act_done':('Confirm federal institutions in Decisions after ratifying the Constitution.','После ратификации Конституции утвердите федеральные институты в решениях.'),
'v04_union_resolved':('Convene the Union. If delegates walk out, endure two years of pressure and fund a settlement.','Созовите съезд Союза. При срыве переговоров выдержите два года напряжённости и оплатите урегулирование.'),
'v04_emancipation_act':('Enact emancipation. If you agreed a truce, wait for its five-year term to end.','Примите акт об освобождении. При перемирии дождитесь окончания его пятилетнего срока.'),
'v04_reconstruction_completed':('Fund reconstruction after the transition. Choose a recovery policy two years later.','После переходного периода оплатите реконструкцию. Спустя два года определите курс восстановления.'),
'v04_rights_act':('Pass the civil rights act after the reconstruction hearings.','Примите закон о гражданских правах после слушаний о реконструкции.'),
'v09_frontier_invested':('Complete the frontier investment in district 948.','Завершите вложение в пограничный округ 948.'),
'v09_support_done':('An ally has accepted the 250-ducat appropriation. Withdraw unanswered offers after a year.','Союзник принял помощь в 250 дукатов. Предложение без ответа можно отозвать через год.'),
'v12_federalist_program':('Back Hamilton in Decisions.','Поддержите Гамильтона в решениях.'),
'v12_republican_program':('Back Jefferson in Decisions.','Поддержите Джефферсона в решениях.'),
'v12_excise_settlement':('Fund the excise settlement through Decisions.','Оплатите урегулирование акцизного спора в решениях.')}
unlocks={
2:('Enables college funding and the act of conscience.','Открывает финансирование колледжа и закон о свободе совести.'),
13:('In peacetime a republic can confirm the federal executive.','В мирное время республика может утвердить федеральную исполнительную власть.'),
14:('Opens the circuit courts appropriation.','Открывает финансирование выездных судов.'),
17:('The capital may now petition for federal archives.','Столица может подать петицию об учреждении федерального архива.'),
18:('Opens state registration, party programmes and federal legislation.','Открывает регистрацию штатов, партийные программы и федеральные законы.'),
20:('An allied France may receive a two-year Treasury loan.','Союзной Франции можно предложить двухлетний заём казначейства.'),
26:('Charter a company for one year. Additional licences require capital.','Выдайте компании годовую хартию. Дополнительные лицензии требуют вложений.'),
29:('Opens route surveys once the expedition returns.','После возвращения экспедиции можно провести съёмку маршрута.'),
32:('Opens immigrant workshops near Philadelphia.','Открывает мастерские переселенцев близ Филадельфии.'),
33:('Opens port relief, artisan societies and a bilingual press in three separate communities.','Открывает помощь в порту, общества ремесленников и двуязычную печать в трёх разных общинах.'),
45:('Enables a courthouse investment as an alternative to a frontier alliance.','Вместо союза на границе можно вложить средства в окружной суд.'),
50:('You can offer relief to a randomly selected ally. All aid offers share one budget.','Можно предложить помощь случайному союзнику. Все предложения используют общий бюджет.'),
53:('Permits a third charter once the second licence is funded.','После оплаты второй лицензии можно открыть третью.'),
58:('The Union convention can now consider secession and slavery.','Съезд Союза может рассмотреть вопросы раскола и рабства.')}
def apply(files,label,names,safe):
    path='missions/ad_v2.txt'
    text=files[path]
    for k,pair in gates.items():
        token='has_country_flag = ad_'+k
        assert token in text,k
        key='ad_v2_gate_'+k
        label(key,*pair)
        text=text.replace(token,'custom_trigger_tooltip = { tooltip = '+key+' '+token+' }')
    for i,(a,b) in unlocks.items():
        if i==29 and not safe:
            a+=' Four district purchases become available.'
            b+=' Доступны четыре предложения покупки территорий.'
        key='ad_v2_open_'+names[i][3:]
        label(key,a,b)
        marker='set_country_flag = '+names[i]+'_rewarded'
        assert text.count(marker)==1
        text=text.replace(marker,marker+'\n                custom_tooltip = '+key)
    for n,criteria,en,ru in [(3,'three of the first thirteen','three of the first thirteen','трёх из первых тринадцати'),(20,'twenty','twenty','двадцати')]:
        token=f'ad_v09_registered_{n} = yes'
        key=f'ad_v2_members_{n}'
        label(key,'Register and retain all listed cores in '+en+' states.','Зарегистрируйте штаты и сохраняйте все опорные провинции в составе '+ru+' штатов.')
        text=text.replace(token,'custom_trigger_tooltip = { tooltip = '+key+' '+token+' }')
    files[path]=text
    # A German workshop does not require a pre-existing Irish-majority Manhattan.
    p='decisions/ad_lab.txt'
    files[p]=files[p].replace('has_country_flag = ad_v04_migration_centre_created has_country_flag = ad_migration_centres_rewarded','has_country_flag = ad_migration_centres_rewarded')
