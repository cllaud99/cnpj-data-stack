-- Query analítica consolidada para o dashboard do Evidence lendo do Data Mart
SELECT
    ano_abertura,
    uf,
    cnae_principal_descricao,
    sum(total_aberturas) as total_aberturas,
    avg(capital_social_medio) as capital_social_medio
FROM main.dm_cnpj_analytics
GROUP BY 1, 2, 3
ORDER BY ano_abertura DESC, total_aberturas DESC
