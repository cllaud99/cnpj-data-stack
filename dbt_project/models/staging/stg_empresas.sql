with source as (
    select * from {{ source('raw_source', 'raw_empresas') }}
),
cleaned as (
    select
        trim(cnpj_basico) as cnpj_basico,
        trim(razao_social) as razao_social,
        natureza_juridica,
        qualificacao_responsavel,
        coalesce(capital_social, 0.00) as capital_social,
        porte_empresa
    from source
    where length(trim(cnpj_basico)) = 8 and trim(cnpj_basico) ~ '^[0-9]+$'
)
select * from cleaned
