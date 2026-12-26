// node to_pdf.mjs in.md out.pdf : plain sample-document look
import {createRequire} from 'module'; import fs from 'fs';
const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const [i,o]=process.argv.slice(2); const b=s=>s.replace(/\*\*(.+?)\*\*/g,'<b>$1</b>');
let h='',t=false; for(const l of fs.readFileSync(i,'utf8').split('\n')){ const row=l.startsWith('|');
 if(!row&&t){h+='</table>';t=false}
 if(row){ if(/^\|-/.test(l))continue; if(!t){h+='<table>';t=true} h+='<tr>'+l.split('|').slice(1,-1).map(c=>`<td>${b(c.trim())}</td>`).join('')+'</tr>'}
 else if(l.startsWith('## '))h+=`<h2>${b(l.slice(3))}</h2>`; else if(l.startsWith('# '))h+=`<h1>${b(l.slice(2))}</h1>`;
 else if(l.trim())h+=`<p>${b(l.replace(/^- /,'• '))}</p>`}
if(t)h+='</table>';
const br=await chromium.launch(),p=await br.newPage(); await p.setContent(`<meta charset=utf8><style>body{font:11.5pt/1.5 Georgia,"WenQuanYi Zen Hei",serif;color:#222}h1{font-size:18pt;text-align:center}h2{font-size:13pt;margin:14pt 0 4pt}p{margin:4pt 0}table{width:100%;border-collapse:collapse}td{border-bottom:1px solid #ccc;padding:3pt 5pt}td:last-child{text-align:right}</style>${h}`);
await p.pdf({path:o,format:'A4',margin:{top:'18mm',bottom:'18mm',left:'20mm',right:'20mm'}}); await br.close();
