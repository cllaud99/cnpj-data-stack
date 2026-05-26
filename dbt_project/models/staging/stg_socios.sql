with source as (
    select * from {{ source('raw_source', 'raw_socios') }}
),
cleaned as (
    select
        trim(cnpj_basico) as cnpj_basico,
        identificador_socio,
        coalesce(trim(nome_socio), 'NÃO INFORMADO') as nome_socio,
        coalesce(trim(cnpj_cpf_socio), '***MASCARADO***') as cnpj_cpf_socio,
        qualificacao_socio
    from source
)
select * from cleaned
