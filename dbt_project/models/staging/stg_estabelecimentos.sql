with source as (
    select * from {{ source('raw_source', 'raw_estabelecimentos') }}
),
cleaned as (
    select
        concat(trim(cnpj_basico), trim(cnpj_ordem), trim(cnpj_dv)) as cnpj,
        trim(cnpj_basico) as cnpj_basico,
        trim(cnpj_ordem) as cnpj_ordem,
        trim(cnpj_dv) as cnpj_dv,
        identificador_matriz_filial,
        trim(nome_fantasia) as nome_fantasia,
        case situacao_cadastral
            when 2 then 'Ativa'
            when 8 then 'Baixada'
            else 'Outra'
        end as situacao_cadastral,
        data_situacao_cadastral,
        data_inicio_atividade,
        trim(cnae_fiscal_principal) as cnae_fiscal_principal,
        upper(trim(uf)) as uf,
        municipio
    from source
    where length(concat(trim(cnpj_basico), trim(cnpj_ordem), trim(cnpj_dv))) = 14
)
select * from cleaned
