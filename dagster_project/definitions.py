# Placeholders estruturais para a Fase 2 (Migração e Integração com o Dagster v2)
from dagster import Definitions, load_assets_from_modules
from . import assets

all_assets = load_assets_from_modules([assets])

defs = Definitions(
    assets=all_assets,
)
