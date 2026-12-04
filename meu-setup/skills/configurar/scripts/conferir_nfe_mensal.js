// CONFERIR_NFE_MENSAL (só leitura): NF-e (ambiente, séries, natureza), cliente Secretaria, produto MARMITA e vínculo
// "ICMS Isento - PIS Isento" (linhas NFE/NFCe). Rodar via javascript_tool na aba logada (tabs_select + esperar 1,5 s antes).
(async () => {
  const P = new DOMParser(), XH = { 'X-Requested-With': 'XMLHttpRequest' };
  const g = async (u, h) => P.parseFromString(await (await fetch(u, { headers: h })).text(), 'text/html');
  const v = (d, n) => d.querySelector(`[name="${n}"]`)?.getAttribute('value') ?? d.querySelector(`[name="${n}"]`)?.value;
  const out = { host: location.host };
  let d = await g('/serie/nfe');
  if (!d.querySelector('#ambiente_nfe')) return { ...out, erro: 'sem login ou sem /serie/nfe' };
  out.nfe = { amb: d.querySelector('#ambiente_nfe').value, natureza: v(d, 'auto_cfop_id'),
    series: [...d.querySelectorAll('a.editarSerie')].map(a => a.closest('tr').innerText.replace(/\s+/g, ' ').trim() + (a.closest('tr').querySelector('.fa-check') ? ' [padrao]' : '')) };
  const tc = await (await fetch('/cadastro/cliente?cpf_cnpj=08778276000107')).text();
  const cid = [...tc.matchAll(/cliente\/(\d+)\/editar/g)].map(x => x[1])[0];
  if (cid && /08\.?778\.?276/.test(tc)) { const c = await g(`/cadastro/cliente/${cid}/editar`);
    out.cliente = { id: cid, nome: v(c, 'nome'), ie: v(c, 'inscricao_estadual'), contrib: v(c, 'contribuinte_icms'), cidade: v(c, 'auto_cidade_id'), cep: v(c, 'cep') };
  } else out.cliente = 'NAO EXISTE';
  const prods = [...(await g('/produto')).querySelectorAll('a[href]')].map(a => ({ m: a.getAttribute('href').match(/produto\/(\d+)\/editar/), t: a.closest('tr')?.innerText.replace(/\s+/g, ' ').trim() })).filter(x => x.m && x.t);
  const pm = prods.find(x => /MARMITA/i.test(x.t));
  if (pm) { const pid = pm.m[1], c = await g(`/produto/${pid}/editar`), f = await g(`/produto/${pid}/detalhes-fiscais/empresa/1`);
    out.marmita = { pid, nome: v(c, 'nome'), grupo: v(c, 'auto_grupo_id'), un: v(c, 'auto_unidade_medida_id'), preco: v(c, 'preco_venda'),
      vinculo: v(f, 'auto_vinculo_fiscal_id'), origem: v(f, 'origem'), ncm: v(f, 'ncm'), cest: v(f, 'cest'), fed: v(f, 'tributos_federais'), est: v(f, 'tributos_estaduais') };
  } else out.marmita = 'NAO EXISTE';
  out.outros_produtos = [...new Set(prods.map(x => x.t.slice(0, 70)))];
  const vid = [...(await g('/nfe-nfce/vinculos-fiscais')).querySelectorAll('table tbody tr')].map(r => r.innerText.replace(/\s+/g, ' ').trim()).find(t => t.includes('ICMS Isento - PIS Isento'))?.split(' ')[0];
  if (vid) { const rows = [...(await g(`/nfe-nfce/vinculos-fiscais/${vid}/editar`)).querySelectorAll(`a[href*="configuracoes/${vid}/editar/saida/"]`)].map(a => ({ t: a.closest('tr').innerText.replace(/\s+/g, ' ').trim(), id: a.getAttribute('href').match(/(\d+)$/)[1] }));
    out.vinculo = { vid, linhas: [] };
    for (const r of rows) { const f = await g(`/nfe-nfce/vinculos-fiscais-configuracoes/${vid}/editar/saida/${r.id}`, XH);
      out.vinculo.linhas.push({ linha: r.id, txt: r.t.slice(0, 90), cfop_nfe: v(f, 'cfop_nfe_saida'), cfop_nfce: v(f, 'cfop_nfce_saida'), csosn: v(f, 'cst_csosn') }); }
  } else out.vinculo = 'NAO ACHADO';
  return out;
})()
