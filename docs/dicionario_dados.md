# Dicionário de Dados — FinBank

## Fonte

Arquivo: `desafio_dados_finbank_dirty.xlsx`
Sheets: `clientes`, `transacoes`, `cartao`

---

## Camada Raw

### raw.clientes
| Coluna | Tipo | Descrição |
|---|---|---|
| id_cliente | INTEGER | Identificador único do cliente |
| segmento | VARCHAR | Segmento do cliente: pj, varejo, alta_renda |
| score_credito | INTEGER | Score de crédito entre 300 e 900 |

### raw.transacoes
| Coluna | Tipo | Descrição |
|---|---|---|
| id_transacao | INTEGER | Identificador da transação — contém duplicatas na fonte |
| id_cliente | INTEGER | FK para raw.clientes |
| valor | FLOAT | Valor da transação em reais — contém 21 nulos na fonte |
| tipo | VARCHAR | Tipo da transação: credito ou debito |

### raw.cartao
| Coluna | Tipo | Descrição |
|---|---|---|
| id_cliente | INTEGER | FK para raw.clientes |
| valor_fatura | FLOAT | Valor da fatura do cartão em reais |
| dias_atraso | INTEGER | Bucket de atraso: 0, 5, 10, 30 ou 60 dias |

---

## Camada Staging

### stg_clientes
| Coluna | Tipo | Descrição |
|---|---|---|
| id_cliente | INTEGER | Identificador único do cliente |
| segmento | VARCHAR | Segmento padronizado em minúsculas e sem espaços |
| score_credito | INTEGER | Score de crédito entre 300 e 900 |
| segmento_descricao | VARCHAR | Descrição legível do segmento: Pessoa Juridica, Varejo, Alta Renda |

### stg_transacoes
| Coluna | Tipo | Descrição |
|---|---|---|
| id_transacao | INTEGER | Identificador único — duplicatas removidas via ROW_NUMBER() |
| id_cliente | INTEGER | FK para stg_clientes |
| valor | FLOAT | Valor da transação — registros com nulo removidos |
| tipo | VARCHAR | Tipo padronizado: credito ou debito |
| flag_outlier | BOOLEAN | TRUE quando valor > R$ 100.000 |
| faixa_valor | VARCHAR | Classificação: baixo, medio, alto, muito_alto |

### stg_cartao
| Coluna | Tipo | Descrição |
|---|---|---|
| id_cliente | INTEGER | FK para stg_clientes |
| valor_fatura | FLOAT | Valor da fatura em reais |
| dias_atraso | INTEGER | Bucket original: 0, 5, 10, 30, 60 |
| categoria_atraso | VARCHAR | sem_atraso, atraso_leve, atraso_moderado, atraso_grave, atraso_critico |
| flag_inadimplente | BOOLEAN | TRUE quando dias_atraso > 0 |

---

## Camada Marts

### mart_risco_cliente
Visão consolidada de risco por cliente — join entre clientes, cartão e transações.

| Coluna | Tipo | Descrição |
|---|---|---|
| id_cliente | INTEGER | Identificador único do cliente |
| segmento | VARCHAR | Segmento do cliente |
| segmento_descricao | VARCHAR | Descrição legível do segmento |
| score_credito | INTEGER | Score de crédito |
| valor_fatura | FLOAT | Valor da fatura do cartão |
| dias_atraso | INTEGER | Bucket de atraso |
| categoria_atraso | VARCHAR | Categoria textual do atraso |
| flag_inadimplente | BOOLEAN | TRUE quando inadimplente |
| qtd_transacoes | INTEGER | Total de transações do cliente |
| valor_total | FLOAT | Soma de todas as transações |
| ticket_medio | FLOAT | Média de valor por transação |
| total_credito | FLOAT | Soma das transações de crédito |
| total_debito | FLOAT | Soma das transações de débito |
| nivel_risco | VARCHAR | Classificação de risco: alto, medio, baixo |

### mart_transacoes
Transações enriquecidas com dados de segmento e score do cliente.

| Coluna | Tipo | Descrição |
|---|---|---|
| id_transacao | INTEGER | Identificador único da transação |
| id_cliente | INTEGER | FK para mart_risco_cliente |
| segmento | VARCHAR | Segmento do cliente |
| segmento_descricao | VARCHAR | Descrição legível do segmento |
| score_credito | INTEGER | Score de crédito do cliente |
| valor | FLOAT | Valor da transação em reais |
| tipo | VARCHAR | credito ou debito |
| faixa_valor | VARCHAR | baixo, medio, alto, muito_alto |
| flag_outlier | BOOLEAN | TRUE quando valor > R$ 100.000 |

### mart_inadimplencia
Inadimplência agregada por segmento — base principal do dashboard.

| Coluna | Tipo | Descrição |
|---|---|---|
| segmento | VARCHAR | Segmento do cliente |
| segmento_descricao | VARCHAR | Descrição legível do segmento |
| total_clientes | INTEGER | Total de clientes no segmento |
| total_inadimplentes | INTEGER | Clientes com dias_atraso > 0 |
| pct_inadimplencia | FLOAT | Percentual de inadimplentes no segmento |
| score_medio | FLOAT | Score médio de crédito do segmento |
| atraso_medio_dias | FLOAT | Média de dias de atraso no segmento |
| exposicao_total | FLOAT | Soma total das faturas do segmento |
| exposicao_inadimplente | FLOAT | Soma das faturas de clientes inadimplentes |
| clientes_risco_alto | INTEGER | Clientes classificados como risco alto |
| clientes_risco_medio | INTEGER | Clientes classificados como risco medio |
| clientes_risco_baixo | INTEGER | Clientes classificados como risco baixo |

---

## Regras de Negócio

### Classificação de nível de risco

score < 500 AND dias_atraso >= 30  →  alto
score < 600 AND dias_atraso >= 10  →  medio
demais casos                        →  baixo

### Faixa de valor de transação
valor <= 1.000    →  baixo
valor <= 5.000    →  medio
valor <= 20.000   →  alto
valor > 20.000    →  muito_alto

### Outlier de transação
valor > 100.000  →  flag_outlier = TRUE

