import fs from 'node:fs/promises';
import { FileBlob, SpreadsheetFile } from '@oai/artifact-tool';
const [input,data,output,preview]=process.argv.slice(2);
const rows=JSON.parse(await fs.readFile(data,'utf8'));
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(input));
const sheet=name=>wb.worksheets.getItem(name);
const core=sheet('Ядро'),log=sheet('Журнал'),summary=sheet('Обзор');
const render=async(file,range)=>fs.writeFile(file,new Uint8Array(await (await wb.render({sheetName:'Ядро',range,scale:0.8,format:'png'})).arrayBuffer()));
await render(preview+'.before.png','A20:G21');
for (const name of ['Ядро','Дополнения']) {
 const tab=sheet(name);
 const items=rows.tasks.filter(r=>r[1]===name).map(r=>[r[0],...r.slice(2)]);
 for(const [i,r] of items.entries()) {
  const n=i+5;
  if(name==='Ядро' && n>21){
   tab.getRange('A'+n+':G'+n).copyFrom(core.getRange('A21:G21'),'all');
   tab.getRange('A'+n+':G'+n).format.rowHeight=114;
   tab.getRange('D'+n).dataValidation={rule:{type:'list',values:['Не начато','В работе','На проверке','Выполнено','Блокировано','Исключено']}};
   for(const [status,color] of [['Выполнено','#DCFCE7'],['На проверке','#FEF3C7'],['В работе','#DBEAFE']])
    tab.getRange('D'+n+':E'+n).conditionalFormats.addCustom('=$D'+n+'="'+status+'"',{fill:color});
  }
  if(n>=22 || ['G09','G5-A','G5-B','G5-D','G5-E','G5-F','G5-G'].includes(r[0])){
   tab.getRange('A'+n+':D'+n).values=[r.slice(0,4)];
   tab.getRange('F'+n+':G'+n).values=[r.slice(5)];
   tab.getRange('E'+n).formulas=[['=IF(D'+n+'="Выполнено","✓","")']];
  }
 }
}
for (let j=69;j<=rows.log.length+4;j++){
 const range=log.getRange('A'+j+':F'+j);
 range.copyFrom(log.getRange('A68:F68'),'all');
 range.format.rowHeight=112;
 range.values=[rows.log[j-5]];
}
summary.getRange('A2').values=[['29.12.2026 • G14 в работе • G13 на проверке • игровая приёмка открыта']];
summary.getRange('B5:D5').formulas=[["=COUNTA('Ядро'!A5:A23)","=COUNTIF('Ядро'!D5:D23,\"Выполнено\")","=IFERROR(C5/(B5-COUNTIF('Ядро'!D5:D23,\"Исключено\")),0)"]];
wb.recalculate();
console.log(summary.getRange('B5:D6').values);
await render(preview+'.after.png','A21:G23');
await (await SpreadsheetFile.exportXlsx(wb)).save(output);
