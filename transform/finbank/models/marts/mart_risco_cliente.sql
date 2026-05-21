-- mart_risco_cliente.sql
-- Visão consolidada de risco por cliente.
-- Join entre clientes, cartao e transacoes agregadas.
-- Usado para análise de inadimplência e score por segmento.

with clientes as (

    select * from {{ ref('stg_clientes') }}

),

cartao as (

    select * from {{ ref('stg_cartao') }}

),

transacoes_resumo as (

    select
        id_cliente,
        count(*)                        as qtd_transacoes,
        sum(valor)                      as valor_total,
        avg(valor)                      as ticket_medio,
        sum(case when tipo = 'credito'
            then valor else 0 end)      as total_credito,
        sum(case when tipo = 'debito'
            then valor else 0 end)      as total_debito
    from {{ ref('stg_transacoes') }}
    group by id_cliente

),

final as (

    select
        c.id_cliente,
        c.segmento,
        c.segmento_descricao,
        c.score_credito,

        ca.valor_fatura,
        ca.dias_atraso,
        ca.categoria_atraso,
        ca.flag_inadimplente,

        coalesce(t.qtd_transacoes, 0)   as qtd_transacoes,
        coalesce(t.valor_total, 0)      as valor_total,
        coalesce(t.ticket_medio, 0)     as ticket_medio,
        coalesce(t.total_credito, 0)    as total_credito,
        coalesce(t.total_debito, 0)     as total_debito,

        case
            when c.score_credito < 500
                and ca.dias_atraso >= 30  then 'alto'
            when c.score_credito < 600
                and ca.dias_atraso >= 10  then 'medio'
            else                               'baixo'
        end as nivel_risco

    from clientes c
    left join cartao ca on c.id_cliente = ca.id_cliente
    left join transacoes_resumo t on c.id_cliente = t.id_cliente

)

select * from final