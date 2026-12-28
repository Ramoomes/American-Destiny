import fs from 'node:fs/promises'
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool'
const data=JSON.parse(await fs.readFile('./ideas-input.json','utf8'))
const wb=Workbook.create()
const pick=wb.worksheets.add('Выбор'), cat=wb.worksheets.add('Каталог')
const key=i=>String.fromCharCode(i+66)
function layout(sh,widths,n,title,sub,cols) {
  const end=key(widths.length-1)
  sh.showGridLines=false
  sh.getRange('A1:A'+n).format.columnWidth=2.4
  widths.forEach((w,i)=>sh.getRange(key(i)+'1:'+key(i)+n).format.columnWidth=w)
  const area=sh.getRange('B2:'+end+n)
  area.format.font={name:'Calibri',size:10,color:'#183653'}
  area.format.wrapText=true
  area.format.verticalAlignment='center'
  const head=sh.getRange('B2:G2')
  head.merge();head.values=[[title]];head.format.fill='#153453';head.format.font={size:15,bold:true,color:'#FFFFFF'}
  head.format.rowHeight=31
  const info=sh.getRange('B3:G3')
  info.merge();info.values=[[sub]];info.format.fill='#DDEEEA';info.format.rowHeight=36
  const h=sh.getRange('B5:'+end+'5')
  h.values=[cols];h.format.fill='#176460';h.format.font={size:10,bold:true,color:'#FFFFFF'};h.format.rowHeight=32
  for(let i=6;i<=n;i+=2)sh.getRange('B'+i+':'+end+i).format.fill='#EDF3F8'
  sh.freezePanes.freezeRows(5)
}
layout(cat,[12,27,25,29,17,44,41,41,20,36,41,38,11,11,11,11,13,48],40,'Исторические идеи США   /   G12','35 независимых вариантов. Диапазоны предварительные. В аналогах @0 — традиции, @8 — амбиция. Оценки N–Q даны в единицах скрипта по доступной выборке, без гарантии максимума версии. ',data[0])
cat.getRange('B6:S40').values=data.slice(1)
cat.getRange('B6:S40').format.rowHeight=95
cat.getRange('S6:S40').format.font={color:'#145B97',size:10}
layout(pick,[19,14,31,32,19,23],15,'American Destiny   /   конструктор идей','Откройте «Каталог». Выберите ID в голубых ячейках. Можно оставить любые места пустыми. Совпадения ID и повтор одного эффекта отмечены отдельно. Выбор не меняет сборку.', ['Место','ID','Название','Ключ EU4','Диапазон','Проверка'])
pick.getRange('B6:B15').values=['Традиция I','Традиция II',...Array.from({length:7},(_,i)=>'Идея '+(i+1)),'Амбиция'].map(x=>[x])
pick.getRange('B6:G15').format.rowHeight=36
pick.getRange('C6:C15').format.fill='#D7EAFB'
pick.getRange('C6:C15').format.font={color:'#1056B4',bold:true,size:10}
pick.getRange('C6:C15').dataValidation={rule:{type:'list',values:data.slice(1).map(x=>x[0])}}
for(let i=6;i<=15;i++){
 pick.getRange('D'+i+':F'+i).formulas=[[2,4,5].map(n=>'=IF(C'+i+'="","",IFERROR(VLOOKUP(C'+i+',\'Каталог\'!$B$6:$F$40,'+n+',FALSE),""))')]
 pick.getRange('G'+i).formulas=[['=IF(C'+i+'="","",IF(D'+i+'="","Нет ID",IF(COUNTIF($C$6:$C$15,C'+i+')>1,"Повтор ID",IF(COUNTIF($E$6:$E$15,E'+i+')>1,"Повтор эффекта","OK"))))']]
}
for(const [i,s] of ['Совместимость с законами, реформами и платными программами проверяется после выбора.','Колонки N–Q каталога показывают минимум, среднее, 75-й процентиль и максимум силы наблюдений. Знак сохранён.','Источники исторических сведений указаны в колонке S. Аналоги и версия приведены в docs/g11/countries.csv и docs/g11/REPORT.md.'].entries()){
 const t=pick.getRange('B'+(17+i)+':G'+(17+i));t.merge();t.values=[[s]];t.format.rowHeight=29;t.format.font={size:10,color:'#294860'};t.format.wrapText=true
}
wb.recalculate()
for(const [sheetName,range] of [['Выбор','A1:G19'],['Каталог','A1:G8']]){
 const img=await wb.render({sheetName,range,scale:.75,format:'png'})
 await fs.writeFile('./'+sheetName+'.png',new Uint8Array(await img.arrayBuffer()))
}
const out=await SpreadsheetFile.exportXlsx(wb)
await out.save('docs/g12/ideas.xlsx')
