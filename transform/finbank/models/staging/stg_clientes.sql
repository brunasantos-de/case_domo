with source as (

    select * from raw.clientes

),

renamed as (

    select
        id_cliente,
        lower(trim(segmento))  as segmento,
        score_credito,

        case lower(trim(segmento))
            when 'pj'         then 'Pessoa Juridica'
            when 'varejo'     then 'Varejo'
            when 'alta_renda' then 'Alta Renda'
            else 'Desconhecido'
        end as segmento_descricao

    from source
    where id_cliente is not null

)

select * from renamed