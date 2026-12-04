// Blocos para colar no javascript_tool (painel do navegador), dentro da aba JÁ LOGADA do cliente.
// Cada bloco é independente. Troque só as constantes em MAIÚSCULAS no topo do bloco.
// Todos devolvem texto curto para o chat. Nenhum devolve senha/CSC.

// ===================== LER_EMPRESA (só leitura; rode ANTES de mudar a fantasia) =====================
(async()=>{
  if(location.pathname.includes('login')) return 'sem login '+location.host;
  const P=new DOMParser(); const d=P.parseFromString(await (await fetch('/cadastro/empresa/1/editar')).text(),'text/html');
  const v=n=>d.querySelector(`[name="${n}"]`)?.getAttribute('value')??'';
  const o={host:location.host}; ['cnpj','inscricao_estadual','inscricao_municipal','nome','fantasia','razao_social','cep','endereco',
   'numero','complemento','bairro','auto_cidade_id','ddd','telefone','email'].forEach(n=>o[n]=v(n));
  return JSON.stringify(o);
})()

// ===================== EMPRESA_GRAVAR (só com OK do usuário para estes valores) =====================
// Bairro: aqui grava o texto no oculto "bairro". Se o bairro não existir no cadastro de bairros, prefira o "+" da tela (usuário).
(async()=>{
  const CNPJ='00000000000000';                       // trava: só grava se o CNPJ da tela for este
  const NOVO={endereco:'R EXEMPLO', numero:'S/N', bairro:'CENTRO', auto_bairro:'CENTRO', ddd:'83', telefone:'999999999',
              inscricao_municipal:'', email:''};      // + fantasia:'RAZAO' se pedido
  const P=new DOMParser(); const d=P.parseFromString(await (await fetch('/cadastro/empresa/1/editar')).text(),'text/html');
  const f=d.querySelector('#form-empresa')||d.querySelector('[name=razao_social]').form;
  if((f.querySelector('[name=cnpj]').getAttribute('value')||'').replace(/\D/g,'')!==CNPJ) throw new Error('CNPJ da tela diferente');
  const fd=new FormData(f); for(const [k,x] of Object.entries(NOVO)) fd.set(k,x);
  const st=(await fetch(f.getAttribute('action'),{method:'POST',body:fd})).status;
  const r=P.parseFromString(await (await fetch('/cadastro/empresa/1/editar')).text(),'text/html');
  const lido=Object.keys(NOVO).map(n=>n+'='+(r.querySelector(`[name="${n}"]`)?.getAttribute('value')??'')).join(', ');
  return location.host+' POST '+st+' || relido: '+lido;
})()

// ===================== CONFERIR_CERT (só leitura) =====================
(async()=>{
  const d=new DOMParser().parseFromString(await (await fetch('/documentos-fiscais/certificado/1',{headers:{'X-Requested-With':'XMLHttpRequest'}})).text(),'text/html');
  return location.host+' => '+JSON.stringify([...d.querySelectorAll('table tbody tr')].map(r=>r.innerText.replace(/\s+/g,' ').trim()));
})()

// ===================== CONFERIR_NFCE (só leitura) =====================
(async()=>{
  const d=new DOMParser().parseFromString(await (await fetch('/serie/nfce')).text(),'text/html');
  const series=[...d.querySelectorAll('a.editarSerie')].map(a=>a.closest('tr').innerText.replace(/\s+/g,' ').trim()+(a.closest('tr').querySelector('.fa-check')?' [padrao]':''));
  return location.host+' amb='+d.querySelector('#ambiente_nfe')?.value+' (1=producao) | series: '+series.join(' ; ');
})()

// ===================== CONFERIR_CSC (só leitura; compara sem mostrar o código) =====================
(async()=>{
  const EXP='XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX', IDT='000001';   // CSC esperado da MATRIZ deste cliente
  const d=new DOMParser().parseFromString(await (await fetch('/serie/nfce')).text(),'text/html');
  const rows=[...[...d.querySelectorAll('table')].at(-1).querySelectorAll('tbody tr')].map(r=>r.innerText.replace(/\s+/g,' ').trim()).filter(t=>/[0-9A-F]{8}-/i.test(t));
  return location.host+' | csc_linhas='+rows.length+' | '+(rows.map(t=>(t.toUpperCase().includes(EXP)?'CSC CONFERE':'CSC DIVERGE')+' / idtoken '+(new RegExp('\\b'+IDT+'\\b').test(t)?IDT+' ok':'diferente')).join(' ; ')||'SEM CSC');
})()

// ===================== LER_MODELO (só leitura, na aba do cliente-modelo; ex.: sushimahculinaria produto 3) =====================
(async()=>{
  const PID=3;
  const P=new DOMParser(); const g=async u=>P.parseFromString(await (await fetch(u)).text(),'text/html');
  const c=await g(`/produto/${PID}/editar`), f=await g(`/produto/${PID}/detalhes-fiscais/empresa/1`);
  const v=(d,n)=>{const e=d.querySelector(`[name="${n}"]`); if(!e) return null; if(e.tagName==='SELECT') return e.querySelector('option[selected]')?.textContent.trim(); return e.getAttribute('value')};
  return JSON.stringify({cad:Object.fromEntries(['nome','auto_grupo_id','auto_unidade_medida_id','preco_compra','margem_lucro','preco_venda','tipo_produto'].map(n=>[n,v(c,n)])),
    fis:Object.fromEntries(['auto_vinculo_fiscal_id','origem','auto_origem','ncm','auto_ncm','cest','auto_cest','tributos_federais','tributos_estaduais','tributos_municipais'].map(n=>[n,v(f,n)]))});
})()

// ===================== PRODUTO_LOTE (grava; idempotente; relê) =====================
(async()=>{
  if(location.pathname.includes('login')) throw new Error('sem login '+location.host);
  const GRUPO='REFEIÇÃO', PROD='FORNECIMENTO DE REFEIÇÃO PRONTA TIPO ALMOÇO (MARMITA)', PRECO='13,31', VINC='ICMS Isento - PIS Isento';
  const FIS={origem:'0',auto_origem:'0 - Nacional',ncm:'21069090',auto_ncm:'21069090 - Outras',cest:'1709700',auto_cest:'1709700 - Chá',
             tributos_federais:'19,22',tributos_estaduais:'20,00',tributos_municipais:'0,00'};
  const P=new DOMParser(); const g=async u=>P.parseFromString(await (await fetch(u)).text(),'text/html');
  const post=async(f,over)=>{const fd=new FormData(f); for(const [k,x] of Object.entries(over)) fd.set(k,x); return (await fetch(f.getAttribute('action'),{method:'POST',body:fd})).status;};
  const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
  const idDe=(d,re,txt)=>{for(const a of d.querySelectorAll('a[href]')){const m=a.getAttribute('href').match(re); if(m&&a.closest('tr')&&txt.test(a.closest('tr').innerText)) return m[1];} return null;};
  const log=[location.host];
  let gid=idDe(await g('/grupo-padrao'),/grupo-padrao\/(\d+)\/editar/,new RegExp(esc(GRUPO)));
  if(!gid){const f=(await g('/grupo-padrao/novo')).querySelector('[name=nome]').form; log.push('grupo POST '+await post(f,{nome:GRUPO})); gid=idDe(await g('/grupo-padrao'),/grupo-padrao\/(\d+)\/editar/,new RegExp(esc(GRUPO)));} else log.push('grupo ja existia');
  if(!gid) throw new Error('grupo nao criado '+log);
  let pid=idDe(await g('/produto'),/produto\/(\d+)\/editar/,new RegExp(esc(PROD)));
  if(!pid){const f=(await g('/produto/novo')).querySelector('[name=nome]').form; log.push('produto POST '+await post(f,{nome:PROD,grupo_id:gid,auto_grupo_id:GRUPO,preco_venda:PRECO})); pid=idDe(await g('/produto'),/produto\/(\d+)\/editar/,new RegExp(esc(PROD)));} else log.push('produto ja existia');
  if(!pid) throw new Error('produto nao criado '+log);
  const vid=[...(await g('/nfe-nfce/vinculos-fiscais')).querySelectorAll('table tbody tr')].map(r=>r.innerText.replace(/\s+/g,' ').trim()).find(t=>t.includes(VINC))?.split(' ')[0];
  if(!vid) throw new Error('vinculo nao achado: '+VINC);
  const ff=(await g(`/produto/${pid}/detalhes-fiscais/empresa/1`)).querySelector('[name=auto_vinculo_fiscal_id]').form;
  log.push('fiscal POST '+await post(ff,{vinculo_fiscal_id:vid,auto_vinculo_fiscal_id:VINC,...FIS}));
  const c=await g(`/produto/${pid}/editar`), f2=await g(`/produto/${pid}/detalhes-fiscais/empresa/1`); const v=(d,n)=>d.querySelector(`[name=${n}]`)?.getAttribute('value');
  log.push(`gid=${gid} pid=${pid} vid=${vid}`, ['nome','auto_grupo_id','auto_unidade_medida_id','preco_venda'].map(n=>n+'='+v(c,n)).join(', '),
           ['auto_vinculo_fiscal_id','origem','ncm','cest','tributos_federais','tributos_estaduais'].map(n=>n+'='+v(f2,n)).join(', '));
  return log.join(' || ');
})()

// ===================== NFCE_LOTE (grava: ambiente PRODUÇÃO + série 3 padrão; idempotente; relê) =====================
// O switch da tela faz POST data-href (/serie/nfce/ambiente) com id, _token, tipo=ambiente, ambiente_nfce=<1|2>. Valor explícito: não inverte.
(async()=>{
  const P=new DOMParser(); const g=async u=>P.parseFromString(await (await fetch(u)).text(),'text/html'); const log=[location.host];
  let d=await g('/serie/nfce'); const h=d.querySelector('#ambiente_nfe'); const tok=d.querySelector('meta[name=csrf-token]').content;
  if(h.value!=='1'){ const fd=new FormData(); fd.set('id',h.dataset.id); fd.set('_token',tok); fd.set('tipo','ambiente'); fd.set('ambiente_nfce','1');
    log.push('ambiente POST '+(await fetch(h.dataset.href,{method:'POST',body:fd,headers:{'X-Requested-With':'XMLHttpRequest'}})).status); } else log.push('ambiente ja producao');
  d=await g('/serie/nfce');
  if(d.querySelectorAll('a.editarSerie').length===0){ const f=(await g('/serie/nfce/novo')).querySelector('[name=serie]').form; const fd=new FormData(f);
    fd.set('serie','3'); fd.set('numeracao_inicial','1');
    log.push('serie POST '+(await fetch(f.getAttribute('action'),{method:'POST',body:fd,headers:{'X-Requested-With':'XMLHttpRequest'}})).status); } else log.push('serie ja existe');
  d=await g('/serie/nfce');
  log.push('amb='+d.querySelector('#ambiente_nfe').value, [...d.querySelectorAll('a.editarSerie')].map(a=>a.closest('tr').innerText.replace(/\s+/g,' ').trim()+(a.closest('tr').querySelector('.fa-check')?' [padrao]':'')).join(' ; '));
  return log.join(' || ');
})()

// ===================== NFE_LOTE (grava: NF-e produção + série 3 padrão + natureza CFOP 5929; idempotente; relê) =====================
// Testado 02/12/2026 (Lucena). Ambiente: POST /serie/nfe/ambiente tipo=ambiente, ambiente_nfe=1 (valor explícito, não inverte).
// Obs.: na 1ª execução a série 1 (sem nota) sumiu da lista e ficou só a 3 padrão.
(async()=>{
const P=new DOMParser(),g=async u=>P.parseFromString(await (await fetch(u)).text(),'text/html'),log=[location.host];
const XH={'X-Requested-With':'XMLHttpRequest'};
let d=await g('/serie/nfe');const tok=d.querySelector('meta[name=csrf-token]').content;const h=d.querySelector('#ambiente_nfe');
const series=dd=>[...dd.querySelectorAll('a.editarSerie')].map(a=>{const tr=a.closest('tr');const tro=tr.querySelector('a[href*="/trocar/"]');return {txt:tr.innerText.replace(/\s+/g,' ').trim(),serie:tr.innerText.trim().split(/\s+/)[0],id:(tro||a).getAttribute('href').match(/(\d+)$/)?.[1],padrao:!!tr.querySelector('.fa-check')}});
if(h.value!=='1'){const fd=new FormData();fd.set('id',h.dataset.id);fd.set('_token',tok);fd.set('tipo','ambiente');fd.set('ambiente_nfe','1');log.push('amb POST '+(await fetch(h.dataset.href,{method:'POST',body:fd,headers:XH})).status)}else log.push('amb ja 1');
d=await g('/serie/nfe');let s3=series(d).find(s=>s.serie==='3');
if(!s3){const f=(await g('/serie/nfe/novo')).querySelector('[name=serie]').form;const fd=new FormData(f);fd.set('serie','3');fd.set('numeracao_inicial','1');fd.delete('padrao');
 log.push('serie3 POST '+(await fetch(f.getAttribute('action'),{method:'POST',body:fd,headers:XH})).status);d=await g('/serie/nfe');s3=series(d).find(s=>s.serie==='3');}else log.push('serie3 ja existe');
if(!s3) return log.concat('SERIE 3 NAO CRIADA').join(' || ');
if(!s3.padrao) log.push('trocar '+s3.id+' '+await (await fetch('/serie/nfe/trocar/'+s3.id,{headers:XH})).text()); else log.push('serie3 ja padrao');
const ac=new URLSearchParams({q:'5929',t:'nfe_natureza',value:'id',label:'descricao',_token:tok});
const r=await (await fetch('/serie/nfe/natureza/autoComplete',{method:'POST',body:ac,headers:{...XH,'X-CSRF-TOKEN':tok}})).json();
const lst=(r.data||r.results||r);const it=(Array.isArray(lst)?lst:Object.values(lst).flat()).find(x=>String(x.descricao||x.label||'').startsWith('5929'));
if(!it) return log.concat('5929 nao achado').join(' || ');
const nf=new URLSearchParams({cfop_id:it.id,_token:tok});
log.push('natureza '+JSON.stringify(await (await fetch('/serie/nfe/natureza',{method:'POST',body:nf,headers:{...XH,'X-CSRF-TOKEN':tok}})).json()).slice(0,120));
d=await g('/serie/nfe');log.push('RELIDO amb='+d.querySelector('#ambiente_nfe').value+' cfop='+d.querySelector('[name=auto_cfop_id]')?.getAttribute('value')+' series='+series(d).map(s=>s.txt+(s.padrao?' [padrao]':'')).join(' ; '));
return log.join(' || ')})()

// ===================== VINCULO_NFE_5929 (grava: vínculo "ICMS Isento - PIS Isento", linha documento NFE → CFOP saída 5929; relê) =====================
// Pedido do usuário 02/12/2026. Só a linha NFE (a NFCe fica 5102). Tela: /nfe-nfce/vinculos-fiscais/<id>/editar → "Saída".
// Form: GET /nfe-nfce/vinculos-fiscais-configuracoes/<vid>/editar/saida/<linha> (XHR) → POST /nfe-nfce/vinculos-fiscais-configuracoes/<vid>/salvar.
(async()=>{const P=new DOMParser(),XH={'X-Requested-With':'XMLHttpRequest'};const DESC='LANÇAMENTO EFETUADO EM DECORRÊNCIA DE EMISSÃO DE DOCUMENTO F';
const vid=[...P.parseFromString(await (await fetch('/nfe-nfce/vinculos-fiscais')).text(),'text/html').querySelectorAll('table tbody tr')].map(r=>r.innerText.replace(/\s+/g,' ').trim()).find(t=>t.includes('ICMS Isento - PIS Isento'))?.split(' ')[0];
if(!vid) return 'vinculo nao achado';
const rows=[...P.parseFromString(await (await fetch(`/nfe-nfce/vinculos-fiscais/${vid}/editar`)).text(),'text/html').querySelectorAll(`a[href*="configuracoes/${vid}/editar/saida/"]`)].map(a=>({t:a.closest('tr').innerText.replace(/\s+/g,' '),id:a.getAttribute('href').match(/(\d+)$/)[1]}));
const nfe=rows.filter(r=>/\bNFE\b/.test(r.t)); if(nfe.length!==1) return 'linhas NFE: '+JSON.stringify(rows);
const url=`/nfe-nfce/vinculos-fiscais-configuracoes/${vid}/editar/saida/${nfe[0].id}`;
const f=P.parseFromString(await (await fetch(url,{headers:XH})).text(),'text/html').forms[0];const fd=new FormData(f);
const antes=fd.get('cfop_nfe_saida');
fd.set('cfop_nfe_saida','5929');fd.set('auto_cfop_nfe_saida','5929 - '+DESC);fd.set('nfe_natureza_operacao_texto_saida',DESC);
const r=await fetch(f.getAttribute('action'),{method:'POST',body:fd,headers:XH});
const f2=P.parseFromString(await (await fetch(url,{headers:XH})).text(),'text/html');const v=n=>f2.querySelector(`[name=${n}]`)?.getAttribute('value');
const f3=P.parseFromString(await (await fetch(`/nfe-nfce/vinculos-fiscais-configuracoes/${vid}/editar/saida/${rows.find(x=>/NFCe/.test(x.t))?.id}`,{headers:XH})).text(),'text/html');
return location.host+' | vinc '+vid+' linha '+nfe[0].id+' | antes '+antes+' | POST '+r.status+' | RELIDO nfe='+v('cfop_nfe_saida')+' cst='+v('cst_csosn')+' | NFCe='+f3.querySelector('[name=cfop_nfce_saida]')?.getAttribute('value')})()
