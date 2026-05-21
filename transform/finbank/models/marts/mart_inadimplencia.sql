-- mart_inadimplencia.sql
-- Análise de inadimplência agregada por segmento.
-- Insight principal: qual segmento tem maior risco de perda?

with risco as (

    select * from {{ ref('mart_risco_cliente') }}

),

final as (

    select
        segmento,
        segmento_descricao,

        count(*)                                        as total_clientes,
        sum(case when flag_inadimplente
            then 1 else 0 end)                          as total_inadimplentes,

        round(
            sum(case when flag_inadimplente
                then 1 else 0 end) * 100.0
            / count(*), 2
        )                                               as pct_inadimplencia,

        round(avg(score_credito), 2)                    as score_medio,
        round(avg(dias_atraso), 2)                      as atraso_medio_dias,
        round(sum(valor_fatura), 2)                     as exposicao_total,

        round(
            sum(case when flag_inadimplente
                then valor_fatura else 0 end), 2
        )                                               as exposicao_inadimplente,

        sum(case when nivel_risco = 'alto'
            then 1 else 0 end)                          as clientes_risco_alto,
        sum(case when nivel_risco = 'medio'
            then 1 else 0 end)                          as clientes_risco_medio,
        sum(case when nivel_risco = 'baixo'
            then 1 else 0 end)                          as clientes_risco_baixo

    from risco
    group by segmento, segmento_descricao
    order by pct_inadimplencia desc

)

select * from final