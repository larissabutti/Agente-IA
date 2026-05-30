"""
Ferramentas do Agente de Auditoria Interna.
Cada função é uma tool que o modelo Gemini pode chamar.
"""

import json
from datetime import date
from .models import (
    SessaoAuditoria, InformacoesOrganizacao, AvaliacaoCOSO,
    RiscoAuditoria, ItemPlanoAuditoria, ProgramaAuditoria,
    ComponenteCOSO, NivelRisco
)

# Estado global da sessão (singleton por execução)
_sessao = SessaoAuditoria()


def get_sessao() -> SessaoAuditoria:
    return _sessao


def registrar_informacoes_organizacao(
    nome: str,
    setor: str,
    porte: str,
    numero_funcionarios: str,
    principais_processos: list,
    objetivos_estrategicos: list,
    partes_interessadas: list
) -> str:
    """
    Registra as informações básicas da organização a ser auditada.
    Use esta ferramenta após coletar as informações organizacionais do usuário.

    Args:
        nome: Nome da organização
        setor: Setor de atuação (ex: financeiro, saúde, varejo)
        porte: Porte da empresa (pequena, média, grande)
        numero_funcionarios: Número aproximado de funcionários
        principais_processos: Lista dos principais processos de negócio
        objetivos_estrategicos: Lista dos objetivos estratégicos do período
        partes_interessadas: Lista das principais partes interessadas

    Returns:
        Confirmação do registro com resumo das informações
    """
    global _sessao
    _sessao.organizacao = InformacoesOrganizacao(
        nome=nome,
        setor=setor,
        porte=porte,
        numero_funcionarios=numero_funcionarios,
        principais_processos=principais_processos,
        objetivos_estrategicos=objetivos_estrategicos,
        partes_interessadas=partes_interessadas,
        ano_auditoria=date.today().year
    )
    _sessao.fase_atual = "coso"

    return (
        f"✅ Informações da organização '{nome}' registradas com sucesso.\n"
        f"Setor: {setor} | Porte: {porte} | Funcionários: {numero_funcionarios}\n"
        f"Processos registrados: {len(principais_processos)}\n"
        f"Objetivos estratégicos: {len(objetivos_estrategicos)}\n"
        f"Próxima etapa: Avaliação dos componentes COSO"
    )


def registrar_avaliacao_coso(
    componente: str,
    pontuacao: int,
    observacoes: str,
    pontos_fracos: list,
    riscos_identificados: list
) -> str:
    """
    Registra a avaliação de um componente do framework COSO (1-5).
    Use após avaliar cada componente com o usuário.

    Args:
        componente: Nome do componente COSO. Valores válidos:
                   "Ambiente de Controle", "Avaliação de Riscos",
                   "Atividades de Controle", "Informação e Comunicação",
                   "Atividades de Monitoramento"
        pontuacao: Pontuação de 1 (muito fraco) a 5 (muito forte)
        observacoes: Observações gerais sobre o componente
        pontos_fracos: Lista de pontos fracos identificados
        riscos_identificados: Lista de riscos identificados neste componente

    Returns:
        Confirmação com análise do componente avaliado
    """
    global _sessao

    try:
        comp_enum = ComponenteCOSO(componente)
    except ValueError:
        return f"❌ Componente inválido: '{componente}'. Use um dos valores válidos."

    avaliacao = AvaliacaoCOSO(
        componente=comp_enum,
        pontuacao=pontuacao,
        observacoes=observacoes,
        pontos_fracos=pontos_fracos,
        riscos_identificados=riscos_identificados
    )

    # Remove avaliação anterior do mesmo componente se existir
    _sessao.avaliacoes_coso = [
        a for a in _sessao.avaliacoes_coso if a.componente != comp_enum
    ]
    _sessao.avaliacoes_coso.append(avaliacao)

    nivel = "Forte" if pontuacao >= 4 else "Moderado" if pontuacao >= 3 else "Fraco"
    componentes_avaliados = len(_sessao.avaliacoes_coso)

    return (
        f"✅ Componente '{componente}' avaliado.\n"
        f"Pontuação: {pontuacao}/5 ({nivel})\n"
        f"Pontos fracos identificados: {len(pontos_fracos)}\n"
        f"Riscos identificados: {len(riscos_identificados)}\n"
        f"Progresso COSO: {componentes_avaliados}/5 componentes avaliados"
    )


def registrar_risco(
    area: str,
    descricao: str,
    probabilidade: int,
    impacto: int,
    controles_existentes: list,
    componente_coso: str = ""
) -> str:
    """
    Registra um risco identificado durante o planejamento de auditoria.
    Calcula automaticamente o nível de risco (Probabilidade × Impacto).

    Args:
        area: Área ou processo relacionado ao risco
        descricao: Descrição detalhada do risco
        probabilidade: Probabilidade de ocorrência (1=Muito baixa, 5=Muito alta)
        impacto: Impacto caso o risco se materialize (1=Muito baixo, 5=Muito alto)
        controles_existentes: Lista de controles atualmente existentes
        componente_coso: Componente COSO relacionado (opcional)

    Returns:
        Confirmação com score e classificação do risco
    """
    global _sessao

    risco_id = f"R{len(_sessao.riscos) + 1:03d}"
    score = probabilidade * impacto

    if score >= 20:
        nivel = NivelRisco.CRITICO
    elif score >= 12:
        nivel = NivelRisco.ALTO
    elif score >= 6:
        nivel = NivelRisco.MEDIO
    else:
        nivel = NivelRisco.BAIXO

    comp = None
    if componente_coso:
        try:
            comp = ComponenteCOSO(componente_coso)
        except ValueError:
            pass

    risco = RiscoAuditoria(
        id=risco_id,
        area=area,
        descricao=descricao,
        probabilidade=probabilidade,
        impacto=impacto,
        nivel=nivel,
        controles_existentes=controles_existentes,
        componente_coso=comp,
        prioridade=score
    )

    _sessao.riscos.append(risco)

    return (
        f"✅ Risco {risco_id} registrado.\n"
        f"Área: {area}\n"
        f"Score: {probabilidade} × {impacto} = {score} → {nivel.value}\n"
        f"Total de riscos mapeados: {len(_sessao.riscos)}"
    )


def obter_matriz_riscos() -> str:
    """
    Retorna a matriz de riscos consolidada, ordenada por prioridade.
    Use para apresentar ao usuário o resumo dos riscos mapeados.

    Returns:
        Tabela com todos os riscos mapeados e suas classificações
    """
    if not _sessao.riscos:
        return "Nenhum risco registrado ainda."

    riscos_ordenados = sorted(_sessao.riscos, key=lambda r: r.prioridade, reverse=True)

    linhas = ["📊 MATRIZ DE RISCOS\n"]
    linhas.append(f"{'ID':<6} {'Área':<25} {'Nível':<12} {'P':<4} {'I':<4} {'Score':<6}")
    linhas.append("-" * 60)

    por_nivel = {NivelRisco.CRITICO: 0, NivelRisco.ALTO: 0,
                 NivelRisco.MEDIO: 0, NivelRisco.BAIXO: 0}

    for r in riscos_ordenados:
        por_nivel[r.nivel] += 1
        linhas.append(
            f"{r.id:<6} {r.area[:24]:<25} {r.nivel.value:<12} "
            f"{r.probabilidade:<4} {r.impacto:<4} {r.prioridade:<6}"
        )

    linhas.append("\nResumo por nível:")
    for nivel, qtd in por_nivel.items():
        linhas.append(f"  {nivel.value}: {qtd} risco(s)")

    return "\n".join(linhas)


def gerar_plano_auditoria(itens_plano: list) -> str:
    """
    Gera e registra o Plano de Auditoria Interna baseado em risco (IIA Princípio 13).
    Cada item representa uma auditoria planejada.

    Args:
        itens_plano: Lista de dicionários com os campos de cada item do plano:
            - area: Área a ser auditada
            - objetivo: Objetivo da auditoria
            - escopo: Escopo definido
            - risco_associado: Risco que justifica a auditoria
            - nivel_risco: Nível de risco (Crítico/Alto/Médio/Baixo)
            - recursos_estimados: Recursos humanos e horas estimadas
            - periodo_execucao: Período planejado (ex: "Q1 2025", "Jan-Mar 2025")
            - responsavel: Auditor responsável
            - prioridade: Ordem de prioridade (1=mais urgente)

    Returns:
        Confirmação com resumo do plano gerado
    """
    global _sessao

    _sessao.plano_auditoria = []
    for i, item_dict in enumerate(itens_plano, 1):
        try:
            nivel = NivelRisco(item_dict.get("nivel_risco", "Médio"))
        except ValueError:
            nivel = NivelRisco.MEDIO

        item = ItemPlanoAuditoria(
            area=item_dict.get("area", ""),
            objetivo=item_dict.get("objetivo", ""),
            escopo=item_dict.get("escopo", ""),
            risco_associado=item_dict.get("risco_associado", ""),
            nivel_risco=nivel,
            recursos_estimados=item_dict.get("recursos_estimados", ""),
            periodo_execucao=item_dict.get("periodo_execucao", ""),
            responsavel=item_dict.get("responsavel", ""),
            prioridade=item_dict.get("prioridade", i)
        )
        _sessao.plano_auditoria.append(item)

    _sessao.fase_atual = "programas"

    criticos = sum(1 for i in _sessao.plano_auditoria if i.nivel_risco == NivelRisco.CRITICO)
    altos = sum(1 for i in _sessao.plano_auditoria if i.nivel_risco == NivelRisco.ALTO)

    return (
        f"✅ Plano de Auditoria Interna gerado com {len(_sessao.plano_auditoria)} auditorias planejadas.\n"
        f"Risco Crítico: {criticos} | Risco Alto: {altos}\n"
        f"Alinhado ao IIA Princípio 13 (Planejamento Baseado em Risco)"
    )


def gerar_programa_auditoria(
    area: str,
    objetivo: str,
    procedimentos: list,
    evidencias_necessarias: list,
    criterios_avaliacao: list,
    responsavel: str,
    horas_estimadas: int
) -> str:
    """
    Gera um Programa de Auditoria detalhado para uma área específica.
    Use para as áreas de maior risco (Crítico e Alto).

    Args:
        area: Área ou processo a ser auditado
        objetivo: Objetivo específico do programa de auditoria
        procedimentos: Lista de procedimentos e testes a executar
        evidencias_necessarias: Lista de documentos/evidências a coletar
        criterios_avaliacao: Lista de critérios para avaliar os controles
        responsavel: Auditor responsável pelo programa
        horas_estimadas: Estimativa de horas para execução

    Returns:
        Confirmação com resumo do programa gerado
    """
    global _sessao

    programa = ProgramaAuditoria(
        area=area,
        objetivo=objetivo,
        procedimentos=procedimentos,
        evidencias_necessarias=evidencias_necessarias,
        criterios_avaliacao=criterios_avaliacao,
        responsavel=responsavel,
        horas_estimadas=horas_estimadas
    )

    _sessao.programas_auditoria.append(programa)

    return (
        f"✅ Programa de Auditoria criado para '{area}'.\n"
        f"Procedimentos definidos: {len(procedimentos)}\n"
        f"Evidências mapeadas: {len(evidencias_necessarias)}\n"
        f"Horas estimadas: {horas_estimadas}h\n"
        f"Total de programas: {len(_sessao.programas_auditoria)}"
    )


def salvar_relatorio_final(nome_arquivo: str = "") -> str:
    """
    Consolida toda a sessão de planejamento e salva o relatório final em Markdown.
    Gera um documento profissional completo com todos os resultados.

    Args:
        nome_arquivo: Nome do arquivo a salvar (sem extensão). Se vazio, usa a data atual.

    Returns:
        Caminho do arquivo salvo e resumo do relatório
    """
    import os

    if not nome_arquivo:
        org = _sessao.organizacao.nome.replace(" ", "_") or "Auditoria"
        nome_arquivo = f"Plano_Auditoria_{org}_{date.today().strftime('%Y%m%d')}"

    # Remove caracteres inválidos para nome de arquivo
    nome_arquivo = "".join(c for c in nome_arquivo if c.isalnum() or c in "_-")

    os.makedirs("reports", exist_ok=True)
    caminho = f"reports/{nome_arquivo}.md"

    org = _sessao.organizacao
    conteudo = _gerar_markdown_relatorio(org, _sessao)

    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)

    _sessao.concluida = True
    _sessao.fase_atual = "concluido"

    return (
        f"✅ Relatório Final de Planejamento salvo em: {caminho}\n"
        f"Organização: {org.nome}\n"
        f"Riscos mapeados: {len(_sessao.riscos)}\n"
        f"Auditorias planejadas: {len(_sessao.plano_auditoria)}\n"
        f"Programas de auditoria: {len(_sessao.programas_auditoria)}\n"
        f"Arquivo pronto para uso no VS Code ou qualquer editor Markdown."
    )


def _gerar_markdown_relatorio(org: InformacoesOrganizacao, sessao: SessaoAuditoria) -> str:
    hoje = date.today().strftime("%d/%m/%Y")
    linhas = []

    linhas.append(f"# Plano de Auditoria Interna — {org.nome}")
    linhas.append(f"\n**Exercício:** {org.ano_auditoria}  ")
    linhas.append(f"**Data de elaboração:** {hoje}  ")
    linhas.append(f"**Metodologia:** IIA Princípio 13 + Framework COSO 2013\n")

    linhas.append("---\n")
    linhas.append("## 1. Informações Organizacionais\n")
    linhas.append(f"| Campo | Informação |")
    linhas.append(f"|---|---|")
    linhas.append(f"| Organização | {org.nome} |")
    linhas.append(f"| Setor | {org.setor} |")
    linhas.append(f"| Porte | {org.porte} |")
    linhas.append(f"| Funcionários | {org.numero_funcionarios} |")

    if org.principais_processos:
        linhas.append("\n**Principais Processos:**")
        for p in org.principais_processos:
            linhas.append(f"- {p}")

    if org.objetivos_estrategicos:
        linhas.append("\n**Objetivos Estratégicos:**")
        for o in org.objetivos_estrategicos:
            linhas.append(f"- {o}")

    if org.partes_interessadas:
        linhas.append("\n**Partes Interessadas:**")
        for p in org.partes_interessadas:
            linhas.append(f"- {p}")

    linhas.append("\n---\n")
    linhas.append("## 2. Avaliação COSO — Ambiente de Controle Interno\n")

    if sessao.avaliacoes_coso:
        linhas.append("| Componente | Pontuação | Nível |")
        linhas.append("|---|---|---|")
        for av in sessao.avaliacoes_coso:
            nivel = "🟢 Forte" if av.pontuacao >= 4 else "🟡 Moderado" if av.pontuacao >= 3 else "🔴 Fraco"
            linhas.append(f"| {av.componente.value} | {av.pontuacao}/5 | {nivel} |")

        for av in sessao.avaliacoes_coso:
            linhas.append(f"\n### 2.{list(ComponenteCOSO).index(av.componente) + 1}. {av.componente.value}")
            if av.observacoes:
                linhas.append(f"\n{av.observacoes}")
            if av.pontos_fracos:
                linhas.append("\n**Pontos Fracos Identificados:**")
                for pf in av.pontos_fracos:
                    linhas.append(f"- {pf}")
            if av.riscos_identificados:
                linhas.append("\n**Riscos Identificados:**")
                for r in av.riscos_identificados:
                    linhas.append(f"- {r}")
    else:
        linhas.append("*Avaliação COSO não realizada.*")

    linhas.append("\n---\n")
    linhas.append("## 3. Matriz de Riscos\n")

    if sessao.riscos:
        riscos_ord = sorted(sessao.riscos, key=lambda r: r.prioridade, reverse=True)
        linhas.append("| ID | Área | Descrição | P | I | Score | Nível |")
        linhas.append("|---|---|---|---|---|---|---|")

        EMOJI_NIVEL = {
            NivelRisco.CRITICO: "🔴",
            NivelRisco.ALTO: "🟠",
            NivelRisco.MEDIO: "🟡",
            NivelRisco.BAIXO: "🟢",
        }

        for r in riscos_ord:
            emoji = EMOJI_NIVEL.get(r.nivel, "")
            linhas.append(
                f"| {r.id} | {r.area} | {r.descricao[:60]} | "
                f"{r.probabilidade} | {r.impacto} | {r.prioridade} | {emoji} {r.nivel.value} |"
            )

        linhas.append("\n**Legenda:** P = Probabilidade | I = Impacto | Score = P × I")
        linhas.append("\n**Classificação:** 🔴 Crítico (≥20) | 🟠 Alto (12-19) | 🟡 Médio (6-11) | 🟢 Baixo (1-5)")
    else:
        linhas.append("*Nenhum risco mapeado.*")

    linhas.append("\n---\n")
    linhas.append("## 4. Plano de Auditoria Interna\n")
    linhas.append("> *Elaborado conforme IIA Princípio 13 — Planejamento Baseado em Risco*\n")

    if sessao.plano_auditoria:
        plano_ord = sorted(sessao.plano_auditoria, key=lambda i: i.prioridade)
        for i, item in enumerate(plano_ord, 1):
            emoji_nivel = {"Crítico": "🔴", "Alto": "🟠", "Médio": "🟡", "Baixo": "🟢"}
            emoji = emoji_nivel.get(item.nivel_risco.value, "")
            linhas.append(f"### 4.{i}. {item.area} {emoji} {item.nivel_risco.value}")
            linhas.append(f"\n**Objetivo:** {item.objetivo}")
            linhas.append(f"\n**Escopo:** {item.escopo}")
            linhas.append(f"\n**Risco Associado:** {item.risco_associado}")
            linhas.append(f"\n**Período:** {item.periodo_execucao}")
            linhas.append(f"\n**Recursos:** {item.recursos_estimados}")
            linhas.append(f"\n**Responsável:** {item.responsavel}\n")
    else:
        linhas.append("*Plano de auditoria não gerado.*")

    if sessao.programas_auditoria:
        linhas.append("\n---\n")
        linhas.append("## 5. Programas de Auditoria\n")

        for i, prog in enumerate(sessao.programas_auditoria, 1):
            linhas.append(f"### 5.{i}. Programa — {prog.area}")
            linhas.append(f"\n**Objetivo:** {prog.objetivo}")
            linhas.append(f"\n**Responsável:** {prog.responsavel} | **Horas estimadas:** {prog.horas_estimadas}h")

            if prog.procedimentos:
                linhas.append("\n**Procedimentos de Auditoria:**")
                for j, proc in enumerate(prog.procedimentos, 1):
                    linhas.append(f"{j}. {proc}")

            if prog.evidencias_necessarias:
                linhas.append("\n**Evidências a Coletar:**")
                for ev in prog.evidencias_necessarias:
                    linhas.append(f"- {ev}")

            if prog.criterios_avaliacao:
                linhas.append("\n**Critérios de Avaliação:**")
                for cr in prog.criterios_avaliacao:
                    linhas.append(f"- {cr}")
            linhas.append("")

    linhas.append("\n---\n")
    linhas.append("## 6. Declaração de Conformidade\n")
    linhas.append(
        "Este Plano de Auditoria Interna foi elaborado em conformidade com:\n\n"
        "- **IIA – Princípio 13**: O líder de auditoria interna deve estabelecer um plano "
        "baseado em risco para determinar as prioridades da atividade de auditoria interna, "
        "alinhado aos objetivos da organização.\n"
        "- **Framework COSO 2013**: Os cinco componentes do controle interno foram avaliados "
        "(Ambiente de Controle, Avaliação de Riscos, Atividades de Controle, Informação e "
        "Comunicação, e Atividades de Monitoramento).\n"
        "- **Normas Internacionais para a Prática Profissional de Auditoria Interna (IPPF)**.\n"
    )

    linhas.append(f"\n---\n*Documento gerado automaticamente pelo Agente de Planejamento de Auditoria Interna — {hoje}*")

    return "\n".join(linhas)
