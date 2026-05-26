with socios as (
    select * from {{ ref('stg_socios') }}
),
final as (
    select
        cnpj_basico,
        case identificador_socio
            when 1 then 'Pessoa Jurídica'
            when 2 then 'Pessoa Física'
            when 3 then 'Estrangeiro'
            else 'Desconhecido'
        end as tipo_socio,
        nome_socio,
        case qualificacao_socio
            when 49 then 'Sócio-Administrador'
            when 10 then 'Diretor'
            when 5 then 'Administrador'
            else 'Outra Qualificação (' || coalesce(qualificacao_socio::varchar, 'N/A') || ')'
        end as cargo_socio
    from socios
)
select * from final
