with fct_est as (
    select * from {{ ref('fct_estabelecimentos') }}
),
dim_emp as (
    select * from {{ ref('dim_empresas') }}
),
dim_soc as (
    select * from {{ ref('dim_socios') }}
),
joined as (
    select
        f.cnpj,
        f.tipo_estabelecimento,
        f.uf,
        f.cnae_principal_descricao,
        f.data_abertura,
        e.razao_social,
        e.capital_social,
        s.nome_socio,
        s.cargo_socio
    from fct_est f
    inner join dim_emp e on f.cnpj_basico = e.cnpj_basico
    left join dim_soc s on e.cnpj_basico = s.cnpj_basico
),
windowed as (
    select
        *,
        row_number() over (
            partition by uf, cnae_principal_descricao
            order by capital_social desc, data_abertura asc
        ) as rank_capital_por_setor_uf,
        rank() over (
            partition by uf
            order by capital_social desc
        ) as rank_capital_uf,
        sum(capital_social) over (
            partition by uf, cnae_principal_descricao
        ) as capital_social_total_setor_uf,
        avg(capital_social) over (
            partition by uf
        ) as capital_social_medio_uf
    from joined
)
select * from windowed
