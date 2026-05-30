"""
Agente de Planejamento de Auditoria Interna
Baseado em IIA Princípio 13 e Framework COSO

Uso:
    python main.py

Requisitos:
    1. Copie .env.example para .env
    2. Adicione sua GEMINI_API_KEY (gratuita em aistudio.google.com)
    3. pip install -r requirements.txt
"""

import os
import sys
from pathlib import Path

# Suporte a execução tanto da raiz quanto de dentro do diretório
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.columns import Columns

load_dotenv()
console = Console()


def exibir_banner():
    console.print()
    console.print(Panel(
        Text.assemble(
            ("Agente de Planejamento de Auditoria Interna\n", "bold white"),
            ("─" * 48 + "\n", "dim"),
            ("Baseado em IIA Princípio 13 e Framework COSO\n", "italic cyan"),
            ("Modelo: Google Gemini (Gratuito)", "dim green"),
        ),
        border_style="bold blue",
        padding=(1, 4),
        expand=False,
    ))

    info_items = [
        Panel("[cyan]IIA Princípio 13[/cyan]\nPlanejamento\nBaseado em Risco", expand=True),
        Panel("[cyan]COSO 2013[/cyan]\n5 Componentes\n17 Princípios", expand=True),
        Panel("[cyan]Output[/cyan]\nPlano + Matriz\nde Riscos", expand=True),
    ]
    console.print(Columns(info_items))
    console.print()


def verificar_ambiente() -> str:
    """Verifica e retorna a API key, com mensagens de ajuda se não encontrada."""
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        console.print(Panel(
            "[bold red]GEMINI_API_KEY não encontrada![/bold red]\n\n"
            "Para obter uma chave gratuita:\n"
            "1. Acesse: [link]https://aistudio.google.com/app/apikey[/link]\n"
            "2. Clique em 'Create API Key'\n"
            "3. Copie o arquivo [bold].env.example[/bold] para [bold].env[/bold]\n"
            "4. Cole sua chave no arquivo .env\n\n"
            "[dim]Limite gratuito: 15 req/min, 1M tokens/min (Gemini Flash)[/dim]",
            title="Configuração Necessária",
            border_style="red",
        ))
        sys.exit(1)

    if api_key == "sua_chave_aqui":
        console.print(Panel(
            "[yellow]Configure sua GEMINI_API_KEY no arquivo .env[/yellow]\n"
            "O arquivo .env.example foi criado com instruções.",
            border_style="yellow",
        ))
        sys.exit(1)

    return api_key


def main():
    exibir_banner()
    api_key = verificar_ambiente()

    try:
        from src.agent import AuditAgent
        agente = AuditAgent(api_key=api_key)
        agente.run()
    except ImportError as e:
        console.print(f"[red]Erro de importação: {e}[/red]")
        console.print("[yellow]Execute: pip install -r requirements.txt[/yellow]")
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Agente encerrado pelo usuário.[/yellow]")


if __name__ == "__main__":
    main()
