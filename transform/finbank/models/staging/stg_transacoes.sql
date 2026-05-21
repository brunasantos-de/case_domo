with source as (

    select * from raw.transacoes

),

sem_nulos as (

    select * from source
    where valor is not null
      and id_transacao is not null
      and id_cliente is not null

),

sem_duplicatas as (

    select *
    from (
        select *,
            row_number() over (
                partition by id_transacao
                order by id_transacao
            ) as rn
        from sem_nulos
    )
    where rn = 1

),

final as (

    select
        id_transacao,
        id_cliente,
        valor,
        lower(trim(tipo))          as tipo,
        valor > 100000             as flag_outlier,

        case
            when valor <= 1000    then 'baixo'
            when valor <= 5000    then 'medio'
            when valor <= 20000   then 'alto'
            else                       'muito_alto'
        end                        as faixa_valor

    from sem_duplicatas

)

select * from final