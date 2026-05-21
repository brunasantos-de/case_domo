with transacoes as (

    select * from {{ ref('stg_transacoes') }}

),

clientes as (

    select * from {{ ref('stg_clientes') }}

),

final as (

    select
        t.id_transacao,
        t.id_cliente,
        c.segmento,
        c.segmento_descricao,
        c.score_credito,
        t.valor,
        t.tipo,
        t.faixa_valor,
        t.flag_outlier

    from transacoes t
    left join clientes c on t.id_cliente = c.id_cliente

)

select * from final