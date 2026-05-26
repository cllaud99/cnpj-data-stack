#!/usr/bin/env python
import argparse
import os
import sys
import subprocess

try:
    import dotenv
    dotenv.load_dotenv()
except ImportError:
    pass

def run_command(command, cwd=None, description=""):
    print(f"\n🚀 {description}...")
    print(f"Executing: {' '.join(command)}")
    try:
        subprocess.run(command, cwd=cwd, check=True)
        print(f"✅ {description} concluído com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao executar {description}: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="CLI Mestre de Automação - CNPJ Data Stack")
    parser.add_argument("--seed", action="store_true", help="Gera dados sintéticos no DuckDB")
    parser.add_argument("--rows", type=int, default=10000, help="Quantidade de linhas sintéticas para gerar")
    parser.add_argument("--dbt-run", action="store_true", help="Executa as transformações dbt")
    parser.add_argument("--dbt-test", action="store_true", help="Executa os testes de qualidade dbt")
    parser.add_argument("--elementary", action="store_true", help="Gera o relatório de observabilidade Elementary")
    parser.add_argument("--evidence", action="store_true", help="Compila o dashboard Evidence.dev")
    parser.add_argument("--all", action="store_true", help="Executa todo o pipeline sequencialmente")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    if args.all or args.seed:
        success = run_command(
            ["python", "bootstrap/seed_data.py", "--rows", str(args.rows)],
            description="Geração de Dados Sintéticos (Faker)"
        )
        if not success:
            sys.exit(1)

    if args.all or args.dbt_run:
        success = run_command(
            ["dbt", "run", "--project-dir", "dbt_project", "--profiles-dir", "dbt_project", "--select", "cnpj_analytics"],
            description="Transformação de Dados (dbt Run)"
        )
        if not success:
            sys.exit(1)

        success = run_command(
            ["dbt", "run", "--project-dir", "dbt_project", "--profiles-dir", "dbt_project", "--select", "elementary"],
            description="Criação de Tabelas de Observabilidade (dbt Run Elementary)"
        )
        if not success:
            sys.exit(1)

    if args.all or args.dbt_test:
        success = run_command(
            ["dbt", "test", "--project-dir", "dbt_project", "--profiles-dir", "dbt_project", "--select", "cnpj_analytics"],
            description="Testes de Qualidade (dbt Test)"
        )
        if not success:
            sys.exit(1)

    if args.all or args.elementary:
        run_command(
            ["edr", "monitor", "report", "--project-dir", "dbt_project", "--profiles-dir", "dbt_project", "--file-path", "data/observability_report.html"],
            description="Observabilidade Operacional (Elementary)"
        )

    if args.all or args.evidence:
        if os.path.exists("evidence_project"):
            success = run_command(
                ["npm", "run", "sources"], cwd="evidence_project",
                description="Evidence - Sincronização de Fontes"
            )
            if success:
                run_command(
                    ["npm", "run", "build"], cwd="evidence_project",
                    description="Evidence - Compilação do Site Estático"
                )
        else:
            print("⚠️ Diretório evidence_project não localizado. Pulando build.")

    print("\n🎉 Execução concluída!")

if __name__ == "__main__":
    main()
