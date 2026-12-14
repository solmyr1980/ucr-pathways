// Plain matrices, with literal identifiers and source values. No formulas or applied cell styles.
import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const tables = JSON.parse(await fs.readFile('data.json','utf8'));
const dest=process.argv[2];
const wb=Workbook.create();
for (const [tab,rows] of Object.entries(tables)) {
    const sheet=wb.worksheets.add(tab);
    const n=rows[0].length;
    // Column widths only. Keep the source matrix flat and unformatted.
    const caps={reason:108,target_id:24,provider:39,programme:43,track:38,review_flags:68,next_action:82,
        OMSCHRIJVING:85,WEBSITE:62,website_hints:62,scope_check:88,source_rows:49};
    for(let col=0;col<n;col++) {
        const label=rows[0][col];
        const max=Math.max(...rows.map(row=>String(row[col]).length));
        const width=Math.max(13,Math.ceil(label.length*1.25)+3,Math.min(caps[label]??53,Math.ceil(max*1.12)+3));
        sheet.getRangeByIndexes(0,col,1,1).format.columnWidth=width;
    }
    for(let i=0;i<rows.length;i+=250) {
        const batch=rows.slice(i,i+250).map(row=>row.map(x=>x===''?null:x));
        sheet.getRangeByIndexes(i,0,batch.length,n).values=batch;
    }
}
wb.recalculate();
for (const tab of Object.keys(tables)) {
    const test=await wb.inspect({kind:'table',range:"'"+tab+"'!A1:C2",include:'values,formulas',tableMaxRows:2,tableMaxCols:3});
    if(!test.ndjson) throw Error('Empty range in '+tab);
}
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:10}});
if (process.env.REGISTER_PREVIEW) {
    await fs.mkdir(process.env.REGISTER_PREVIEW,{recursive:true});
    for (const tab of Object.keys(tables)) {
        const image=await wb.render({sheetName:tab,range:'A1:F4',scale:1,format:'png'});
        await fs.writeFile(process.env.REGISTER_PREVIEW+'/'+tab+'.png',new Uint8Array(await image.arrayBuffer()));
    }
}
await (await SpreadsheetFile.exportXlsx(wb)).save(dest);
