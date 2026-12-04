// Cadastra o cliente SECRETARIA DE ESTADO DO DESENVOLVIMENTO HUMANO (destinatário da NF-e mensal Tá na Mesa)
// só se ainda não existir. Rodar via javascript_tool na aba logada do cliente (tabs_select antes).
// Rotas: GET /cadastro/cliente?cpf_cnpj=... (listagem filtrada), GET /cadastro/cliente/novo (form + _token),
// POST /cadastro/cliente/salvar. Modelo: cliente 2 do Silas filial (02/12/2026).
(async () => {
  const CNPJ = '08778276000107';
  const busca = async () => {
    const t = await fetch('/cadastro/cliente?cpf_cnpj=' + CNPJ).then(r => r.text());
    if (!/search-menu/.test(t)) return { login: false };
    return { login: true, ids: [...new Set([...t.matchAll(/cliente\/(\d+)\/editar/g)].map(x => x[1]))], tem: /08\.?778\.?276/.test(t) };
  };
  const b0 = await busca();
  if (!b0.login) return { host: location.host, status: 'SEM LOGIN' };
  if (b0.tem) return { host: location.host, status: 'JA EXISTIA', ids: b0.ids };
  const html = await fetch('/cadastro/cliente/novo').then(r => r.text());
  const d = document.createElement('div'); d.innerHTML = html;
  const f = [...d.querySelectorAll('form')].find(x => /cliente\/salvar/.test(x.getAttribute('action') || ''));
  if (!f) return { host: location.host, status: 'FORM NAO ACHADO' };
  const fd = new FormData(f);
  const nome = 'SECRETARIA DE ESTADO DO DESENVOLVIMENTO HUMANO';
  Object.entries({
    pessoa: 'JURIDICA', cpf_cnpj: CNPJ, inscricao_estadual: '161728510', contribuinte_icms: '1', nome, razao_social: nome,
    cep: '58030002', endereco: 'Avenida Presidente Epitácio Pessoa', numero: '2501', complemento: 'EDF JULIO A PINTO',
    bairro: 'ESTADOS', auto_bairro: 'ESTADOS', cidade_id: '1336', auto_cidade_id: 'JOAO PESSOA - PB',
    indicador_finalidade: '1', tipo_cliente_id: '1', auto_tipo_cliente_id: 'CONSUMIDOR', bloqueado: '0', desativado: '0',
  }).forEach(([k, v]) => fd.set(k, v));
  const r = await fetch(f.getAttribute('action'), { method: 'POST', body: fd, headers: { 'X-CSRF-TOKEN': fd.get('_token') } });
  const b1 = await busca();
  let lido = null;
  if (b1.ids && b1.ids[0]) {
    const e = document.createElement('div'); e.innerHTML = await fetch(`/cadastro/cliente/${b1.ids[0]}/editar`).then(r => r.text());
    const g = n => (e.querySelector(`[name="${n}"]`) || {}).value;
    lido = { id: b1.ids[0], nome: g('nome'), cnpj: g('cpf_cnpj'), ie: g('inscricao_estadual'), contrib: g('contribuinte_icms'),
      cidade: g('auto_cidade_id'), bairro: g('bairro'), cep: g('cep'), num: g('numero') };
  }
  return { host: location.host, status: b1.tem ? 'CRIADO' : 'FALHOU', http: r.status, lido };
})()
