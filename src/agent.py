"""
Agente de Planejamento de Auditoria Interna
Baseado em IIA Princípio 13 e Framework COSO
Utiliza Google Gemini (modelo gratuito) com Function Calling
"""

import os
import time
from typing import Any
import google.generativeai as genai
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.text import Text
from rich.rule import Rule
from rich.spinner import Spinner
from rich.live import Live

from .prompts import SYSTEM_PROMPT
from .tools import (
    registrar_informacoes_organizacao,
    registrar_avaliacao_coso,
    registrar_risco,
    obter_matriz_riscos,
    gerar_plano_auditoria,
    gerar_programa_auditoria,
    salvar_relatorio_final,
    get_sessao,
)

console = Console()

TOOLS_DISPONIVEIS = [
    registrar_informacoes_organizacao,
    registrar_avaliacao_coso,
    registrar_risco,
    obter_matriz_riscos,
    gerar_plano_auditoria,
    gerar_programa_auditoria,
    salvar_relatorio_final,
]

COMANDOS_HELP = """
**Comandos disponíveis:**
- `/sair` ou `/quit`  — Encerra o agente
- `/status`           — Mostra o progresso da sessão
- `/matriz`           — Exibe a matriz de riscos atual
- `/salvar`           — Salva o relatório parcial/final
- `/ajuda`            — Mostra esta mensagem
"""


class AuditAgent:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)

        model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

        self.model = genai.GenerativeModel(
            model_name=model_name,
            tools=TOOLS_DISPONIVEIS,
            system_instruction=SYSTEM_PROMPT,
        )

        self.chat = self.model.start_chat(enable_automatic_function_calling=True)
        self.model_name = model_name

    def _exibir_resposta(self, texto: str) -> None:
        """Renderiza a resposta do agente com formatação Markdown."""
        console.print()
        console.print(Panel(
            Markdown(texto),
            title="[bold blue]Agente de Auditoria[/bold blue]",
            border_style="blue",
            padding=(1, 2),
        ))
        console.print()

    def _exibir_status(self) -> None:
        """Mostra o progresso atual da sessão de planejamento."""
        sessao = get_sessao()
        org = sessao.organizacao

        fase_label = {
            "inicio": "Início",
            "coso": "Avaliação COSO",
            "riscos": "Mapeamento de Riscos",
            "plano": "Elaboração do Plano",
            "programas": "Programas de Auditoria",
            "relatorio": "Relatório Final",
            "concluido": "Concluído ✓",
        }.get(sessao.fase_atual, sessao.fase_atual)

        status_texto = (
            f"**Organização:** {org.nome or 'Não informada'}\n"
            f"**Fase atual:** {fase_label}\n"
            f"**Componentes COSO avaliados:** {len(sessao.avaliacoes_coso)}/5\n"
            f"**Riscos mapeados:** {len(sessao.riscos)}\n"
            f"**Auditorias no plano:** {len(sessao.plano_auditoria)}\n"
            f"**Programas gerados:** {len(sessao.programas_auditoria)}\n"
            f"**Modelo:** {self.model_name}"
        )

        console.print(Panel(
            Markdown(status_texto),
            title="[bold green]Status da Sessão[/bold green]",
            border_style="green",
        ))

    def _processar_comando(self, entrada: str) -> bool:
        """
        Processa comandos internos do usuário.
        Retorna True se o loop deve continuar, False se deve encerrar.
        """
        cmd = entrada.strip().lower()

        if cmd in ("/sair", "/quit", "/exit"):
            console.print(Panel(
                "[bold]Sessão encerrada.[/bold]\nO relatório parcial pode ser salvo com /salvar.",
                border_style="yellow"
            ))
            return False

        if cmd == "/status":
            self._exibir_status()
            return True

        if cmd == "/matriz":
            resultado = obter_matriz_riscos()
            console.print(Panel(resultado, title="Matriz de Riscos", border_style="yellow"))
            return True

        if cmd == "/salvar":
            resultado = salvar_relatorio_final()
            console.print(Panel(resultado, title="Relatório Salvo", border_style="green"))
            return True

        if cmd in ("/ajuda", "/help"):
            console.print(Panel(Markdown(COMANDOS_HELP), title="Ajuda", border_style="cyan"))
            return True

        return None  # Não era um comando

    def _enviar_mensagem(self, mensagem: str) -> str:
        """Envia mensagem ao modelo e retorna a resposta com retry em rate limit."""
        max_tentativas = 4
        espera = 2

        for tentativa in range(max_tentativas):
            try:
                with Live(
                    Spinner("dots", text="[dim]Processando...[/dim]"),
                    console=console,
                    refresh_per_second=10,
                    transient=True,
                ):
                    resposta = self.chat.send_message(mensagem)

                return resposta.text

            except Exception as e:
                erro_str = str(e).lower()
                if "quota" in erro_str or "rate" in erro_str or "429" in erro_str:
                    if tentativa < max_tentativas - 1:
                        console.print(
                            f"[yellow]Rate limit atingido. Aguardando {espera}s...[/yellow]"
                        )
                        time.sleep(espera)
                        espera *= 2
                        continue
                console.print(f"[bold red]Erro ao comunicar com o modelo: {e}[/bold red]")
                return "Desculpe, ocorreu um erro. Por favor, tente novamente."

        return "Limite de tentativas atingido. Verifique sua cota da API."

    def run(self) -> None:
        """Loop principal do agente."""
        console.print(Rule("[bold blue]Iniciando Sessão de Planejamento[/bold blue]"))
        console.print(
            f"[dim]Modelo: {self.model_name} | Digite /ajuda para ver os comandos[/dim]\n"
        )

        # Mensagem inicial do agente
        resposta_inicial = self._enviar_mensagem(
            "Inicie a sessão de planejamento de auditoria interna. "
            "Apresente-se, explique o processo que seguiremos (IIA Princípio 13 e COSO) "
            "e faça a primeira pergunta para começar o levantamento organizacional."
        )
        self._exibir_resposta(resposta_inicial)

        # Loop de conversa
        while True:
            try:
                console.print("[bold cyan]Você:[/bold cyan] ", end="")
                entrada = input().strip()
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Sessão interrompida pelo usuário.[/yellow]")
                break

            if not entrada:
                continue

            # Verifica se é um comando interno
            resultado_cmd = self._processar_comando(entrada)
            if resultado_cmd is False:
                break
            if resultado_cmd is True:
                continue

            # Envia para o modelo
            resposta = self._enviar_mensagem(entrada)
            self._exibir_resposta(resposta)

            # Verifica se a sessão foi concluída
            sessao = get_sessao()
            if sessao.concluida:
                console.print(Rule("[bold green]Planejamento Concluído[/bold green]"))
                console.print(
                    "[green]O relatório final foi salvo na pasta 'reports/'.[/green]\n"
                    "[dim]Você pode abri-lo no VS Code com suporte a Markdown Preview.[/dim]"
                )
                break
