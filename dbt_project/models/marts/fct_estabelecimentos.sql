with estabelecimentos as (
    select * from {{ ref('stg_estabelecimentos') }}
),
final as (
    select
        cnpj,
        cnpj_basico,
        case identificador_matriz_filial
            when 1 then 'Matriz'
            when 2 then 'Filial'
            else 'Desconhecido'
        end as tipo_estabelecimento,
        nome_fantasia,
        situacao_cadastral,
        data_inicio_atividade as data_abertura,
        uf,
        cnae_fiscal_principal as cnae_principal_codigo,
        case cnae_fiscal_principal
            when '6201501' then 'Desenvolvimento de Software'
            when '6202300' then 'Desenvolvimento de Software'
            when '6203100' then 'Desenvolvimento e Licenciamento de Software'
            when '6204000' then 'Consultoria em TI'
            when '6209100' then 'Suporte e Serviços de TI'
            when '4711302' then 'Supermercados'
            when '5611201' then 'Restaurantes e Alimentação'
            when '4781400' then 'Comércio de Vestuário'
            else 'Outros Setores (' || coalesce(cnae_fiscal_principal, 'N/A') || ')'
        end as cnae_principal_descricao,
        date_diff('year', data_inicio_atividade, current_date) as tempo_vida_anos
    from estabelecimentos
)
select * from final
