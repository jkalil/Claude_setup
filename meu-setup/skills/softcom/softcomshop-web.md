# SoftcomShop web (`*.meusoftcom.com.br`): mapa HTTP e implantação em lote

O SoftcomShop web é **Laravel**. Cada cliente tem seu subdomínio (`<cliente>.meusoftcom.com.br`) com **login e sessão próprios**.
Toda ação da tela é um formulário `POST` com `_token` (CSRF) ou um GET/POST de AJAX. Dá para fazer em lote por HTTP,
sem clicar tela a tela: o código roda **dentro da aba já logada** (mesma origem, cookie da sessão, `_token` lido do próprio form).

Mapeado em 30/11/2026 ao implantar 11 restaurantes (Lucena, Padre Pio, Deus é Fiel, Iderlan).

## Onde achar a URL do cliente

Portal do Franqueado → ficha do cliente → aba **Backlog** → seção "Produtos Endereços URL" (coluna URL; **não** ler Usuário/Senha).
Rota: `cliente/index/backlog/parent_id/<id_portal>/table/cliente_backlog`. ID do portal: busca `cliente/index?CGC=<cnpj só dígitos>`.
Código pronto (só GET): `Supersoftcom/app/portal.py` + `app/ficha_portal.py`.

## Login

- Tela: `/auth/login` (e-mail + senha). **Claude não digita senha** de cliente nem a senha da conta "fabrica": o usuário entra.
  Depois disso, Claude pode clicar "Acessar" se o usuário pedir.
- Painel de navegador do app: máx. 9 abas. Aba em segundo plano às vezes não recebe clique por coordenada: dê `tabs_select` antes.
- A sessão de cada subdomínio sobrevive a navegar a aba para outro cliente e voltar.

## Receita: ler o form, trocar campos, postar, reler

```js
const P=new DOMParser(); const g=async u=>P.parseFromString(await (await fetch(u)).text(),'text/html');
const post=async(f,over)=>{const fd=new FormData(f); for(const [k,v] of Object.entries(over)) fd.set(k,v);
  return (await fetch(f.getAttribute('action'),{method:'POST',body:fd})).status;};   // 200 = salvou (segue redirect)
const idDe=(d,re,txt)=>{for(const a of d.querySelectorAll('a[href]')){const m=a.getAttribute('href').match(re);
  if(m&&a.closest('tr')&&txt.test(a.closest('tr').innerText)) return m[1];} return null;};
// ex.: const f=(await g('/grupo-padrao/novo')).querySelector('[name=nome]').form; await post(f,{nome:'REFEIÇÃO'});
```

Regras da receita:
- **Sempre** parta do form da própria tela (`/…/novo` ou `/…/{id}/editar`): ele traz `_token`, campos ocultos e padrões.
- **Idempotente:** antes de criar, procure na listagem (`idDe`) e só crie se não existir. Depois **releia** a tela e compare.
- Autocomplete = par `campo_id` (oculto, é o que grava) + `auto_campo_id` (texto). Mande os dois.
- Switch (`switchery`) = par `campo` (oculto, `1`/`0`) + `switcher_campo`.
- Valores em formato BR: `13,31`, `0,00`.
- Diálogos de confirmação da tela (ex.: "produto não possui informações fiscais") são só do JS; o POST direto não os mostra.

## Rotas mapeadas

| O quê | Tela (GET) | Grava | Campos principais |
|---|---|---|---|
| Empresa (dados cadastrais) | `/cadastro/empresa` → `/cadastro/empresa/{id}/editar` | form `#form-empresa` → `/cadastro/empresa/salvar` | `cnpj`, `inscricao_estadual`, `inscricao_municipal`, `nome` (Unidade, ex. MATRIZ), `fantasia`, `razao_social`, `cep`, `endereco`, `numero`, `complemento`, `bairro` (oculto) + `auto_bairro`, `cidade_id` + `auto_cidade_id`, `ddd`, `telefone`, `email`, `nome_impressao` |
| Bairro novo | modal do "+" do Bairro (`/bairro/novo`) | `POST /bairro/salvar` | `nome`, `taxa_entrega`. **No painel do app este POST foi bloqueado (ERR_BLOCKED_BY_CLIENT): o usuário salva o popup.** Bairro só grava se existir: o oculto `bairro` só muda ao escolher sugestão existente |
| Certificado A1 | `/documentos-fiscais/certificado/1` (AJAX da aba) | form da aba Certificado Sefaz | `description[]`, `file[]`, `certPassword`. **O usuário anexa e digita a senha.** `Verificar Certificado` = `/nuvemfiscal/certificado/1/verificar` é ação, não leitura |
| Ambiente NFC-e | `/serie/nfce` | switch `#switcher_ambiente_nfe` → `data-href=/serie/nfce/ambiente` | oculto `ambiente_nfe`: **1 = produção, 2 = homologação**. É toggle: confira o valor antes, senão inverte |
| Série NFC-e | `/serie/nfce/novo` (modal) | form da modal (submit `#btn-salvar`) | `serie`, `numeracao_inicial` (1), `num_nfce`. A primeira série vira padrão sozinha (`/serie/nfce/trocar/{id}` troca) |
| CSC NFC-e | `/serie/nfce` (Listagem de CSC → Novo) | — | não mapeado ainda |
| Grupo de produto | `/grupo-padrao` → `/grupo-padrao/novo` | `POST /grupo-padrao/salvar` | `nome`, `comissao`, `vender`, `ativo`, `enviar_vendas_360`, `hortifruit`, `restricao_idade` |
| Produto | `/produto` → `/produto/novo`, `/produto/{id}/editar` | `POST /produto/salvar` | `nome`, `grupo_id` + `auto_grupo_id`, `unidade_medida_id` + `auto_unidade_medida_id` (1 = UND), `preco_compra`, `margem_lucro`, `preco_venda`, `tipo_produto` (PRODUTO), `vender`, `controlar_estoque` |
| Produto: fiscal | `/produto/{id}/detalhes-fiscais/empresa/{empresa}` | `POST /produto/{id}/detalhes-fiscais/salvar-impostos` | `produto_empresa_id`, `vinculo_fiscal_id` + `auto_…`, `origem` + `auto_origem`, `ncm` + `auto_ncm`, `cest` + `auto_cest`, `tributos_federais/estaduais/municipais` (IBPT: a tela preenche ao escolher o NCM) |
| Vínculos fiscais | `/nfe-nfce/vinculos-fiscais` | — | padrão de fábrica: 1 TAXA DE ENTREGA, 2 ICMS Tributado - Pis Isento, 3 ICMS cobrado anteriormente por ST, 4 ICMS Isento - PIS Isento |
| Autocompletes | — | `POST /produto/grupo/autocomplete`, `POST /softcomtecnologia/autocomplete` (`t=bairro`…) | busca, não grava |

## Checklist de implantação (o que "liberam errado")

1. **Empresa:** a liberação vem com IM `123456`, e-mail `a@a.com`, bairro e telefone vazios, número `0` e "S/N," colado no endereço.
   Corrija pelos dados da SEFAZ/Receita (o usuário costuma ter um `resultados.json`). Fantasia = razão social se ele pedir
   (atenção: com `nome_impressao=FANTASIA`, filiais do mesmo dono saem com o mesmo nome no cupom).
2. **Certificado A1:** teste a senha local antes (`certutil -p <senha> -dump arq.pfx`; `ERROR_INVALID_PASSWORD` = senha errada).
   O CN traz `NOME:CNPJ`. Certificado da matriz (`/0001-`) serve para a filial. Renomeie arquivos genéricos para `NOME_CNPJ.pfx`.
3. **NFC-e:** ambiente produção + série 3 padrão. Lembre o CSC (sem ele a NFC-e em produção é rejeitada).
4. **Produto modelo:** copie de um cliente já pronto (ex.: REFEICAO PRONTA, grupo REFEIÇÃO, UND, NCM 21069090, CEST 1709700,
   vínculo 2, IBPT 19,22/20,00). Tudo por HTTP com a receita acima.

## Cuidados

- É produção do cliente: só grave o que o usuário pediu; releia depois de gravar e reporte o valor relido.
- Não leia nem copie senhas (campos `senha`, `certPassword`, tokens) para o chat ou arquivo.
- Página de outro cliente aberta pelo usuário serve de **modelo só leitura**.
