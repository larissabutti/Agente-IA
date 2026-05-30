# Agente de Planejamento de Auditoria Interna

## Comandos para rodar

```bash
# Instalar dependências
pip install -r requirements.txt

# Configurar ambiente
cp .env.example .env
# Edite .env e adicione sua GEMINI_API_KEY

# Executar o agente
python main.py
```

## Estrutura do projeto

```
main.py                  # Ponto de entrada
src/
  agent.py               # Lógica do agente (Gemini + Function Calling)
  tools.py               # Ferramentas de auditoria (registrar dados, gerar relatórios)
  models.py              # Modelos de dados (Pydantic)
  prompts.py             # System prompt IIA/COSO
reports/                 # Relatórios gerados (.md)
```

## Tecnologias

- **Modelo**: Google Gemini (gratuito) via `google-generativeai`
- **Function Calling**: Automático via SDK do Gemini
- **UI**: Rich (terminal colorido)
- **Dados**: Pydantic models em memória
- **Output**: Relatórios Markdown em `reports/`

## API Key

Obtenha gratuitamente em: https://aistudio.google.com/app/apikey
