with source as (

    select * from raw.cartao

),

final as (

    select
        id_cliente,
        valor_fatura,
        dias_atraso,

        case dias_atraso
            when 0  then 'sem_atraso'
            when 5  then 'atraso_leve'
            when 10 then 'atraso_moderado'
            when 30 then 'atraso_grave'
            when 60 then 'atraso_critico'
            else         'desconhecido'
        end as categoria_atraso,

        dias_atraso > 0 as flag_inadimplente

    from source

)

select * from final