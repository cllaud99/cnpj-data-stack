import argparse
import os
import random
import sys
from datetime import datetime, timedelta
import duckdb
from faker import Faker

def parse_args():
    parser = argparse.ArgumentParser(description="Gerador de dados sintéticos de CNPJ para teste de estresse.")
    parser.add_argument("--rows", type=int, default=10000, help="Número aproximado de estabelecimentos a serem gerados.")
    parser.add_argument("--db-path", type=str, default="data/warehouse.duckdb", help="Caminho do banco DuckDB.")
    return parser.parse_args()

def generate_data(num_rows, db_path):
    print(f"Iniciando a geração de ~{num_rows} registros sintéticos no DuckDB: {db_path}")
    
    # Criar diretório do banco se não existir
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    fake = Faker("pt_BR")
    
    # Conectar ao DuckDB
    con = duckdb.connect(db_path)
    
    # Criar tabelas raw
    con.execute("""
        CREATE OR REPLACE TABLE raw_empresas (
            cnpj_basico VARCHAR,
            razao_social VARCHAR,
            natureza_juridica INTEGER,
            qualificacao_responsavel INTEGER,
            capital_social DECIMAL(18,2),
            porte_empresa INTEGER
        );
    """)
    
    con.execute("""
        CREATE OR REPLACE TABLE raw_estabelecimentos (
            cnpj VARCHAR,
            cnpj_basico VARCHAR,
            cnpj_ordem VARCHAR,
            cnpj_dv VARCHAR,
            identificador_matriz_filial INTEGER,
            nome_fantasia VARCHAR,
            situacao_cadastral INTEGER,
            data_situacao_cadastral DATE,
            data_inicio_atividade DATE,
            cnae_fiscal_principal VARCHAR,
            uf VARCHAR,
            municipio INTEGER
        );
    """)
    
    con.execute("""
        CREATE OR REPLACE TABLE raw_socios (
            cnpj_basico VARCHAR,
            identificador_socio INTEGER,
            nome_socio VARCHAR,
            cnpj_cpf_socio VARCHAR,
            qualificacao_socio INTEGER
        );
    """)
    
    # Preparar listas comuns
    ufs = ['AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA', 'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN', 'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO']
    cnaes = ['6201501', '6202300', '6203100', '6204000', '6209100', '4711302', '5611201', '4781400', '1010101']
    naturezas = [2062, 2305, 2135, 2054, 2038]
    portes = [1, 3, 5]
    
    batch_size = 50000
    num_companies = int(num_rows * 0.8)
    
    # Inserir Empresas
    print("Gerando e inserindo Empresas...")
    company_ids = []
    generated_company_ids = set()
    
    # Usar geradores rápidos em lote
    for i in range(0, num_companies, batch_size):
        current_batch_size = min(batch_size, num_companies - i)
        batch_empresas = []
        for _ in range(current_batch_size):
            # CNPJ Básico com 8 caracteres numéricos (único)
            while True:
                cb = f"{random.randint(1, 99999999):08d}"
                if cb not in generated_company_ids:
                    generated_company_ids.add(cb)
                    break
            company_ids.append(cb)
            
            razao = fake.company()
            nat = random.choice(naturezas)
            qual = random.randint(10, 50)
            cap = round(random.uniform(1000.0, 10000000.0), 2)
            porte = random.choice(portes)
            
            batch_empresas.append((cb, razao, nat, qual, cap, porte))
            
        con.executemany("INSERT INTO raw_empresas VALUES (?, ?, ?, ?, ?, ?)", batch_empresas)
        
    print(f"Total de Empresas inseridas: {len(company_ids)}")
    
    # Inserir Estabelecimentos
    print("Gerando e inserindo Estabelecimentos...")
    est_count = 0
    start_date = datetime(1990, 1, 1)
    end_date = datetime(2026, 5, 1)
    date_range_days = (end_date - start_date).days
    generated_cnpjs = set()
    
    for i in range(0, num_rows, batch_size):
        current_batch_size = min(batch_size, num_rows - i)
        batch_est = []
        for _ in range(current_batch_size):
            attempts = 0
            while attempts < 100:
                if not company_ids:
                    cb = f"{random.randint(1, 99999999):08d}"
                else:
                    cb = random.choice(company_ids)
                    
                ordem = f"{random.randint(1, 10):04d}"
                dv = f"{random.randint(0, 99):02d}"
                cnpj_full = cb + ordem + dv
                if cnpj_full not in generated_cnpjs:
                    generated_cnpjs.add(cnpj_full)
                    break
                attempts += 1
                
            matriz_filial = 1 if ordem == "0001" else 2
            fantasia = fake.company_suffix() + " " + fake.first_name()
            sit = random.choice([2, 8]) # 2=Ativa, 8=Baixada
            
            dt_abertura = start_date + timedelta(days=random.randint(0, date_range_days))
            dt_situacao = dt_abertura + timedelta(days=random.randint(0, 365 * 10))
            if dt_situacao > end_date:
                dt_situacao = end_date
                
            cnae = random.choice(cnaes)
            uf = random.choice(ufs)
            mun = random.randint(1000, 9999)
            
            batch_est.append((
                cnpj_full, cb, ordem, dv, matriz_filial, fantasia, sit,
                dt_situacao.strftime("%Y-%m-%d"), dt_abertura.strftime("%Y-%m-%d"),
                cnae, uf, mun
            ))
            est_count += 1
            
        con.executemany("INSERT INTO raw_estabelecimentos VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", batch_est)
        
    print(f"Total de Estabelecimentos inseridos: {est_count}")
    
    # Inserir Sócios
    print("Gerando e inserindo Sócios...")
    socios_count = 0
    num_socios = int(num_companies * 1.2)
    
    for i in range(0, num_socios, batch_size):
        current_batch_size = min(batch_size, num_socios - i)
        batch_soc = []
        for _ in range(current_batch_size):
            if not company_ids:
                cb = f"{random.randint(1, 99999999):08d}"
            else:
                cb = random.choice(company_ids)
                
            id_socio = random.choice([1, 2, 3])
            nome = fake.name()
            cpf_mascarado = f"***{random.randint(100, 999)}.{random.randint(100, 999)}***-**"
            qual = random.choice([49, 10, 5, 15])
            
            batch_soc.append((cb, id_socio, nome, cpf_mascarado, qual))
            socios_count += 1
            
        con.executemany("INSERT INTO raw_socios VALUES (?, ?, ?, ?, ?)", batch_soc)
        
    print(f"Total de Sócios inseridos: {socios_count}")
    
    con.close()
    print("Geração concluída com sucesso!")

if __name__ == "__main__":
    args = parse_args()
    generate_data(args.rows, args.db_path)
