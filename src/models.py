from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from enum import Enum


class NivelRisco(str, Enum):
    CRITICO = "Crítico"
    ALTO = "Alto"
    MEDIO = "Médio"
    BAIXO = "Baixo"


class ComponenteCOSO(str, Enum):
    AMBIENTE_CONTROLE = "Ambiente de Controle"
    AVALIACAO_RISCOS = "Avaliação de Riscos"
    ATIVIDADES_CONTROLE = "Atividades de Controle"
    INFORMACAO_COMUNICACAO = "Informação e Comunicação"
    MONITORAMENTO = "Atividades de Monitoramento"


class InformacoesOrganizacao(BaseModel):
    nome: str = ""
    setor: str = ""
    porte: str = ""
    numero_funcionarios: str = ""
    principais_processos: list[str] = Field(default_factory=list)
    objetivos_estrategicos: list[str] = Field(default_factory=list)
    partes_interessadas: list[str] = Field(default_factory=list)
    ano_auditoria: int = Field(default_factory=lambda: date.today().year)


class AvaliacaoCOSO(BaseModel):
    componente: ComponenteCOSO
    pontuacao: int = Field(ge=1, le=5, description="1=Muito fraco, 5=Muito forte")
    observacoes: str = ""
    pontos_fracos: list[str] = Field(default_factory=list)
    riscos_identificados: list[str] = Field(default_factory=list)


class RiscoAuditoria(BaseModel):
    id: str = ""
    area: str = ""
    descricao: str = ""
    probabilidade: int = Field(ge=1, le=5, description="1=Muito baixa, 5=Muito alta")
    impacto: int = Field(ge=1, le=5, description="1=Muito baixo, 5=Muito alto")
    nivel: NivelRisco = NivelRisco.MEDIO
    controles_existentes: list[str] = Field(default_factory=list)
    componente_coso: Optional[ComponenteCOSO] = None
    prioridade: int = 0

    def calcular_nivel(self) -> NivelRisco:
        score = self.probabilidade * self.impacto
        if score >= 20:
            return NivelRisco.CRITICO
        elif score >= 12:
            return NivelRisco.ALTO
        elif score >= 6:
            return NivelRisco.MEDIO
        else:
            return NivelRisco.BAIXO


class ItemPlanoAuditoria(BaseModel):
    area: str = ""
    objetivo: str = ""
    escopo: str = ""
    risco_associado: str = ""
    nivel_risco: NivelRisco = NivelRisco.MEDIO
    recursos_estimados: str = ""
    periodo_execucao: str = ""
    responsavel: str = ""
    prioridade: int = 1


class ProgramaAuditoria(BaseModel):
    area: str = ""
    objetivo: str = ""
    procedimentos: list[str] = Field(default_factory=list)
    evidencias_necessarias: list[str] = Field(default_factory=list)
    criterios_avaliacao: list[str] = Field(default_factory=list)
    responsavel: str = ""
    horas_estimadas: int = 0


class SessaoAuditoria(BaseModel):
    organizacao: InformacoesOrganizacao = Field(default_factory=InformacoesOrganizacao)
    avaliacoes_coso: list[AvaliacaoCOSO] = Field(default_factory=list)
    riscos: list[RiscoAuditoria] = Field(default_factory=list)
    plano_auditoria: list[ItemPlanoAuditoria] = Field(default_factory=list)
    programas_auditoria: list[ProgramaAuditoria] = Field(default_factory=list)
    fase_atual: str = "inicio"
    concluida: bool = False
