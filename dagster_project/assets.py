# Placeholders estruturais para a Fase 2 (Migração e Integração com o Dagster v2)
from dagster import asset

@asset
def raw_cnpj_data():
    """
    Asset de dados brutos: Ingestão streaming via HTTPFS/Faker para o DW DuckDB.
    """
    pass

@asset(deps=[raw_cnpj_data])
def dim_empresas_asset():
    """
    Asset dimensional: Transformação e limpeza das matrizes de Empresas.
    """
    pass

@asset(deps=[raw_cnpj_data])
def fct_estabelecimentos_asset():
    """
    Asset dimensional: Transformação e cálculo demográfico de filiais.
    """
    pass
