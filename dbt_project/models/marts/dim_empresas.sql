with empresas as (
    select * from {{ ref('stg_empresas') }}
),
estabelecimentos as (
    select * from {{ ref('stg_estabelecimentos') }}
),
filiais_ativas as (
    select
        cnpj_basico,
        count(*) as total_filiais_ativas
    from estabelecimentos
    where situacao_cadastral = 'Ativa'
    group by cnpj_basico
),
final as (
    select
        e.cnpj_basico,
        e.razao_social,
        e.capital_social,
        case e.natureza_juridica
            when 2062 then 'Sociedade Empresária Limitada (LTDA)'
            when 2305 then 'Empresa Individual de Responsabilidade Limitada (EIRELI)'
            when 2135 then 'Empresário Individual'
            when 2054 then 'Sociedade Anônima Fechada'
            when 2038 then 'Sociedade Anônima Aberta'
            else 'Outra Natureza Jurídica (' || coalesce(e.natureza_juridica::varchar, 'N/A') || ')'
        end as natureza_juridica_descricao,
        case e.porte_empresa
            when 1 then 'Microempresa (ME)'
            when 3 then 'Empresa de Pequeno Porte (EPP)'
            when 5 then 'Demais (Média/Grande)'
            else 'Não Informado'
        end as porte_descricao,
        coalesce(f.total_filiais_ativas, 0) as total_filiais_ativas
    from empresas e
    left join filiais_ativas f on e.cnpj_basico = f.cnpj_basico
)
select * from final
