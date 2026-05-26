with fct_est as (
    select * from {{ ref('fct_estabelecimentos') }}
),
dim_emp as (
    select * from {{ ref('dim_empresas') }}
),
final as (
    select
        date_part('year', f.data_abertura) as ano_abertura,
        f.uf,
        f.cnae_principal_descricao,
        count(*) as total_aberturas,
        avg(coalesce(e.capital_social, 0.00)) as capital_social_medio
    from fct_est f
    left join dim_emp e on f.cnpj_basico = e.cnpj_basico
    where f.data_abertura is not null
    group by 1, 2, 3
)
select * from final
