# Agente de Planejamento de Auditoria Interna

Agente de IA conversacional que auxilia auditores no planejamento de auditoria interna, seguindo o **IIA Princípio 13** e o **Framework COSO 2013**.

---

## O que ele faz

O agente conduz uma conversa guiada pelo terminal e, ao final, gera um **relatório completo de planejamento** em Markdown. O processo segue seis etapas:

1. **Levantamento organizacional** — coleta informações sobre a empresa: setor, porte, processos críticos e objetivos estratégicos.
2. **Avaliação COSO** — avalia os 5 componentes do controle interno (Ambiente de Controle, Avaliação de Riscos, Atividades de Controle, Informação e Comunicação, Monitoramento) com pontuação de 1 a 5.
3. **Mapeamento de riscos** — identifica riscos, calcula score (Probabilidade × Impacto) e classifica em Crítico, Alto, Médio ou Baixo.
4. **Plano de auditoria** — elabora o plano anual com áreas priorizadas por risco, escopo, recursos e cronograma.
5. **Programas de auditoria** — gera procedimentos detalhados para as áreas de maior risco.
6. **Relatório final** — salva um documento Markdown completo na pasta `reports/`.

---

## Como usar

**Pré-requisitos:** Python 3.10+ e uma [chave gratuita do Google Gemini](https://aistudio.google.com/app/apikey).

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Configurar a API key
cp .env.example .env
# Edite o arquivo .env e cole sua GEMINI_API_KEY

# 3. Executar
python main.py
```

Durante a conversa, você pode usar os comandos `/status`, `/matriz`, `/salvar` e `/sair`.

---

## Tecnologias

| Componente | Tecnologia |
|---|---|
| Modelo de IA | Google Gemini Flash (gratuito) |
| Function Calling | SDK `google-generativeai` |
| Interface | Rich (terminal colorido) |
| Modelos de dados | Pydantic |
| Output | Markdown em `reports/` |
